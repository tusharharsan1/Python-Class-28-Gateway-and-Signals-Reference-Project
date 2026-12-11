"""Two orders at the same moment, on one worker. Which id does each log line get?

Run it: python -m lab.why_contextvar
"""
import asyncio
from contextvars import ContextVar

current_id = "-"  # a plain global: one box for the whole program
REQUEST_ID: ContextVar[str] = ContextVar("request_id", default="-")  # one box for each request


async def order_with_global(request_id: str, wait: float):
    global current_id
    current_id = request_id
    await asyncio.sleep(wait)  # the call to the user service: while we wait, the other order runs
    print(f"global      order {request_id} logs as [{current_id}]")


async def order_with_contextvar(request_id: str, wait: float):
    REQUEST_ID.set(request_id)
    await asyncio.sleep(wait)
    print(f"ContextVar  order {request_id} logs as [{REQUEST_ID.get()}]")


async def main():
    await asyncio.gather(order_with_global("aaaa", 0.2), order_with_global("bbbb", 0.1))
    await asyncio.gather(order_with_contextvar("aaaa", 0.2), order_with_contextvar("bbbb", 0.1))


asyncio.run(main())
