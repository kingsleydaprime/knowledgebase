---
id: 6d7da69b-22e2-4e79-bb5f-7c2bc14340ab
---

# Observability 1: Logs You Can Search

**Observability is being able to understand a system from the outside, from the signals it emits, without reading its code or logging in to it.**

## Before you start
<!-- bite: 38137429-131c-4b66-8330-7ef6b18e3834 -->

You should have the whole system from [[backend/frameworks/flask/07-more-than-one-service/074-cqrs-2|CQRS 2]]: API, worker, notifications, gateway, sagas, and the request-id hooks with `g.request_id` from [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]], plus the `g.current_user` hook from [[backend/frameworks/flask/04-who-can-do-what/027-authentication-3|Authentication 3]].

After this lesson you will be able to:

1. Configure Python's stdlib `logging` inside `create_app` for one-line JSON logs, and say why no logging library is added.
2. Redact secrets and personal data by default; log ids, never details.
3. Carry one correlation id from HTTP through the outbox and stream to gRPC, so one search finds a payment's whole story.

## What observability is
<!-- bite: 2913e6fa-a12e-4092-91cc-e43edaf70448 -->

Payments settle, orders move, webhooks fail, and right now all of it is `print` calls and half-formed `app.logger` lines scattered through the code. So how do we write logs that can be searched, filtered, and followed across services, without leaking secrets? **Observability's three signals are logs (what happened, one event at a time), metrics (how much, over time), and traces (where time went, one request at a time).** This lesson is logs; the next two are the other two.

This is part 1 of 3. Here: structured logs, redaction, request logs, and one id across every service. Part 2 adds metrics. Part 3 adds traces and alerts.

## Where we stopped
<!-- bite: b3ed0231-027c-4faa-954e-f0d74b5d040a -->

Every lesson since Payments and Webhooks 1 has sprinkled prints: "webhook delivery failed", "job failed, will retry", "reconciliation found problems". They work on a laptop terminal. At 12:40 on a Friday they don't: you can't search a day of prints for "order 42", can't count mismatches, and can't tell which statements came from which service, and a print of an exception or a payload can carry a secret straight into the terminal scrollback.

The fix is not more prints. It's one logger, configured once in the factory, writing data.

## Think of it like this
<!-- bite: a034c143-007e-4c3c-af08-25d99c076c0a -->

Mama's order book works because every line has the same shape: time, order number, what happened, the result. Anyone, Mama, a new helper, health inspectors, can find order 42's whole story by scanning one column.

A `print` saying "payment for order 42 done!!" is a note on a napkin. A structured log line is a line in the book: every tool that reads the book, and every search across a year of books, works the same way.

**Where the picture stops working.** Mama's book is read by people who were trusted with it. Our logs are read by tools, retained for months, and visible to more people than should see a customer's email. So the book has redaction rules: ids yes, personal details never.

## Terms used in observability
<!-- bite: 0f0d3c18-0ca4-4105-8369-d44a3aebc540 -->

1. **Structured log**: This is a log line written as data (JSON) with named fields, so a machine can search and filter it.
2. **Log level**: This is how serious a log line is: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
3. **Correlation id**: This is one id carried through every step of one piece of work, so its log lines can be found together. Our `g.request_id` from Errors and Structured Responses 2 becomes one.

## Step 1: structured logs with stdlib logging, configured in the factory
<!-- bite: 0ba912be-479e-4488-b36e-866881312f85 -->

The choice, stated aloud because this subject has been careful about dependencies since batch 1: **we add nothing.** Python's standard library `logging`, configured with `dictConfig`, writes one-line JSON to stdout perfectly well, and every environment already has it. Two named alternatives were considered: `python-json-logger`, whose `JsonFormatter` renders the format for you, and `structlog`, which gets you contextvars and pretty processors with less config. Both are good. Both are one more dependency to learn, pin, and explain, for formatting that `dictConfig` plus a small hand-written JSON formatter already does. If a future project wants structlog's processors, that is the documented upgrade path; Mama Put's needs are met honestly by the stdlib.

