---
id: 63303d8b-a8ac-4b1f-9f24-50b5a9e9a381
---

# Observability 1: Logs You Can Search

**Observability means that you can see from the outside what your programs are doing right now, without changing them first.**

## Before you start
<!-- bite: 0bace688-d3bb-52eb-aba9-2f8036a70b67 -->

You should know what a filter is, from [[backend/frameworks/spring-boot/02-the-core-backend/005-middleware|Middleware]].

You should also know the gateway and its request number, from [[backend/frameworks/spring-boot/07-more-than-one-service/072-api-gateway|API Gateway]].

After this lesson you will be able to:

1. Write logs that a program can search.
2. Follow one request through four programs with one search.
3. Keep passwords, tokens and phone numbers out of your logs.
4. Decide what's worth a line.

## What observability is
<!-- bite: 3b8c4040-8291-5e0e-825b-19d2f38f46fd -->

Friday, 12:45. Bayo calls: "My food was ready long ago, and nobody told me!"

Where do you look? The gateway, the app, the worker and `notifications` all write to their own window. Thousands of lines, and none of them says "Bayo".

> **Observability is how well you can understand what's going on inside of a system from what it tells you: its logs, metrics and traces.**

1. **Logs** say what happened, one line for each thing.
2. **Metrics** are numbers over time, like "orders per minute". That's [[backend/frameworks/spring-boot/08-production/078-observability-2|part 2]].
3. **Traces** show the way of one request and how long each step took. That's [[backend/frameworks/spring-boot/08-production/079-observability-3|part 3]].

Tests tell you that the code was right yesterday. These three tell you what it does now, with real customers.

## Think of it like this
<!-- bite: 2aa3ca87-f8e0-5c49-9dff-cfa3a979757f -->

Mama has three things on her counter.

In her notebook she writes: "12:40, Bayo paid. 12:41, no more jollof." Those are logs.

On a board she counts plates with little lines. One look, and she knows whether it's a good day. Those are metrics.

And each order has a slip of paper. It goes from the counter to the kitchen and back, and everybody writes the time on it. That's a trace.

**Where the picture stops working.** Mama can read her whole notebook. Our programs write a thousand lines in a minute. So a program must be able to read them, not only a person.

## Terms used in this lesson
<!-- bite: 4806944c-3e5e-566d-84ee-66837065d40f -->

1. **Structured log**: Each line is JSON with named fields.
2. **Level**: How bad it is: `DEBUG`, `INFO`, `WARN`, `ERROR`.
3. **MDC** (Mapped Diagnostic Context): A little box that belongs to the thread. What's in it is added to each log line.
4. **Correlation id**: One number for all the work that belongs together. Ours is `requestId`.

## Step 1: JSON instead of sentences
<!-- bite: 6ae5588b-65c1-51c3-9bba-bc14deab61a0 -->

Spring Boot can do this without any library. In `application.properties`:

```properties
# Empty: lines for people. "logstash": one JSON object in each line, for programs.
logging.structured.format.console=${LOG_FORMAT:}
logging.structured.json.customizer=com.mamaput.mamaput.shared.HidePrivateThings
logging.structured.json.add.service=app
logging.pattern.correlation=[%X{requestId:-}] 
```

On your laptop nothing changes, because `LOG_FORMAT` is empty. In production you set `LOG_FORMAT=logstash`, and each line looks like this:

```json
{"@timestamp":"2026-12-31T17:06:49.311+01:00","message":"order 1 is ready","logger_name":"com.mamaput.mamaput.orders.OrdersService","level":"INFO","requestId":"4ef5df2a-c5e7-481f-beb2-5b22d9281d00","orderId":1,"orderStatus":"ready","service":"app"}
```

(I've left out three fields that we don't need here.)

Why is this better than a sentence? Because now you can ask questions. "All lines with status 500." "All about order 42." "Which path takes longer than a second?" With sentences, you'd have to guess what each programmer wrote.

And where do the logs go? **Always to the console, never into a file.** Whoever starts the program, like Docker, collects them from there.

## Step 2: fields, not only words
<!-- bite: 023409a3-5ab4-566f-9bb5-6fac3f4ad15d -->

Until now, our filter wrote with `System.out.println`. That was fine for lesson 5. Now it uses a logger:

