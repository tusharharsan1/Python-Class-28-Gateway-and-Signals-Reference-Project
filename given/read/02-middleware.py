async def request_id_middleware(request, call_next):
    """Takes the id from the header X-Request-ID, or makes a new one when this service is the first to see the request."""
    if request.url.path in ("/health", "/metrics"):
        return await call_next(request)  # the gateway asks every 2 seconds: no line for that
    request_id = request.headers.get("X-Request-ID") or new_id()
    token = REQUEST_ID.set(request_id)
    start = time.perf_counter()
    try:
        response = await call_next(request)
        log.info("%s %s -> %s in %d ms", request.method, request.url.path, response.status_code,
                 (time.perf_counter() - start) * 1000)
        response.headers["X-Request-ID"] = request_id
        return response
    finally:
        REQUEST_ID.reset(token)  # the next request on this worker starts clean