One Flask shape matters from the start: **the factory configures logging, at app-building time, per app.** There is no module-level logger configuration at import, because tests build many apps in one process, and a test that captured logs through a module-level handler configured at import would capture nothing. `create_app` calls `configure_logging` first, before any service is built, and the stream is a parameter: real runs write to stdout, tests pass an in-memory stream and read the lines back.

`app/shared/logging_setup.py`:

```python
import json
import logging
import logging.config
import sys


class JsonLinesFormatter(logging.Formatter):
    FIELDS = ("reqId", "orderId", "result", "customerId", "apiVersion", "userId", "traceId")

    def format(self, record: logging.LogRecord) -> str:
        line = {
            "time": self._time(record),
            "level": record.levelname.lower(),
            "service": getattr(record, "service", "api"),
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key in self.FIELDS:
            if hasattr(record, key):
                line[key] = getattr(record, key)
        if record.exc_info:
            line["error"] = self.formatException(record.exc_info)
        return json.dumps(line, default=str)

    @staticmethod
    def _time(record: logging.LogRecord) -> str:
        # logging uses time.strftime, which has no %f: build milliseconds by hand
        base = logging.Formatter.formatTime(logging.Formatter(), record, "%Y-%m-%dT%H:%M:%S")
        ms = int((record.created - int(record.created)) * 1000)
        return f"{base}.{ms:03d}Z"


def configure_logging(service: str, stream=None, level: str = "INFO") -> logging.Logger:
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"json": {"()": JsonLinesFormatter}},
        "filters": {"redact": {"()": RedactingFilter}},
        "handlers": {
            "stdout": {
                "class": "logging.StreamHandler",
                "stream": stream or sys.stdout,
                "formatter": "json",
                "filters": ["redact"],
            }
        },
        "loggers": {service: {"handlers": ["stdout"], "level": level, "propagate": False}},
        "root": {"level": level, "handlers": ["stdout"]},
    })
    logger = logging.getLogger(service)
    logger.info("logging configured", extra={"service": service})
    return logger
```

The `%f` trap in `_time` is real, and it bit this lesson's first draft: `logging` formats times with `time.strftime`, which knows `%S` but not the `%f` microseconds that `datetime.strftime` knows, so a format string copied from datetime code prints a literal dot-%f-Z into every line. Verified in scratch: the hand-built milliseconds version prints clean timestamps, the copied one does not.

What that logger writes, and why each part is there. A line looks like:

```json
{"time":"2026-11-21T12:40:03.512Z","level":"info","service":"api","logger":"api.payments","reqId":"9f1c","msg":"payment settled","orderId":"42","result":"paid"}
```

1. **One line, one event, named fields.** Search for `orderId = 42` across a day, count `result = "mismatch"`, find every `error`. You can't do that with a print.
2. **`service` on every line**: so logs from all services can live in one place. Each app configures its own service name: `api`, `api-worker`, `notifications`, `gateway`.
3. **An allow-list, not a denylist.** The formatter emits only the named `FIELDS` above, so an extra field nobody listed never reaches the output at all. That is stronger than redaction alone, and Step 1 continued is the belt behind these braces.
4. **Levels**: `INFO` for normal events worth keeping ("payment settled"), `WARNING` for something odd but handled ("webhook for unknown reference"), `ERROR` for something broken that a person should look at, with `exc_info` carrying the full traceback while the client gets the calm problem response. `DEBUG` for detail you only want while investigating, off in production.

In production the JSON goes to standard output, and the platform (Docker, Production Config and Docker 3) collects it. A log collector makes it searchable out of the box; programs should only write to standard output, and where logs end up is the platform's job. On a laptop, `docker compose logs` output is piped through `jq` or a small pretty-printer you write once.

Note what did **not** move the docs pin: this lesson adds no routes, documented or not, so the flasgger pin stays at **60**, exactly where CQRS 2 left it.

