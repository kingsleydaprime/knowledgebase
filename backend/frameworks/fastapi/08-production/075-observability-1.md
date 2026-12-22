---
id: 7d66cf65-2bae-40cf-aefa-e1c20ddd1341
---

# Observability 1: Logs You Can Search

**Observability is being able to understand a system from the outside — from the signals it emits — without reading its code or logging in to it.**

## Before you start
<!-- bite: feee9be8-15f4-4df5-aba8-6fc682049019 -->

You should have the whole system from [[backend/frameworks/fastapi/07-more-than-one-service/074-cqrs-2|CQRS 2]]: API, worker, notifications, gateway, sagas, and the request-id middleware, the auth peek, and the problem+json error handlers from [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]].

After this lesson you will be able to:

1. Configure Python's stdlib `logging` for one-line JSON logs — and say why no logging library is added.
2. Redact secrets and personal data by default; log ids, never details.
3. Carry one correlation id from HTTP through the outbox and stream to gRPC, so one search finds a payment's whole story.

## What observability is
<!-- bite: 42329470-ef63-4e5e-b107-be08f0b4cf5e -->

Payments settle, orders move, webhooks fail — and right now all of it is `print` calls scattered through the code. So how do we write logs that can be searched, filtered, and followed across services, without leaking secrets? **Observability's three signals are logs (what happened, one event at a time), metrics (how much, over time), and traces (where time went, one request at a time).** This lesson is logs; the next two are the other two.

This is part 1 of 3. Here: structured logs, redaction, request logs, and one id across every service. Part 2 adds metrics. Part 3 adds traces and alerts.

## Where we stopped
<!-- bite: 13e9d36f-1f8e-4cbe-86c3-475fa49b0ffe -->

Every lesson since Payments and Webhooks 1 has sprinkled `print` calls: "webhook delivery failed", "job failed, will retry", "reconciliation found problems". They work on a laptop terminal. At 12:40 on a Friday they don't: you can't search a day of prints for "order 42", can't count mismatches, and can't tell which statements came from which service — and a print of an exception or a payload can carry a secret straight into the terminal scrollback.

The fix is not more prints. It's one logger, configured once, writing data.

## Think of it like this
<!-- bite: 96dc1cd1-2dc1-4b31-a25a-eb35b1f9978f -->

Mama's order book works because every line has the same shape: time, order number, what happened, the result. Anyone (Mama, a new helper, health inspectors) can find order 42's whole story by scanning one column.

A `print` saying "payment for order 42 done!!" is a note on a napkin. A structured log line is a line in the book: every tool that reads the book — and every search across a year of books — works the same way.

**Where the picture stops working.** Mama's book is read by people who were trusted with it. Our logs are read by tools, retained for months, and visible to more people than should see a customer's email. So the book has redaction rules: ids yes, personal details never.

## Terms used in observability
<!-- bite: 878d2bab-08a5-414c-bada-60e59732d3d7 -->

1. **Structured log**: This is a log line written as data (JSON) with named fields, like `{"level":"info","msg":"payment settled","orderId":"42"}`, so a machine can search and filter it.
2. **Log level**: This is how serious a log line is: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`.
3. **Correlation id**: This is one id carried through every step of one piece of work, so its log lines can be found together. Our request id from Errors and Structured Responses 2 becomes one.

## Step 1: structured logs with stdlib `logging` — and why no library
<!-- bite: 6ebe8063-b9e3-41c1-8689-23efe54d0085 -->

The choice, stated aloud because this subject has been careful about dependencies since batch 1: **we add nothing.** Python's standard library `logging`, configured with `dictConfig`, writes one-line JSON to stdout perfectly well, and every environment already has it. Libraries like `structlog` are good — they get you contextvars and pretty processors with less config — but they are one more dependency to learn, pin, and explain, for formatting that `dictConfig` plus a small JSON formatter already does. If a future project wants structlog's processors, that's the documented upgrade path; Mama Put's needs are met honestly by the stdlib.

`app/shared/logging_setup.py`:

```python
import logging
import logging.config
import sys


