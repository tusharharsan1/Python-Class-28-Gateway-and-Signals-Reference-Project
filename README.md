# ShopNest: one front door, and how to see inside it

The ShopNest services of the order class, plus a gateway of our own, a request id in every log line, traces in Jaeger and one counter. Python 3.14, FastAPI, httpx, OpenTelemetry 1.46.1 (instrumentors 0.67b1), prometheus-client 0.26, Jaeger 2.23.0.

- The **gateway** (`gateway/`, port 8080) is one front door. A route table picks the service by the start of the path. A pool of copies takes turns (round robin), a health check asks every copy for `/health` every 2 seconds, and a copy that refuses the connection is taken out at once and the request goes to the next copy. A timeout gives `504` and a break in the middle gives `502`, and neither is sent again. The payment service has no route.
- Every service writes its lines as `HH:MM:SS service [id] ...`. The id is taken from `X-Request-ID`, or made when the request comes in, and kept in a `ContextVar`. The catalog passes it on to the user service and the payment service with an `httpx` event hook. When tracing is on, the id is the trace id, so a log line leads straight to the trace in Jaeger.
- With `SEND_TRACES=true`, every request and every `httpx` call becomes a span, sent to Jaeger on port 4318.
- The catalog counts the meaning searches that fell back to the plain search, `search_fallback_total`, on `GET /metrics`.

## What is in it

| Folder | What it is |
|---|---|
| `gateway/` | New: the gateway, its tests, and `tools/traffic.py` (ten pretend customers) |
| `catalog/` | The catalog of the order class, with the request id, the traces, the hook, `/metrics` and the counter |
| `user-auth-service/`, `payment-service/` | The same services, with the request id, the traces, and `/health` for the user service |
| `notification-service/` | The notification service of the order class, not changed |
| `given/` | The files of the class. Start with `given/README.md` |
| `AGENTS.md` | The rules for a coding agent |

| File that this class added or changed | What it does | Part |
|---|---|---|
| `gateway/app/routes.py` | The route table and the match on whole parts of the path | 2 |
| `gateway/app/main.py` | `forward`, the health loop, `/gateway/pools`, and the answers 404, 502, 503 and 504 | 2, 3, 4 |
| `gateway/app/pool.py` | The copies of one service, the ready ones, and whose turn it is | 3 |
| `*/app/core/observe.py` | The request id middleware, the log filter and the tracing | starter, 7 |
| `catalog/app/main.py` | The hook that passes the id on, and `GET /metrics` | 6, 8 |
| `catalog/app/services/meaning_search.py` | The counter `search_fallback_total` | 8 |
| `catalog/lab/why_contextvar.py` | Two orders at once: a global against a `ContextVar` | 6 |
| `catalog/app/services/order_jobs.py` | The order relay closes its Kafka client when the catalog stops | starter |

## Run it

Start Kafka, Redis, MySQL and Jaeger (`./jaeger --config given/starter/jaeger.yml`), then every service with `export SEND_TRACES=true` first, as in the order class: the user service on 8001, the payment service on 8002, and the catalog on 8000. A second catalog copy runs on 8010 from the same folder. Then:

```bash
cd gateway
python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
uvicorn app.main:app --port 8080
python tools/traffic.py 20        # in a second window: ten customers for 20 seconds
```

The copies come from `CATALOG_COPIES` (default `http://localhost:8000,http://localhost:8010`) and `USERS_COPIES` (default `http://localhost:8001`). Open http://localhost:16686 and paste the `X-Request-ID` of an answer into "Lookup by Trace ID".

## Test it

```bash
cd gateway && pytest -q                 # 8 tests. Needs nothing
cd catalog && pytest -q                 # 143 tests. Needs MySQL
cd payment-service && pytest -q         # 168 tests
cd user-auth-service && pytest -q       # 23 tests
cd notification-service && pytest -q    # 8 tests
```

## The numbers that we measured

On one laptop (Apple M4, Python 3.14), on 10 December 2026, with ten pretend customers (`tools/traffic.py`, about 170 reads a second). The payment steps used the pretend Stripe of the payment classes (`payment-service/tools/fake_stripe.py`):

- Four reads in a row went to 8000, 8010, 8000, 8010.
- Catalog B killed with `kill -9`, with the gateway of Part 3 (no retry): 5, 60, 82 and 160 answers `502` in four runs, until the next health check.
- The same with the retry on a refused connection: 7 runs, 4 with no error, 3 with one `502` (a `ReadError` of a request that was already inside B).
- Catalog B stopped with Ctrl+C: 6 runs, no error. Its last answer went out 21 to 35 milliseconds after the signal.
- Catalog B frozen with `kill -STOP`: the two requests that went to it got `504` after 10.01 seconds. The health check took it out 2 seconds after the freeze, and put it back 0.91 seconds after `kill -CONT`.
- One order through the gateway: one id in all four services, 8 spans in Jaeger, 35.5 milliseconds with the pretend Stripe.
- A meaning search with no Gemini key: `200` with `"score": null`, Gemini answered `403` in 113 of the 133 milliseconds, and `search_fallback_total` went from 0 to 1 on the copy that answered.
- A polite stop of the catalog says goodbye too late to help: uvicorn closes its door first and runs the shutdown code last, so we did not add a goodbye call to the gateway.

## What is still open

- The gateway checks no token. The catalog and the payment service check it. Homework 4.
- The gateway has no rate limit yet. Homework 1.
- Every catalog copy runs the order checker of the order class, so two copies ask the payment service twice about each waiting order. It is safe, because `finish()` locks the row and checks `RESERVED`, but it does not grow well.