## Step 1 continued: redaction, the filter that always runs
<!-- bite: 3ec6de89-818f-4a46-896c-7368c0f9c9b4 -->

Security 2 promised: no tokens, no passwords in logs. And here we also hide emails and phone numbers, because logs are read by many people and kept a long time. Log ids (`customerId: 7`), not personal details. The redaction is a `logging.Filter` that scrubs named keys from every record before formatting:

```python
REDACT_KEYS = {"authorization", "cookie", "x-paystack-signature", "password",
               "refresh_token", "access_token", "refreshToken", "accessToken",
               "email", "phone", "token", "secret"}


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        for key in list(vars(record)):
            if key.lower() in REDACT_KEYS:
                setattr(record, key, "[hidden]")
        return True
```

Attached to the handler, it applies to every logger in the process, including third-party ones (`httpx`), which is exactly where a leaked header would come from. Redaction is the safety net, not the plan: the plan is Step 4's discipline of never passing secrets to a log call at all, plus this formatter's allow-list. All three, belt and braces and a second belt, because belt alone has failed before.

One Python-shaped honesty point: dataclasses and Pydantic models have generated `__repr__`s that include every field. Logging `logger.info("user %s", user)` on an object with a password hash prints the hash; the repr *is* the leak. Hence the rule in Step 4, and hence `SecretStr` existing: fields declared `SecretStr` render masked in reprs. Where a model is logged whole, sensitive fields are `SecretStr` or the object is never logged.

A second stdlib trap, verified in scratch: `extra` keys that collide with reserved `LogRecord` attributes (`name`, `msg`, `args`) raise `KeyError` at the log call. That is a feature here: it fails loudly in development instead of silently dropping your field in production.

## Seeing a log line redacted
<!-- bite: 03897f17-e9c0-443e-be04-528f24e31e8d -->

What goes into the logger, and what comes out on standard output.

![A payment log call carrying an order id, a result, a password and an email goes through the configured logger, and the one JSON line that comes out keeps the ids and the result while the password and the email never appear because the formatter emits only allow-listed fields and the redacting filter scrubs secret-looking keys first.](../../../images/fl11a-redacted-log.svg)

## Step 2: request logs with the g adapter
<!-- bite: db28202f-89c6-4a46-a9ce-16c91229f444 -->

Errors and Structured Responses 2 already has the hook pair: `request_id_start` sets `g.request_id` in a before-request hook, and the after hook stamps `X-Request-Id` on every response. Two small upgrades make them logging hooks. First, keep an incoming id: the gateway (API Gateway) already forwards `X-Request-Id` when it is a UUID and mints one otherwise, so the API's hook should keep a valid incoming header instead of always replacing it:

```python
# app/shared/hooks.py: request-id hook, upgraded to keep a forwarded id
def request_id_start():
    incoming = request.headers.get("X-Request-Id", "")
    g.request_id = incoming if len(incoming) == 36 else str(uuid.uuid4())
```

Second, build a per-request logger adapter and hang it on `g`, exactly where Authentication 3 hangs `g.current_user`. `g` is request-scoped in Flask, which makes it the honest home: the adapter exists for one request, on one worker thread, and can never leak into another request served by a different thread.

```python
class RequestLoggerAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        return msg, {**kwargs, "extra": {**kwargs.get("extra", {}), "reqId": self.extra["reqId"]}}


def request_logger_start():
    g.log = RequestLoggerAdapter(logging.getLogger("api"), {"reqId": g.request_id})
```

Registration order is behaviour, as Routing taught: register `request_id_start` first, then `request_logger_start`, because the adapter reads `g.request_id`. Views that see the request log through `g.log`; services that don't (the worker processors, the relay) receive a logger as a factory-built dependency, like everything else in `create_app`, which is what all those log parameters since Payments and Webhooks 1 were waiting for.