```java
    /** One line for each request. Without the part after the question mark: a ticket or an email may be in there. */
    private static void write(HttpServletRequest request, int status, long ms) {
        Level level = status >= 500 ? Level.ERROR : Level.INFO;   // a 404 is no trouble of ours
        var line = LOG.atLevel(level).addKeyValue("method", request.getMethod()).addKeyValue("path", request.getRequestURI())
                .addKeyValue("status", status).addKeyValue("ms", ms);
        if (request.getAttribute(AuthenticateFilter.CURRENT_USER) instanceof AuthUser user) {
            line = line.addKeyValue("userId", user.id());
        }
        line.log("{} {} -> {} ({} ms)", request.getMethod(), request.getRequestURI(), status, ms);
    }
```

`addKeyValue` makes a field of its own. The message is for people, the fields are for programs.

Two decisions are in here:

1. **A 404 is `INFO`, a 500 is `ERROR`.** If a customer mistypes an address, that's not our trouble. Whoever looks for errors must only find things that somebody has to repair.
2. **Nothing after the question mark.** The kitchen's screen sends its ticket there.

## Step 3: a box for each thread
<!-- bite: 587db583-6281-5b4d-a459-13127f6517ca -->

Every line should have the `requestId`. Do we have to give it to each method now? No. SLF4J has a box for each thread, the MDC. Whatever is in it gets into each line of this thread.

```java
    /** Null if nobody asked for this work, for example if the clock started it. */
    public static String id() {
        return MDC.get(KEY);
    }

    /** From another program. What doesn't look like a number of ours doesn't get into our logs. */
    public static String checked(String theirs) {
        return theirs != null && GOOD.matcher(theirs).matches() ? theirs : null;
    }

    /** Always closed at the end. Threads are used again, and the next customer must not get this number. */
    public static Step follow(String id) {
        String before = MDC.get(KEY);
        set(id);
        return () -> set(before);
    }
```

**Whatever you put in must come out again.** A thread works for Ada first, and then for Bayo. If Ada's number is still there, you'll look for the mistake in the wrong place for hours. So `follow` gives back something that closes itself, and we use it with `try (…)`.

And why does `checked` look so closely? The number comes from outside. If somebody sends `1\nERROR all money is gone`, they'd write a line of their own into our logs.

## Step 4: over the border
<!-- bite: 78646a33-625a-519c-a5bd-d46df66a73cd -->

![One number travels with the work. The gateway gives the request the number 9f1c. The app gets it in a header, and writes it into its log, into the job and into the event. The worker finds it in the job, notifications finds it in the event, and sends it along when it asks the app](../../../images/sb13-one-number.svg)

The box belongs to a thread. A job runs on another thread, in another program, maybe an hour later. So the number has to be written down with the work:

```sql
-- The request because of which we wrote this job down. Null for jobs that the clock starts.
ALTER TABLE jobs ADD COLUMN request_id text;
```

`PgJobsStore.add` saves `Trail.id()`. And the worker takes it out again:

```java
    void run(JobHandler handler, Job job) {
        try (var step = Trail.follow(job.requestId())) {   // the same number as in the app, maybe hours later
            runNow(handler, job);
        }
    }
```

It's the same everywhere:

| Border | Where the number is |
|---|---|
| gateway → app | the header `X-Request-Id` |
| app → worker | the column `jobs.request_id` |
| app → `notifications` | the field `requestId` in the event |
| `notifications` → its own `Sender`, later | the column `messages.request_id` |
| `notifications` → app | the gRPC header `x-request-id` |

If you forget one, the trail ends there.

## Step 5: a new field in an old event
<!-- bite: ae2068c6-22a0-5c64-b120-62e6da80e793 -->

`requestId` is a new field in our events. We've said in [[backend/frameworks/spring-boot/07-more-than-one-service/063-splitting-out-a-microservice-1|lesson 63]] that a new field is always fine. It is, for whoever doesn't know it.

But `notifications` does know it now. And in the stream are still events from yesterday, without it! Our reader says: "a field that we need is missing", and puts them aside. Nobody gets their receipt, because of a number for the logs.

So the event looks for itself what it really needs:

```java
    /** Without these, we can't do anything with it. Without a requestId, we only log less. */
    public Event {
        Objects.requireNonNull(id, "id");
        Objects.requireNonNull(type, "type");
        Objects.requireNonNull(occurredAt, "occurredAt");
        Objects.requireNonNull(data, "data");
        if (version < 1) {
            throw new IllegalArgumentException("version");
        }
    }
```

