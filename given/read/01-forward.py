@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def forward(request: Request):
    service = service_for(request.url.path)
    if service is None:
        return error(404, f"No route for {request.url.path}")
    copy = COPIES[service][0]  # one copy for now: Part 3 gives the catalog two
    headers = {name: value for name, value in request.headers.items() if name.lower() not in SKIP}
    headers["x-request-id"] = REQUEST_ID.get()  # the id travels with the request (Starlette gives header names in small letters)
    try:
        answer = await request.app.state.http.request(request.method, copy + request.url.path,
                                                     params=request.query_params, headers=headers,
                                                     content=await request.body())
    except httpx.HTTPError as problem:  # no answer from the copy
        log.warning("%s gave no answer: %r", copy, problem)
        return error(502, f"{service} gave no proper answer")
    out = {name: value for name, value in answer.headers.items() if name.lower() not in SKIP}
    out["X-Served-By"] = copy
    return Response(answer.content, status_code=answer.status_code, headers=out)