Each request gets one log line when it finishes, with method, path template (never the raw URL: Observability 2's cardinality lesson starts here), status, duration, request id, and our extra fields (`apiVersion` from the mount the request arrived on, `userId` when peek-authenticated). The error handler logs unexpected errors through the same adapter with `exc_info=True`; that is where the full detail goes, while the client gets the calm problem response. Versioning 2's v1 traffic question starts as a log field here: `apiVersion` above. In part 2 it becomes a real counter.

## Step 3: one id across every service
<!-- bite: 8dafb8a6-d8a4-44dc-a64d-2e7fe498288d -->

A request id works inside one service. Bayo's payment crosses four: the webhook arrives at the API, the outbox row is written, the relay publishes to the stream, notifications reads it and calls the API back over gRPC. To follow it, the id must travel with it.

1. **HTTP**: the upgraded hook above keeps the forwarded `X-Request-Id`, and the after hook sends it back.
2. **Events**: put it in the envelope. Add an optional `correlation_id` to `contracts/events.py`'s `Envelope`; `add_to_outbox` takes it from `g.request_id` in the request that caused the change; notifications builds its adapter from it. The relay copies it through unchanged because it publishes the stored envelope.
3. **gRPC**: send it in metadata. In notifications' sync client wrappers (Calling Other Services Safely 1's `grpc_call`), pass `metadata=(("x-request-id", req_id),)`; in the API's sync handlers, read it from `context.invocation_metadata()` and make the log adapter with it. Calling Safely 3's interceptor is the natural carrier: it already touches every call.

Then "everything that happened to Bayo's payment" is one search: `reqId = 9f1c` across all services.

In practice, part 3's tracing does most of this for you, with a standard id called a **trace id** that tools understand. But the idea is exactly this, and the events part (the stream) still needs your help.

## Seeing one id travel
<!-- bite: 0daf2abc-68b8-412e-b863-a0fd31ea8377 -->

How one request id crosses every hop of Bayo's payment.

![One request id crosses five hops of Bayo payment story: it arrives on the webhook as the X-Request-Id header, is stored as the correlation id in the outbox row, travels in the event envelope through the orders stream, is logged by notifications, and goes back to the API in gRPC metadata, so one search for that id finds every line.](../../../images/fl11a-one-id.svg)

## Step 4: what to log, and what not to
<!-- bite: 50111b46-d4b3-44f3-9281-5ceb1bdff798 -->

Good log lines answer "what happened, to what, with what result":

1. **Business events**: order placed, payment settled (with the result: `paid`, `already-settled`, `mismatch`), order ready, webhook signature failed, refund needed, MCP tool called.
2. **Decisions and refusals**: rate limit hit, permission denied, circuit opened.
3. **Failures with context**: which call, to whom, how long it took, the error code.

Don't log:

1. **Secrets**: tokens, passwords, API keys, signatures. Redaction is the safety net, not the plan.
2. **Personal data**: emails, phone numbers, names, addresses. Ids are enough.
3. **Whole request and response bodies.** They contain both of the above, sooner or later.
4. **Whole objects by repr.** A dataclass or Pydantic `__repr__` prints every field, hashes included. Log the model's *id fields*, or declare the sensitive ones `SecretStr`.
5. **Every loop iteration.** One line per thing that happened, not per line of code.

Remember MCP in Production 3: MCP tool calls are logged with who, which client, which tool, how long and the result code, and not their arguments. Same rule here.

## Step 5: testing redaction
<!-- bite: abf33da2-f530-4e47-98d6-a47990d9b20c -->

Redaction is the safety net for secrets, so test that it holds. Flask's test client makes this pleasant: build the app with `create_app` and an in-memory log stream, then drive it with `app.test_client()`.

1. **Redaction**: configure the logger onto an `io.StringIO` stream, log `{"password": "x", "email": "ada@test.example"}` as extras, and check neither value appears in the output.
2. **Request logs**: one test-client request produces a line with the right `reqId` and status; a forced `RuntimeError` in a view produces an `error` line *and* a calm problem response, with the traceback only in the log.
3. **Propagation**: a payment webhook in, a receipt out: collect every service's captured stream and check the same `reqId` appears in the API, the relay's publish line, and notifications' handling line.

