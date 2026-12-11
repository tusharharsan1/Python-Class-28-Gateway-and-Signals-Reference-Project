# The files of the gateway class

`given/` stands next to your services: `catalog/`, `payment-service/`, `user-auth-service/`, `notification-service/`, and the new `gateway/`.

| Folder | What it is | When |
|---|---|---|
| `starter/` | `app/core/observe.py` (the request id and the traces) for all four services, the lines that switch it on in `main.py`, the OpenTelemetry packages, `/health` for the user service, the new folder `gateway/` with its settings and the traffic tool, the lab `catalog/lab/why_contextvar.py`, the order relay that now closes its Kafka client on a stop, and `jaeger.yml` | Copied before class |
| `pieces/` | Whole files, in the order of the class. Six of them have one line `# TYPE IN CLASS`, where you type a few lines | Pasted in class, one at a time |
| `typed/` | The six spots that are typed in class | When you are behind |
| `read/` | The parts that we read together with the cursor | To read again after class |
| `apply.sh` | A shortcut that copies the pieces up to the end of one part, with the typed lines filled in | Only when you are late |

## Before class

Run this in the folder that holds `given/` and your services:

```bash
cp -R given/starter/catalog/. catalog/
cp -R given/starter/user-auth-service/. user-auth-service/
cp -R given/starter/payment-service/. payment-service/
mkdir gateway && cp -R given/starter/gateway/. gateway/
for d in catalog user-auth-service payment-service; do (cd $d && source .venv/bin/activate && pip install -r requirements.txt); done
cd gateway && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
```

Then download Jaeger 2.23.0 for your computer from https://github.com/jaegertracing/jaeger/releases/tag/v2.23.0, unpack it, move the file `jaeger` into the folder that holds `given/`, and start it there:

```bash
./jaeger --config given/starter/jaeger.yml
```

Open http://localhost:16686 to check. Start every service with `export SEND_TRACES=true` first, or its traces stay on your laptop. Start both catalog copies with `export GEMINI_API_KEY=` too, so the meaning search falls back in Part 8.

## Where each piece goes

| Part | Open this file | Paste it into | In class |
|---|---|---|---|
| 2 | `pieces/01-gateway-app-routes.py` | `gateway/app/routes.py` (new) | pasted, then type `typed/1-route-match.py` |
| 2 | `pieces/02-gateway-app-main.py` | `gateway/app/main.py` (new) | pasted, read together (`read/01-forward.py`) |
| 3 | `pieces/03-gateway-app-pool.py` | `gateway/app/pool.py` (new) | pasted, then type `typed/2-health-check.py` |
| 3 | `pieces/04-gateway-app-main.py` | `gateway/app/main.py` | pasted |
| 4 | `pieces/05-gateway-app-main.py` | `gateway/app/main.py` | pasted, then type `typed/3-refused.py` |
| 6 | `pieces/06-catalog-app-main.py` | `catalog/app/main.py` | pasted, then type `typed/4-pass-the-id.py` |
| 7 | `pieces/07-catalog-app-core-observe.py` | `catalog/app/core/observe.py`, then copied to the other three services | pasted, then type `typed/5-trace-id.py` |
| 8 | `pieces/08-catalog-app-services-meaning_search.py` | `catalog/app/services/meaning_search.py` | pasted, then type `typed/6-count.py` |
| 8 | `pieces/09-catalog-app-main.py` | `catalog/app/main.py` | pasted |

The shortcut, in the folder that holds `given/`: `bash given/apply.sh 2` (or 3, 4, 6, 7, 8).

## Ports of the class

| Program | Port |
|---|---|
| gateway | 8080 |
| catalog A and catalog B | 8000 and 8010 |
| user service | 8001 |
| payment service | 8002 (no route in the gateway) |
| Jaeger | 16686 (the page), 4318 (the traces come in here) |