def configure_logging(service: str, level: str = "INFO") -> logging.Logger:
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "json": {
                "()": "pythonjsonlogger.jsonlogger.JsonFormatter",   # see note below
                "fmt": "%(asctime)s %(levelname)s %(name)s %(message)s",
                "rename_fields": {"asctime": "time", "levelname": "level", "name": "logger"},
            }
        },
        "handlers": {
            "stdout": {
                "class": "logging.StreamHandler",
                "stream": sys.stdout,
                "formatter": "json",
            }
        },
        "loggers": {
            service: {"handlers": ["stdout"], "level": level, "propagate": False},
        },
        "root": {"level": level, "handlers": ["stdout"]},
    })
    logger = logging.getLogger(service)
    logger.info("logging configured", extra={"service": service})
    return logger
```

Honest footnote, because the JSON formatter above is the one place stdlib needs help: `logging`'s built-in formatters emit text, not JSON objects with our `extra` fields. The class named in the snippet (`pythonjsonlogger`) is the one dependency this lesson does add (`uv add python-json-logger`) — or, with no dependency at all, a ~15-line custom `logging.Formatter` subclass that builds the dict and `json.dumps` it. This subject takes the custom formatter, keeping the dependency story at zero:

```python
import json
import logging


class JsonLinesFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        line = {
            "time": self.formatTime(record, "%Y-%m-%dT%H:%M:%S.%fZ"),
            "level": record.levelname.lower(),
            "service": getattr(record, "service", "api"),
            "logger": record.name,
            "msg": record.getMessage(),
        }
        for key in ("reqId", "orderId", "result", "customerId", "apiVersion", "userId"):
            if hasattr(record, key):
                line[key] = getattr(record, key)
        if record.exc_info:
            line["error"] = self.formatException(record.exc_info)
        return json.dumps(line, default=str)
