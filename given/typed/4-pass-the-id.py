async def pass_request_id(request: httpx.Request) -> None:
    request.headers["X-Request-ID"] = REQUEST_ID.get()  # the next service sees the same id
