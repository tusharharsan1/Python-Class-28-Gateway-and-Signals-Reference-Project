# Rules for agents in this project

- MySQL is the truth about stock and orders. Redis is only a copy. Change the stock only under `with_for_update`, and write the Redis copy inside the same lock with `ProductCache.save`.
- A change of an order goes through `finish()`. `finish()` changes only an order that is still RESERVED, so the stock goes back once. Never give stock back anywhere else.
- Never cancel an order when the payment service does not answer. No answer is not a "no".
- The catalog calls the payment service with httpx, because it needs the answer. Do not put Kafka between them.
- The order row is the outbox. Never send to Kafka inside the request. Set `status` and leave `sent_at` empty, and the relay sends it.
- The `event_id` of an order is `"{order_id}:{status}"`. It must stay the same when the same event is sent again, so the reader can skip it.
- The internal door of the payment service needs `X-Service-Key`, checked with `hmac.compare_digest`. Never put the key in a file, a log or a test that is pushed.
- Prices come from our own table, never from the customer.
- The email of an order comes from the user service (`GET /users/me` with the customer's token) when she orders. It is kept in the order row and sent in the order event. Do not keep copies of emails anywhere else.
- Tests need no Kafka and no payment service. Use the fakes in `catalog/tests/test_orders.py` and `notification-service/tests`.

## The gateway and the signals (Class 28)

- The gateway stays thin. It picks a service by the route table and a copy from the pool. It knows nothing about products, orders or users.
- Retry a request on another copy ONLY on `httpx.ConnectError` (the request never arrived). Never retry after a timeout or a break in the middle: the copy may have done the work, and an order would be placed twice.
- `/api/v1/payments/...` has no route in the gateway. Keep it that way unless a public payment route is asked for, and never route `/internal/`.
- Drop `host`, `content-length`, `connection`, `keep-alive`, `transfer-encoding` and `content-encoding` when forwarding. Keep `Authorization`: the services check the token themselves.
- The request id lives in the `ContextVar` `REQUEST_ID`. Never keep it in a global. Every `httpx` client that calls our own services must send it (the catalog uses an event hook).
- Metric labels come from a short fixed list (a route template), never from a raw path, an id or an email.
- `observe.py` is the same file in all four services. Change it in one, then copy it to the other three.