```

What that logger writes, and why each part is there. A line looks like:

```json
{"time":"2026-11-21T12:40:03.512Z","level":"info","service":"api","logger":"payments","reqId":"9f1c...","msg":"payment settled","orderId":"42","result":"paid"}
```

1. **One line, one event, named fields.** Search for `orderId = 42` across a day, count `result = "mismatch"`, find every `error`. You can't do that with `print("Payment for order " + id + " done!!")`.
2. **`service` on every line**: so logs from all services can live in one place.
3. **Redaction** is a filter on the handler, next step — the safety net under the discipline of never logging secrets in the first place.
4. **Levels**: `INFO` for normal events worth keeping ("payment settled"), `WARNING` for something odd but handled ("webhook for unknown reference"), `ERROR` for something broken that a person should look at (with `exc_info` — that's where the full traceback goes, while the client gets the calm problem response). `DEBUG` for detail you only want while investigating, off in production.

In production, the JSON goes to standard output, and the platform (Docker, Production Config and Docker 3) collects it. A log collector (Loki, Elasticsearch, a hosted service) makes it searchable. Programs should only write to standard output; where logs end up is the platform's job. (On a laptop, `docker compose logs` output is piped through `jq` or a small pretty-printer you write once.)

## Step 1 (continued): redaction — the filter that always runs
<!-- bite: 04a8683c-206f-4f3d-8511-2505adc515c9 -->

Security 2 promised: no tokens, no passwords in logs. And here we also hide emails and phone numbers, because logs are read by many people and kept a long time. Log ids (`customerId: 7`), not personal details. The redaction is a `logging.Filter` that scrubs named keys from every record's `__dict__` extras *and* from the rendered message, so a stray `logger.info("hdr %s", headers)` still can't leak an authorization header:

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

Attached to the handler, it applies to every logger in the process — including third-party ones (`httpx`, `asyncpg`), which is exactly where a leaked header would come from. Redaction is the safety net, not the plan: the plan is Step 4's discipline of never passing secrets to a log call at all. Both, belt and braces, because belt alone has failed before.

One Python-shaped honesty point: dataclasses and Pydantic models have generated `__repr__`s that include every field. Logging `logger.info("user %s", user)` on an object with a password hash prints the hash — the repr *is* the leak. Hence the rule in Step 4, and hence `SecretStr` existing: fields declared `SecretStr` render as `**********` in reprs. Where a model is logged whole, sensitive fields are `SecretStr` or the object is never logged. (Batch 5's auth models already treat hashes as write-only internals; this is why that habit matters beyond the HTTP boundary.)

## Seeing a log line redacted
<!-- bite: 7d151fde-4007-4b9d-98ac-5115208f53d0 -->

What goes into the logger, and what comes out on standard output.

![A log call with orderId 42, result paid, an authorization header, a password and an email goes through the configured logger; the line that comes out is one line of JSON with time, level, service and reqId added, orderId and result kept, and the authorization header, password and email replaced with [hidden] by the redacting filter](../../../images/fa-redact.svg)

## Step 2: request logs
<!-- bite: 86fda0b2-1d7a-4474-9671-9456283912c4 -->

Our middleware's hand-written request logger becomes a thin wrapper around the configured logger, and the per-request logger is a `logging.LoggerAdapter` carrying the request id — the stdlib spelling of a child logger:

```python
class RequestLoggerAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        return msg, {**kwargs, "extra": {**kwargs.get("extra", {}), "reqId": self.extra["reqId"]}}
```

The request-id middleware (already outermost in our stack) sets `request.state.req_id`; logging middleware after it builds the adapter once per request and stores it on `request.state.log`. Services that see the request log through it; services that don't (the worker) receive the logger as a dependency, like everything else — that's what all those `log` parameters since Payments and Webhooks 1 were waiting for.

Each request gets one log line when it finishes, with method, path template (never the raw URL — Observability 2's cardinality lesson starts here), status, duration, request id, and our extra fields (`apiVersion` from the mount the request arrived on, `userId` when peek-authenticated). The error handler logs unexpected errors through the same adapter with `exc_info=True`; that's where the full detail goes, while the client gets the calm problem response.

**Versioning 2's v1 metric** starts as a log field: `apiVersion` above. In part 2 it becomes a real counter.

## Step 3: one id across every service
<!-- bite: fc1ea354-051d-4bd7-99a4-82a5ac551dfd -->

A request id works inside one service. Bayo's payment crosses four: the webhook arrives at the API, the outbox row is written, the relay publishes to the stream, notifications reads it and calls the API back over gRPC. To follow it, the id must travel with it.

1. **HTTP**: Errors and Structured Responses 2 already reads `X-Request-Id` from incoming requests if it's there, and sends it back.
2. **gRPC**: send it in metadata. In notifications' client wrappers, `metadata=(("x-request-id", req_id),)`; in the API's handlers, read it from `context.invocation_metadata()` and make the log adapter with it. (Batch 9's interceptor is the natural carrier: it already touches every call.)
3. **Events**: put it in the envelope. Add an optional `correlation_id` to `contracts/events.py`'s `Envelope`; `add_to_outbox` takes it from the request that caused the change; notifications reads it and logs with it. The relay copies it through unchanged because it publishes the stored envelope.

Then "everything that happened to Bayo's payment" is one search: `reqId = 9f1c...` across all services.

In practice, part 3's tracing does most of this for you, with a standard id called a **trace id** that tools understand. But the idea is exactly this, and the events part (the stream) still needs your help.

## Seeing one id travel
<!-- bite: 866661c9-2b30-4e44-bfb7-7e419c0260c4 -->

How one request id crosses every hop of Bayo's payment.

![The id 9f1c arrives on the webhook as the X-Request-Id header, is stored as correlationId in the outbox row, travels in the event envelope through events:orders, is logged by notifications, and goes back to the API in gRPC metadata as x-request-id, so one search for reqId 9f1c finds every line](../../../images/fa-one-id.svg)

## Step 4: what to log, and what not to
<!-- bite: b60ec4bd-a4c5-49dd-8fc3-7a4a70faf437 -->

Good log lines answer "what happened, to what, with what result":

1. **Business events**: order placed, payment settled (with the result: `paid`, `already-settled`, `mismatch`), order ready, webhook signature failed, refund needed, MCP tool called.
2. **Decisions and refusals**: rate limit hit, permission denied, circuit opened.
3. **Failures with context**: which call, to whom, how long it took, the error code.

Don't log:

1. **Secrets**: tokens, passwords, API keys, signatures. Redaction is the safety net, not the plan.
2. **Personal data**: emails, phone numbers, names, addresses. Ids are enough.
3. **Whole request and response bodies.** They contain both of the above, sooner or later.
4. **Whole objects by repr.** A dataclass/Pydantic `__repr__` prints every field, hashes included. Log the model's *id fields*, or declare the sensitive ones `SecretStr`.
5. **Every loop iteration.** One line per thing that happened, not per line of code.

Remember MCP in Production 3: MCP tool calls are logged with who, which client, which tool, how long and the result code, and not their arguments. Same rule here.

## Step 5: testing redaction
<!-- bite: b19e8f27-8ff0-4ca8-a910-4b47b5cee1a6 -->

Redaction is the safety net for secrets, so test that it holds.

1. **Redaction**: configure the logger onto an in-memory stream (`io.StringIO` handler), log `{"password": "x", "email": "ada@test.example"}` as extras, and check neither value appears in the output.
2. **Request logs**: one `ASGITransport` request produces a line with the right `reqId`, `apiVersion`, and status; a forced `RuntimeError` route produces an `error` line *and* a calm problem response, with the traceback only in the log.
3. **Propagation**: a payment webhook in, a receipt out — collect every service's captured lines and check the same `reqId` appears in the API, the relay's publish line, and notifications' handling line.

## The Python in this lesson
<!-- bite: 3512779f-62fd-4c33-873b-f13addeb74b1 -->

1. **`logging.config.dictConfig({...})`**: One declarative dict configures formatters, handlers, filters and levels for the whole process. Called once at startup (the lifespan's first job, before anything logs).
2. **`logging.LoggerAdapter`**: Wraps a logger and injects fixed `extra` fields (our `reqId`) into every record it emits — the stdlib child-logger. `logger.info(msg, extra={"orderId": 42})` is how named fields get attached.
3. **`record.exc_info` + `formatException`**: Standard-library traceback rendering into the JSON `error` field. The client sees the calm problem; the log keeps the evidence.
4. **`logging.Filter` mutating `vars(record)`**: Filters see the record before formatting and may rewrite it — that's where redaction lives, covering third-party loggers too.
5. **`SecretStr` fields**: Pydantic renders them masked in `repr`, closing the "logged the whole object" leak at the type level.

## Your project so far
<!-- bite: 1fc0db36-c00f-4def-9875-c9d23148742b -->

```text
mama-put/
└── api + notifications + gateway/
    ├── app/shared/
    │   ├── logging_setup.py       ← NEW: dictConfig, JsonLinesFormatter, RedactingFilter
    │   └── request_logging.py     ← NEW: adapter per request, one line per request
    └── (factories call configure_logging first; print() calls retired service by service)
