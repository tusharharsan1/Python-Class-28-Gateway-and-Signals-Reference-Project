#!/bin/bash
# A shortcut for when you are late. It copies the same files that the script tells you to paste, all at once,
# with the typed lines filled in. Run it in the folder that holds given/ and your services:
#   bash given/apply.sh 2    the end of Part 2   (the gateway forwards by its route table)
#   bash given/apply.sh 3    the end of Part 3   (two catalog copies, round robin, health checks)
#   bash given/apply.sh 4    the end of Part 4   (a refused copy is marked down, 504 on a slow copy)
#   bash given/apply.sh 6    the end of Part 6   (the catalog passes the request id to the user service)
#   bash given/apply.sh 7    the end of Part 7   (the request id is the trace id, in all four services)
#   bash given/apply.sh 8    the end of Part 8   (the fallback counter and /metrics)
set -e
H="$(cd "$(dirname "$0")" && pwd)"
P="$H/pieces"
[ -d gateway ] && [ -d catalog ] || { echo "Run this in the folder that holds given/, gateway/ and catalog/"; exit 1; }
put() {  # copies one piece and puts the lines of given/typed back where it says "TYPE IN CLASS"
  python3 - "$P/$1" "$2" "$H/typed" <<'PY'
import sys, pathlib
piece, to, typed = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
out = []
for line in piece.read_text().splitlines(keepends=True):
    out.append((typed / line.split("given/typed/")[1].strip()).read_text() if "# TYPE IN CLASS:" in line else line)
to.write_text("".join(out))
PY
  echo "  $2"
}
part=$1
case "$part" in 2|3|4|6|7|8) ;; *) echo "usage: bash given/apply.sh 2 | 3 | 4 | 6 | 7 | 8"; exit 1 ;; esac
put 01-gateway-app-routes.py gateway/app/routes.py
[ "$part" = 2 ] && put 02-gateway-app-main.py gateway/app/main.py
[ "$part" -ge 3 ] && put 03-gateway-app-pool.py gateway/app/pool.py
[ "$part" = 3 ] && put 04-gateway-app-main.py gateway/app/main.py
[ "$part" -ge 4 ] && put 05-gateway-app-main.py gateway/app/main.py
[ "$part" = 6 ] && put 06-catalog-app-main.py catalog/app/main.py
if [ "$part" -ge 7 ]; then
  put 07-catalog-app-core-observe.py catalog/app/core/observe.py
  for d in gateway user-auth-service payment-service; do cp catalog/app/core/observe.py $d/app/core/observe.py; echo "  $d/app/core/observe.py"; done
fi
[ "$part" = 7 ] && put 06-catalog-app-main.py catalog/app/main.py
if [ "$part" = 8 ]; then
  put 08-catalog-app-services-meaning_search.py catalog/app/services/meaning_search.py
  put 09-catalog-app-main.py catalog/app/main.py
fi
echo "ok: the end of Part $part. Restart what you changed."