I only noticed this because our reader is so strict. A test now reads an event without the number.

## Step 6: a safety net
<!-- bite: 76f2f737-5124-552e-b531-8129ab6cc10b -->

You know that you shouldn't log passwords. But one day, somebody logs a whole request, or an exception has an email in its text. And logs are kept for months, and many people can read them.

```java
/** The safety net. Nobody should log these things. But one day somebody does, and logs are kept for a long time. */
public class HidePrivateThings implements StructuredLoggingJsonMembersCustomizer<Object> {

    private static final Map<Pattern, String> PRIVATE = Map.of(
            Pattern.compile("eyJ[\\w-]+\\.[\\w-]+\\.[\\w-]*"), "[token]",
            Pattern.compile("(?i)bearer\\s+[^\\s\"]+"), "[token]",
            Pattern.compile("[\\w.+-]+@[\\w-]+\\.[\\w.-]*\\w"), "[email]",
            Pattern.compile("\\+\\d{9,15}\\b"), "[phone]",
            Pattern.compile("(?i)(password|secret|refreshToken|accessToken)(\"?\\s*[=:]\\s*\"?)[^\\s\",}\\]]+"), "$1$2[hidden]");

    @Override
    public void customize(Members<Object> members) {
        members.applyingValueProcessor(ValueProcessor.of(String.class, HidePrivateThings::hide));   // each text in the line
    }

    static String hide(String text) {
        String safe = text;
        for (var rule : PRIVATE.entrySet()) {
            safe = rule.getKey().matcher(safe).replaceAll(rule.getValue());
        }
        return safe;
    }
}
```

Spring Boot calls this for each line before it's written. It looks at every text in it: the message, the fields and the exception.

**It's a net, not a permission.** It doesn't know Ada's name or her address. The rule is still: log `customerId`, not the customer.

It also only works for the JSON. On your laptop, you see everything, and that's one more reason to have no real data there.

## Step 7: what's worth a line?
<!-- bite: 5847138b-42a2-54f2-a06e-8f4480e0b9dd -->

**Yes:**

1. Things that happen in the shop: "order 42 is paid", "order 42 is ready".
2. When we refuse something, or try something again, and why.
3. Failures, with everything you'd need: what we called, how long it took, what they said.

**No:**

1. Secrets and personal things.
2. Whole requests and answers.
3. One line for each round of a loop.
4. "Entering method X". If you need that, use a debugger.

Ask yourself: "It's Friday, 12:45, and Bayo is on the phone. Does this line help me?"

## Trying it
<!-- bite: 2bbf5e4c-ea4d-5cb3-90d7-f9084497425c -->

I started all four programs with `LOG_FORMAT=logstash`, and a cook marked an order as ready. The gateway's answer has the number in its header `X-Request-Id`. Then one search with `jq` over all logs:

```bash
cat *.log | jq -R 'fromjson? | select(.requestId == "9f1c…") | [.service, .message]' -c
```

```text
["app","order 1 is ready"]
["app","PATCH /orders/1/status -> 200 (66 ms)"]
["gateway","PATCH /orders/1/status -> 200 (79 ms)"]
["worker","send-webhook 6d05197d-…: failed, ResourceAccessException, again in 31 s"]
["notifications","heard order.ready"]
["app","notifications read the contact of customer 1"]
["app","mamaput.customers.v1.CustomerLookup/GetContact -> OK"]
["notifications","READY went out by EMAIL"]
```

Look at the worker's line. Okada Riders wasn't running, so our webhook to them failed. Nobody had asked about that, but the search shows it.

That is the whole way of Bayo's message, through four programs. `-R` and `fromjson?` skip lines that aren't JSON, like what our pretend email company prints.

If you only know the order, search for `orderId` first. One of the lines has the number, and then you search for that.

## Your project so far
<!-- bite: a2b654cb-cb14-5efa-9fd4-1162454cfdce -->

