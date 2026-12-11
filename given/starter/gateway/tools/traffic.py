"""Ten customers read products through the gateway, again and again. Every second we print what they got.

Run it: python tools/traffic.py            (20 seconds, gateway on port 8080)
        python tools/traffic.py 30 http://localhost:8080
"""
import asyncio
import sys
import time
from collections import Counter

import httpx

SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
GATEWAY = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:8080"


async def customer(http: httpx.AsyncClient, seen: Counter, end: float):
    while time.monotonic() < end:
        try:
            answer = await http.get(f"{GATEWAY}/api/v1/products?size=20")
            port = answer.headers.get("X-Served-By", "")[-4:] or "gateway"
            seen[f"{answer.status_code} from {port}"] += 1
        except httpx.HTTPError:
            seen["no answer"] += 1
        await asyncio.sleep(0.05)


async def main():
    seen, total = Counter(), Counter()
    end = time.monotonic() + SECONDS
    async with httpx.AsyncClient(timeout=15) as http:
        customers = [asyncio.create_task(customer(http, seen, end)) for _ in range(10)]
        for second in range(1, SECONDS + 1):
            await asyncio.sleep(1)
            print(f"second {second:2}: " + ", ".join(f"{n} x {what}" for what, n in sorted(seen.items())))
            total.update(seen)
            seen.clear()
        await asyncio.gather(*customers)
    total.update(seen)
    print("in all:", ", ".join(f"{n} x {what}" for what, n in sorted(total.items())))


asyncio.run(main())