## The Python in this lesson
<!-- bite: 4e07accf-3c91-4328-a359-1365a7416fef -->

1. **`logging.config.dictConfig` called in the factory**: One declarative dict configures formatters, handlers, filters and levels for the whole process. Called at factory time, before anything logs, with the stream passed in: real runs get stdout, tests get a string buffer. The honest caveat: `dictConfig` is process-global, so two apps built in one test process share the last configuration. That is why the stream is a factory parameter and why tests assert on their own app's stream, not on a global.
2. **`logging.LoggerAdapter` on `g`**: Wraps a logger and injects fixed `extra` fields (our `reqId`) into every record it emits. Hanging it on `g` makes it request-scoped for free, which is Flask's answer to the sibling subjects' request-state logger.
3. **`record.exc_info` + `formatException`**: Standard-library traceback rendering into the JSON `error` field. The client sees the calm problem; the log keeps the evidence.
4. **`logging.Filter` mutating `vars(record)`**: Filters see the record before formatting and may rewrite it. That is where redaction lives, covering third-party loggers too.
5. **The `%f` trap**: `logging` timestamps use `time.strftime`, which has no microseconds directive. Build the milliseconds from `record.created` by hand, or print a literal `%f` into every line of your production logs.

## Your project so far
<!-- bite: 156952aa-5e0d-42e9-a7da-e59408a095a2 -->

```text
mama-put/
├── api/app/shared/
│   ├── logging_setup.py       ← NEW: JsonLinesFormatter, RedactingFilter, configure_logging(stream)
│   └── hooks.py               ← request_id_start keeps a forwarded id; request_logger_start builds g.log
├── notifications/app/shared/logging_setup.py  ← its own, service name notifications
└── contracts/events.py        ← Envelope gains optional correlation_id
```

Only the new and changed files are shown. Each app configures its own logger with its own `service` name.

## Common mistakes
<!-- bite: 3e69b00d-c226-474b-b950-0fbe6a3bcbcb -->

1. **Free-text prints.** Unsearchable, uncountable, and the first place a secret leaks. One configured logger, named fields.
2. **Logging secrets and hoping redaction catches them.** The filter is the net; not passing secrets to log calls is the plan. Both, always.
3. **Logging models whole.** Generated reprs include every field. Ids out, or `SecretStr` on the sensitive fields.
4. **Personal data for convenience.** Emails and phone numbers in logs outlive their purpose by months. `customerId` answers the same debugging question.
5. **A correlation id that stops at the service boundary.** The interesting bugs live between services. Carry it through metadata and envelopes.
6. **Copying a datetime format string into the logging formatter.** `time.strftime` has no `%f`; your logs print the literal text and nobody notices until the incident. Build milliseconds by hand.

## Check your understanding
<!-- bite: acaa5a2b-0835-45e1-a01f-41daf789fa4e -->

Try each one before you open the answer.

1. <!-- q: open id="b7308817" -->
   A developer writes `logger.info("user %s", user)` where `user` is a Pydantic model with a password hash field. What lands in the log, and how does this lesson's design stop it?

   <details><summary>Answer</summary>

   The model's repr, every field, hash included, because Pydantic and dataclass reprs print all fields. Two defences: sensitive fields declared `SecretStr` render masked, and the discipline is to log ids (`userId`), never whole objects; the redacting filter then catches anything that slips through by key name, and the formatter's allow-list drops unlisted fields entirely.

   </details>

2. <!-- q: mcq id="667cf621" -->
   Why stdlib `logging` plus a small hand-written JSON formatter, rather than adding `python-json-logger` or `structlog`?

   - [x] `dictConfig` plus a hand formatter covers named fields, redaction and adapters with zero installs; both libraries are named upgrades if processor needs grow
   - [ ] The libraries cannot emit JSON
   - [ ] stdlib is faster than any library
   - [ ] The subject forbids new dependencies

   <details><summary>Answer</summary>

   Dependency coherence: batch 1 justified each addition. The hand formatter meets every need here with zero installs; `python-json-logger` earns its place if format options grow, and `structlog` when contextvar processors are needed, not before.

   </details>

