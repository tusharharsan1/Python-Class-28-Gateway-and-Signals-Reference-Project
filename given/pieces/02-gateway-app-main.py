from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.observe import REQUEST_ID, log, request_id_middleware, setup_logs, setup_tracing
from app.routes import COPIES, service_for

SKIP = {"host", "content-length", "connection", "keep-alive", "transfer-encoding", "content-encoding"}  # httpx sets these again


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.http = httpx.AsyncClient(timeout=settings.timeout_seconds)  # one client for every copy
    yield
    await app.state.http.aclose()


setup_logs("gateway")
app = FastAPI(title="ShopNest gateway", lifespan=lifespan)
app.middleware("http")(request_id_middleware)
setup_tracing(app, "gateway", settings.send_traces)


def error(code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=code, content={"error": {"code": code, "message": message}})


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