```text
mama-put/
├── contracts/order.*.v1.json                   ← a requestId in each
├── gateway/…/Edge.java                         ← one line for each request
├── src/main/
│   ├── resources/application.properties        ← LOG_FORMAT
│   ├── resources/db/migration/V029__job_trail.sql   ← new
│   └── java/…/mamaput/
│       ├── shared/Trail.java                   ← new: the box
│       ├── shared/HidePrivateThings.java       ← new: the safety net
│       ├── shared/LogRequestsFilter.java       ← a logger with fields
│       ├── grpc/CallLog.java                   ← new: one line for each gRPC call
│       └── jobs/Worker.java                    ← takes the number out of the job
└── notifications/                              ← Trail and HidePrivateThings, too, and V006
```

`Trail` and `HidePrivateThings` are copied into each program. That's a little ugly. A shared library would tie the programs together, and for two small classes that's not worth it.

## Common pitfalls
<!-- bite: 4926f3ff-a3f3-573d-8a22-fc70b8dee64e -->

1. **Everything is an `ERROR`.** Then nobody looks at errors any more.
2. **Forgetting to empty the box.** The next customer gets the wrong number.
3. **Writing into files.** The disk is full one day, and in a container they're gone after a restart.
4. **Putting values only into the text.** `"paid " + id` can't be searched as a field.
5. **Trusting the net.** It only catches what it knows.

## Check your understanding
<!-- bite: a07a2e57-6b2c-519d-b33f-593926a8b247 -->

Try each one before you open the answer.

1. <!-- q: mcq id="0798c242" -->
   A customer asks for `/menu/999`, which doesn't exist. Which level does the line get?

   - [x] `INFO`
   - [ ] `ERROR`
   - [ ] `DEBUG`
   - [ ] None, it isn't logged

   <details><summary>Answer</summary>

   Nothing of ours is broken.

   </details>

2. <!-- q: mcq id="661d8fcf" -->
   Why does the job save the request's number in the database?

   - [ ] So that it can't be done twice
   - [ ] Because jobs need a primary key
   - [x] The worker is another program, and the box doesn't travel by itself
   - [ ] So that the customer can see it

   <details><summary>Answer</summary>

   The box belongs to one thread in one program.

   </details>

3. <!-- q: open id="296cd81c" -->
   What happens if a program puts a number into the MDC and never takes it out?

   <details><summary>Answer</summary>

   The thread is used again for somebody else. Their lines then carry the wrong number.

   </details>

4. <!-- q: open id="94f71cac" -->
   `HidePrivateThings` hides emails. May we log emails now?

   <details><summary>Answer</summary>

   No. It's a safety net. It can miss some, it only works for JSON, and the id of the customer is enough.

   </details>

5. <!-- q: exact id="d23d6250" answer="NULL" -->
   A job that the clock starts at 3 in the morning has no request. What's in its column `request_id`? Write the SQL word.

   <details><summary>Answer</summary>

   Nobody asked for it.

   </details>

## Practice
<!-- bite: c13ad468-3dd6-5b79-95ff-b494ac31f7d0 -->

1. Search the logs for all requests that took longer than 200 ms. Use `jq` and the field `ms`.
2. Add a rule for card numbers to `HidePrivateThings`: 16 digits. Does your test with a payment's reference still pass?
3. The kitchen's history from lesson 75 has no `requestId`. Does it need one? Find a reason for each side.

**Done when** you can give one number to `jq` and read the story of one order through all programs.

## Before moving on
<!-- bite: 349edbac-86b8-5bf6-b50c-f84b25872eb5 -->

Now you can answer: "What happened to Bayo?" You have a name or a number, and you search.

But you can't answer: "How's it going right now? Is it slower than yesterday?" Nobody can read a thousand lines a minute. For this, we need numbers.

**Next:** [[backend/frameworks/spring-boot/08-production/078-observability-2|Observability 2: Metrics]].

## Related
<!-- bite: 468171eb-283c-5d97-b359-5637d55a0dd2 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/076-cqrs-2|Previous: CQRS 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/011-errors-2|Errors 2]]: where the request's number was born
- [[backend/frameworks/express/08-production/075-observability-1|The same lesson in Express]], with the library pino

## About this lesson
<!-- bite: ab06d48f-e19e-4199-8c9f-847408323b3c -->

- **Run:** 2026-12-31, on Spring Boot 4.2.1, Java 21, PostgreSQL 18 and Valkey, with all four programs. @@TESTS@@ Not tried: a real log collector like Loki.
- **Level:** Advanced. Lesson 77, part 1 of 3 on observability, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers structured logging, SLF4J fields, MDC, one id over HTTP, gRPC, events and jobs, and hiding private data.