```

Only the new and changed files are shown. Each app configures its own logger with its own `service` name.

## Common mistakes
<!-- bite: 464018bb-e6b2-404d-8ac6-a903ba4148f1 -->

1. **Free-text prints.** Unsearchable, uncountable, and the first place a secret leaks. One configured logger, named fields.
2. **Logging secrets and hoping redaction catches them.** The filter is the net; not passing secrets to log calls is the plan. Both, always.
3. **Logging models whole.** Generated reprs include every field. Ids out, or `SecretStr` on the sensitive fields.
4. **Personal data for convenience.** Emails and phone numbers in logs outlive their purpose by months. `customerId` answers the same debugging question.
5. **A correlation id that stops at the service boundary.** The interesting bugs live between services. Carry it through metadata and envelopes.

## Check your understanding
<!-- bite: 553995fa-b690-4197-bde0-1d6e51fc581e -->

Try each one before you open the answer.

1. <!-- q: open id="82b2771b" -->
   A developer writes `logger.info("user %s", user)` where `user` is a Pydantic model with a password hash field. What lands in the log, and how does this lesson's design stop it?

   <details><summary>Answer</summary>

   The model's repr — every field, hash included — because Pydantic/dataclass reprs print all fields. Two defences: sensitive fields declared `SecretStr` render masked, and the discipline is to log ids (`userId`), never whole objects; the redacting filter then catches anything that slips through by key name.

   </details>

2. <!-- q: mcq id="ee82bd2d" -->
   Why stdlib `logging` + a small custom JSON formatter, rather than adding `structlog`?

   - [x] The custom formatter is ~15 lines, needs no new dependency, and `dictConfig` already covers handlers/filters/levels; structlog is the documented upgrade if processor needs grow
   - [ ] structlog can't emit JSON
   - [ ] stdlib is faster than any library
   - [ ] The subject forbids new dependencies

   <details><summary>Answer</summary>

   Dependency coherence: batch 1 justified each addition. `dictConfig` + a hand-rolled `JsonLinesFormatter` meets every need here (named fields, redaction filter, adapters) with zero installs; structlog earns its place when contextvar processors are needed, not before.

   </details>

3. <!-- q: exact id="3f04a58c" answer="1" -->
   Bayo's payment crosses the webhook, outbox, stream, notifications and a gRPC call back. How many hops carry the same correlation id? (Count the hops in the diagram.)

   <details><summary>Answer</summary>

   5 hops: webhook header → outbox row → event envelope/stream → notifications' logs → gRPC metadata back to the API. One search for that id finds every line.

   </details>

4. <!-- q: open id="1d0bce83" -->
   An unexpected exception in a route: what does the client see, and what does the log see?

   <details><summary>Answer</summary>

   Client: the calm `500` problem response with the request id (Errors and Structured Responses 2). Log: an `error` line with the same reqId, the exception's traceback in the `error` field via `exc_info`, and our context fields. Detail lives in logs; answers stay clean.

   </details>

5. <!-- q: gap id="da1c7229" answers="extra" -->
   Named fields beyond the message are attached to a stdlib log call through the `___` keyword mapping to record attributes.

   <details><summary>Answer</summary>

   `extra={"orderId": 42}` — stdlib copies those keys onto the `LogRecord`, where the JSON formatter picks the known ones up by name.

   </details>

## Practice
<!-- bite: 0ed04add-fb63-47d1-8f44-0208991b24ff -->

1. Replace the `print` calls service by service (API first) with the configured logger, request adapter, and redacting filter; retire prints in worker and notifications too.
2. Carry `correlation_id` end to end: webhook header → outbox envelope → notifications log → gRPC metadata back.

**Done when** one payment's `reqId` is findable in every service's captured output; a forced backend exception shows a traceback in logs and only a calm problem to the client; the redaction test passes with no secret substring in any line; and `grep -rn "print(" api/app notifications/app` returns only the formatter's own stdout wiring.

## Before moving on
<!-- bite: e956b364-0aeb-4304-a83b-5076bf0c21ff -->

Every event now lands in one searchable book: structured lines, redacted by default, followable across four services by a single id.

Logs answer "what happened". They don't answer "how much, lately" — how many payments failed in the last five minutes, or how slow the slowest got. That's metrics, next.

**Next:** [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2: Metrics]]. A metrics library, labels and cardinality, Prometheus, RED, and percentiles instead of averages.

## Related
<!-- bite: ee4108c1-4465-4226-92a8-dc664696216e -->

- [[backend/frameworks/fastapi/08-production/077-observability-3|Observability 3]] — traces, where the correlation id grows up
- [[backend/frameworks/fastapi/02-the-core-backend/010-errors-2|Errors and Structured Responses 2]] — the request id and error logging this builds on
- [[backend/frameworks/fastapi/04-who-can-do-what/030-security-1|Security 1]] — the never-log-secrets promise this lesson enforces

## About this lesson
<!-- bite: c4b18ec3-f548-4b1f-ac63-9e0861a28335 -->

- **Not run yet:** written from [[backend/frameworks/express/08-production/075-observability-1|Observability 1]] in FastAPI/stdlib idiom, and not run. Adaptations pinned: logging choice stated aloud — **stdlib `logging` with `dictConfig`** and a hand-rolled `JsonLinesFormatter` (zero new dependencies; `structlog` named as the future upgrade), because batch 1's dependency discipline prefers the smallest mechanism that meets the need; redaction is a `logging.Filter` scrubbing named keys on *every* record (third-party loggers included), taught alongside the Python-specific repr leak (`SecretStr` fields, log ids not objects); one correlation id travels HTTP header → outbox `correlation_id` envelope field → stream → notifications → gRPC `x-request-id` metadata; request logging uses a `LoggerAdapter` carrying `reqId` per request. Live-check risks: `dictConfig` key/shape details against the installed Python, formatter timestamp/extra-field handling, filter mutation of third-party records, and adapter `extra` key collisions with reserved `LogRecord` attributes.
- **Level:** Advanced. Lesson 75, part 1 of 3 on observability, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers structured JSON logs via stdlib `logging`/`dictConfig` (choice justified), redaction by filter, request logging with a per-request adapter, one correlation id across HTTP, outbox/stream and gRPC, and testing that secrets never reach a log line.
