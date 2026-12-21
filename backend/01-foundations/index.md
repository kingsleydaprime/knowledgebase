# 01. Foundations

**This section is what a backend is for, what happens to one request from the moment it arrives to the moment it's answered, and how a backend handles many requests at once.**

Everything else in the subject assumes these lessons. The first two say what a backend is responsible for and build a web server by hand. The next three follow one request through the nine stages every framework has, and put them in the wrong order on purpose to see what breaks. The last four are about concurrency: the three models a runtime can use, and the limits that actually decide how much runs at once. That part is what turns [[backend/frameworks/index|the framework subjects]] from twenty things to memorise into three ideas and twenty vocabularies.

## Lessons

Each lesson adds a file to `server/`, the start of Mama Put's backend, with only Node's built-in modules, and a TypeScript lab that checks it. The lessons are written first and run later: each says so at the end until its lab has been run.

### What a backend is

1. [[backend/01-foundations/01-what-a-backend-is/index|01 — What a Backend Is]]: the four jobs of every backend, "never trust the client", and a checkout that charges ₦1 for two plates of jollof until it stops trusting the app.
2. [[backend/01-foundations/02-http-servers/index|02 — HTTP Servers]]: a server by hand, a router that tells 404 from 405, input from the path, query string and body, and middleware that forgets `next()`.

### The request lifecycle

3. [[backend/01-foundations/03-the-request-lifecycle-1/index|03 — The Request Lifecycle 1: Nine Stages and the Onion]]: the nine stages as a funnel of decreasing distrust, and `compose`, where every layer runs on the way in and on the way out.
4. [[backend/01-foundations/04-the-request-lifecycle-2/index|04 — The Request Lifecycle 2: An Honest Boundary]]: parse, don't validate; ownership in the query and 404 for someone else's order; response shapes that list what may leave; and one error table.
5. [[backend/01-foundations/05-the-request-lifecycle-3/index|05 — The Request Lifecycle 3: Order Matters]]: the whole server with the order as a setting, a rate limit and CORS behind auth, errors inside the limiter, metrics by template, and a symptom-to-stage table.

### Runtime and concurrency models

6. [[backend/01-foundations/06-runtime-and-concurrency-models-1/index|06 — Runtime and Concurrency Models 1: Three Ways to Serve Many]]: thread per request, the event loop and green threads, and Little's law showing why a slow database kills a 200-thread server with its CPU at 3%.
7. [[backend/01-foundations/07-runtime-and-concurrency-models-2/index|07 — Runtime and Concurrency Models 2: The Event Loop, Measured]]: 300 ms of work stalling ten unrelated requests, a worker thread fixing it, the p99 signature, and event-loop delay.
8. [[backend/01-foundations/08-runtime-and-concurrency-models-3/index|08 — Runtime and Concurrency Models 3: Node's Hidden Queues]]: libuv's 4 threads full of password hashes while the loop looks idle, and microtasks starving a timer.
9. [[backend/01-foundations/09-runtime-and-concurrency-models-4/index|09 — Runtime and Concurrency Models 4: The Limits Really in Charge]]: a fan-out of 1,000 against a limit of 10, the wait for a database connection, and how the model shapes every framework.

## By the end you'll be able to

Say what a backend is responsible for and refuse to trust the client; write a server, a router and middleware by hand; name the nine stages of a request and put them in the right order with a reason for each; keep a backend's boundary honest; name the three concurrency models and what fails in each; and find a blocked event loop, a full thread pool, a flood of calls or a hidden wait for a connection. Your `server/` folder will have `checkout.ts`, `http.ts`, `onion.ts`, `boundary.ts`, `app.ts`, `models.ts`, `loop.ts`, `queues.ts` and `limits.ts`, each with its tests.

## The three rules

1. **The client says what it wants; the backend decides what's true.** Check, price and authorise everything on the server.
2. **Order is behaviour.** The same stages in a different order let password guessers through, break every browser, or hide every failure from your metrics.
3. **Ask "what happens if something blocks?"** The answer is your concurrency model, and it decides how the backend fails under load.

## Related

- [[backend/index|Backend subject]] · [[backend/02-networking-and-protocols/index|02. Networking and Protocols]]: the bytes underneath.
- [[backend/04-structuring-a-backend/index|04. Structuring a Backend]]: what stage 6 looks like inside.
- [[networking/index|Networking]]: TCP, HTTP and TLS in depth.
- [[backend/interview/02-node-runtime-and-api|Node runtime interview]] · [[backend/interview/01-production-debugging|production debugging interview]].

## About this section

- **Level:** beginner to intermediate.
- **Checked:** not run yet; each lesson says so at the end until its lab has been run.