3. <!-- q: exact id="fd247e01" answer="5" -->
   Bayo's payment crosses the webhook, outbox, stream, notifications and a gRPC call back. How many hops carry the same correlation id?

   <details><summary>Answer</summary>

   5 hops: webhook header, outbox row, event envelope and stream, notifications' logs, gRPC metadata back to the API. One search for that id finds every line.

   </details>

4. <!-- q: open id="f8c20624" -->
   An unexpected exception in a view: what does the client see, and what does the log see?

   <details><summary>Answer</summary>

   Client: the calm `500` problem response with the request id (Errors and Structured Responses 2). Log: an `error` line with the same `reqId`, the exception's traceback in the `error` field via `exc_info`, and our context fields. Detail lives in logs; answers stay clean.

   </details>

5. <!-- q: gap id="a4c90674" answers="extra" -->
   Named fields beyond the message are attached to a stdlib log call through the `___` keyword mapping to record attributes.

   <details><summary>Answer</summary>

   `extra={"orderId": 42}`: stdlib copies those keys onto the `LogRecord`, where the JSON formatter picks the allow-listed ones up by name.

   </details>

## Practice
<!-- bite: 2fc9ee3c-49b4-4d87-8b20-a1dcbf5eed8d -->

1. Replace the `print` calls service by service (API first) with the configured logger, the `g` adapter, and the redacting filter; retire prints in worker and notifications too.
2. Carry `correlation_id` end to end: webhook header, outbox envelope, notifications log, gRPC metadata back.

**Done when** one payment's `reqId` is findable in every service's captured output; a forced backend exception shows a traceback in logs and only a calm problem to the client; the redaction test passes with no secret substring in any line; and `grep -rn "print(" api/app notifications/app` returns only the formatter's own stdout wiring.

## Before moving on
<!-- bite: 529ca995-f192-4b96-9fb3-8122e7c7aed9 -->

Every event now lands in one searchable book: structured lines, redacted by default, followable across four services by a single id.

Logs answer "what happened". They don't answer "how much, lately": how many payments failed in the last five minutes, or how slow the slowest got. That's metrics, next.

**Next:** [[backend/frameworks/flask/08-production/076-observability-2|Observability 2: Metrics]]. A metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages.

## Related
<!-- bite: ff94da38-badf-4248-bf27-09032c0e0559 -->

- [[backend/frameworks/flask/08-production/077-observability-3|Observability 3]] — traces, where the correlation id grows up
- [[backend/frameworks/flask/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] — the request id and error logging this builds on
- [[backend/frameworks/flask/04-who-can-do-what/031-security-2|Security 2]] — the never-log-secrets promise this lesson enforces

## About this lesson
<!-- bite: 1d8080f6-7284-43c0-86ba-2bca8c8f3be4 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/075-observability-1|Observability 1]] in Flask idiom (stdlib `logging` configured in `create_app` with a hand-written `JsonLinesFormatter` and a `RedactingFilter`; request logging through a `LoggerAdapter` hung on `g`; one correlation id across HTTP, outbox, stream and gRPC), and not run as a whole. Verified in scratch while writing: `dictConfig` construction, JSON line shape and allow-list emission, redaction of secret-looking extras, adapter `reqId` injection, reserved-key `KeyError`, `exc_info` rendering, and the `time.strftime` `%f` trap fixed by hand-built milliseconds. No new routes: the flasgger pin stays **60**.
- **Level:** Advanced. Lesson 75, part 1 of 3 on observability, in [[backend/frameworks/flask/index|Flask]]. Covers structured JSON logs via stdlib `logging` configured in the factory (choice justified), redaction by filter and formatter allow-list, request logging with a per-request adapter on `g`, one correlation id across HTTP, outbox/stream and gRPC, and testing that secrets never reach a log line.
