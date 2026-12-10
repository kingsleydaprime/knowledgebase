---
id: 30e18230-f728-41c6-93df-ee3ccc179238
---

# gRPC 2: Errors, Deadlines, Streams and Safe Changes

The gRPC server answers `GetDish`. So what does a caller see when the dish doesn't exist, what stops one slow service freezing the rest, and how do you change a contract every service depends on?

## Before you start
<!-- bite: 798a82ce-6a37-43f4-8b72-46cd9a30b436 -->

You should have `menu.proto` and the gRPC server from [[backend/frameworks/express/53-grpc-1|gRPC 1]].

After this lesson you will be able to:

1. Turn our `AppError`s into gRPC status codes, with our own code in metadata.
2. Call the service from a reusable Node client and from `grpcurl`, always with a deadline, and stream messages from server to client.
3. Change a `.proto` file safely, using the same rules as Versioning 1.

## What a deadline is
<!-- bite: 215cee8c-eb64-46e5-883c-be3b8004ceeb -->

A deadline is the time by which the caller needs an answer. After it, the call is cancelled on both sides, so a slow service fails fast instead of freezing everything that waits on it.

This is part 2 of 2. We map errors, build the client with deadlines, add a stream, learn the rules for safe changes, and test it.

## Where we stopped
<!-- bite: 6355dfa4-1f0b-4d40-9325-c2e13425fca8 -->

Part 1 serves `GetDish` and `BatchGetDishes`. A thrown `AppError` comes out as a vague failure, there's no client of our own, and `WatchPortions` is declared but does nothing.

## Terms used in this lesson
<!-- bite: 01603062-c298-4f69-970b-4e040147a495 -->

1. **Status code**: This is gRPC's version of an HTTP status, like `NOT_FOUND` or `INVALID_ARGUMENT`.
2. **Deadline**: This is the time by which the caller needs an answer. After it, the call is cancelled on both sides.
3. **Metadata**: This is gRPC's version of headers: key-value pairs sent with a call.

## Step 1: errors as status codes
<!-- bite: 03d82a58-6883-4778-89c2-bc5cdf5ee9b9 -->

gRPC has its own small set of status codes. Our `AppError` kinds map onto them, `src/grpc/errors.ts`:

```ts
import * as grpc from "@grpc/grpc-js";
import { AppError, type ErrorKind } from "../shared/errors.ts";

const STATUS: Record<ErrorKind, grpc.status> = {
  invalid: grpc.status.INVALID_ARGUMENT,
  unauthenticated: grpc.status.UNAUTHENTICATED,
  forbidden: grpc.status.PERMISSION_DENIED,
  not_found: grpc.status.NOT_FOUND,
  conflict: grpc.status.ABORTED,
  rule_broken: grpc.status.FAILED_PRECONDITION,
  upstream: grpc.status.UNAVAILABLE,
};

export function toGrpcError(err: unknown): Partial<grpc.StatusObject> {
  if (err instanceof AppError) {
    const metadata = new grpc.Metadata();
    metadata.set("error-code", err.code);       // our stable code, like "dish-not-found"
    return { code: STATUS[err.kind], details: err.message, metadata };
  }
  console.error(err);
  return { code: grpc.status.INTERNAL, details: "internal error" };
}
```

The same `Record<ErrorKind, ...>` trick as Errors and Structured Responses 2's HTTP statuses: add a new kind and this file won't compile until it has a gRPC code too. Our own `code` travels in metadata, so a caller can tell `dish-not-found` from any other `NOT_FOUND`. And unexpected errors are hidden, as always; the details stay in our logs.

`UNAVAILABLE` has a special meaning: "try again, this is temporary". Calling Other Services Safely 1's retries only retry that one. Use it only for things that really are temporary.

## Seeing the status codes
<!-- bite: d1a7cc16-a5a6-44e6-abda-830342fcb87b -->

The whole mapping from this step.

![AppError kinds as gRPC status codes: invalid INVALID_ARGUMENT, unauthenticated UNAUTHENTICATED, forbidden PERMISSION_DENIED, not_found NOT_FOUND, conflict ABORTED, rule_broken FAILED_PRECONDITION, upstream UNAVAILABLE; our own code, like dish-not-found, goes in the error-code metadata](../../images/ex-grpc-status.svg)

## Step 2: calling it
<!-- bite: 39f96f61-91e1-468b-9c73-8d594278d776 -->

**From the command line.** `grpcurl` needs to know the messages. Give it the `.proto`:

```bash
grpcurl -plaintext \
  -import-path proto -proto mamaput/menu/v1/menu.proto \
  -d '{"id": "1"}' \
  127.0.0.1:50051 mamaput.menu.v1.MenuService/GetDish
```

```json
{
  "id": "1",
  "name": "Jollof rice",
  "priceKobo": "150000",
  "available": true,
  "portionsLeft": 12
}
```

Try `"id": "999"` and see `Code: NotFound`, and `"id": "abc"` for `InvalidArgument`.

(You can also add **server reflection** with `@grpc/reflection`, so tools can ask the server for its own schema and you can drop the `-proto` flags. Handy in development; leave it off in production for the same reason as GraphQL introspection.)

**From Node.** This is what the notifications service will do in Splitting Out a Microservice 3. `src/grpc/menu.client.ts`:

```ts
import * as grpc from "@grpc/grpc-js";
import { menuPackage } from "./load.ts";
import type { DishMessage } from "./menu.types.ts";

export function createMenuClient(address: string) {
  const client = new menuPackage.mamaput.menu.v1.MenuService(address, grpc.credentials.createInsecure());

  return {
    getDish(id: string, timeoutMs = 500): Promise<DishMessage> {
      return new Promise((resolve, reject) => {
        client.GetDish({ id }, { deadline: Date.now() + timeoutMs }, (err: grpc.ServiceError | null, dish: DishMessage) =>
          err ? reject(err) : resolve(dish),
        );
      });
    },
    close: () => client.close(),
  };
}
```

**Every call has a deadline.** `{ deadline: Date.now() + 500 }`: if there's no answer in half a second, the call fails with `DEADLINE_EXCEEDED`. gRPC also tells the *server* the deadline, so a server can give up on work nobody is waiting for. A call without a deadline can wait forever, and Calling Other Services Safely 1 is about why that's the start of most outages.

One client object is made once and reused. It keeps a single HTTP/2 connection open and sends many calls over it at the same time. Making a new client per call would throw that away.

## Step 3: streaming
<!-- bite: d1cc5d6e-778b-41ff-a072-86c6e8cd5956 -->

`WatchPortions` returns `stream PortionsChanged`: one request, then many messages, until someone hangs up. It's Real-time Updates 1's SSE idea, for services.

```ts
WatchPortions(call: grpc.ServerWritableStream<WatchPortionsRequest, PortionsChanged>) {
  const wanted = new Set(call.request.dishIds);
  const unsubscribe = menuEvents.subscribe((change) => {
    if (wanted.size === 0 || wanted.has(change.dishId)) call.write(change);
  });
  call.on("cancelled", unsubscribe);
},
```

The shape is the same as the kitchen stream: subscribe, write each event, clean up when the caller goes. `call.write` sends one message; `"cancelled"` fires when the client hangs up or its deadline passes. (`menuEvents` is published by the orders service each time portions change, through Redis like Real-time Updates 2's kitchen events. That's the practice.)

gRPC can stream in both directions too (`stream` on the request *and* the response), for things like a chat or a live game. We won't need it.

## Step 4: changing a `.proto` safely
<!-- bite: 70e3b959-3e80-420c-99f7-5e082ec8a0b6 -->

Every service that talks to this one was built from the same `.proto`. When you change it, old and new versions run side by side for a while, because you can't redeploy every service at the same instant. Protobuf is designed for that, as long as you follow its rules, which are [[backend/frameworks/express/20-versioning-1|Versioning 1]]'s rules, made precise:

**Safe:**

1. **Add a new field with a new number.** Old readers skip numbers they don't know. Old writers don't send it, so new readers get its default.
2. **Add a new RPC.** Old clients just don't call it.
3. **Rename a field.** The wire only has numbers, so the bytes don't change. (Your *code* changes, so do it carefully; JSON tools that use names will notice.)

**Breaking:**

1. **Changing a field's number**, or **reusing an old number** for something new. Old services read the new data as the old field. That's the onions-for-pepper mistake, and it corrupts data silently.
2. **Changing a field's type** (`int32` to `string`).
3. **Removing a field** without reserving its number.
4. **Changing what a field means** (kobo to naira, the most dangerous, again).

When you remove a field, reserve it, so nobody reuses it by accident:

```proto
message Dish {
  reserved 6;
  reserved "photo_url";
  // ...
}
```

The compiler then refuses any new field numbered 6 or named `photo_url`.

For a breaking change, make `mamaput.menu.v2`, serve both, move callers over, and retire `v1`, exactly like Versioning 2. Tools like `buf breaking` can check a change against the last version automatically; CI and Deployment 1's pipeline is a good place for that.

**Generating types instead of writing them.** We wrote `menu.types.ts` by hand. It's small, but it can drift from the `.proto`. Code generators (`ts-proto`, `protobuf-es`) produce the types for you. One thing to check with Node running TypeScript directly: the generated code must be "erasable" TypeScript (our `erasableSyntaxOnly` setting). Some generators produce TypeScript `enum`s, which aren't, so pick options that turn enums into plain string unions, or generate JavaScript with `.d.ts` files.

## Step 5: testing
<!-- bite: 5271bc88-9da3-441f-b74c-2f457044a2c2 -->

1. **Handlers are functions.** Call `createMenuGrpcHandlers(fakeMenuService).GetDish(...)` with a fake `call` (`{ request: { id: "1" } }`) and a callback that records what it got. No network.
2. **The real thing on a free port.** Start the server on `127.0.0.1:0` (port 0 picks a free one; `bindAsync` gives you the real port), make a client, and check: a dish comes back with `priceKobo` as a string; an unknown id gives `NOT_FOUND` with `error-code: dish-not-found` in the metadata; 101 ids give `INVALID_ARGUMENT`.
3. **Deadlines.** Give the fake menu service a 1-second delay and the client a 100 ms deadline. The call must fail with `DEADLINE_EXCEEDED` in about 100 ms, not 1 second.
4. **The contract.** A test that loads the `.proto` and checks `menu.types.ts` agrees with it (field names and types) stops the hand-written types from drifting.

## The TypeScript in this lesson
<!-- bite: 412d3150-13c0-4fad-abd2-980b5e22f817 -->

1. **`Record<ErrorKind, grpc.status>`**: The same complete-map trick as Errors and Structured Responses 2, with gRPC's codes as the values.
2. **`Partial<grpc.StatusObject>`**: `Partial<T>` makes every field of `T` optional. gRPC accepts an error object with just the fields you have.
3. **`new Promise<grpc.Server>((resolve, reject) => {...})`**: Wraps a callback-style function (`bindAsync`) in a promise, so callers can `await` it. You'll see this pattern whenever an older-style library uses callbacks.
4. **`(err: grpc.ServiceError | null, dish: DishMessage) => ...`**: The client callback's types, written out because the client's type is general.

## Your project so far
<!-- bite: 86fee7d7-422d-4fe9-a855-4e9d6be710ea -->

```text
mama-put-api/
├── package.json                  ← NEW: @grpc/grpc-js, @grpc/proto-loader
├── proto/
│   └── mamaput/menu/v1/
│       └── menu.proto            ← NEW: MenuService: GetDish, BatchGetDishes, WatchPortions
└── src/
    ├── server.ts                 ← starts Express on 3000 AND gRPC on 127.0.0.1:50051
    ├── grpc/
    │   ├── load.ts               ← NEW: loads the .proto (camelCase, int64 as text, defaults)
    │   ├── menu.types.ts         ← NEW: the message types, by hand, checked by a test
    │   ├── menu.server.ts        ← NEW: thin handlers over the menu service; startGrpcServer
    │   ├── menu.client.ts        ← NEW: one reusable client, every call with a deadline
    │   ├── errors.ts             ← NEW: AppError kinds → gRPC status codes, our code in metadata
    │   └── menu.grpc.test.ts     ← NEW: handlers, a real server on port 0, deadlines, the contract
    ├── menu/
    │   └── menu.service.ts       ← NEW: getMany(ids), through the cache
    └── graphql/ · kitchen/ · jobs/ · payments/ · orders/ · auth/ · shared/ · webhooks/ · admin/ · docs/ · db/
```

## Common mistakes
<!-- bite: 06e0fc19-09a0-4a48-a180-92153fefa49d -->

1. **Calls without deadlines.** One slow service then freezes every service that calls it.
2. **Reusing or renumbering fields.** Old and new services silently read each other's data wrong. `reserved` the old numbers.
3. **A new client for every call.** It throws away the shared connection. Make one, reuse it.
4. **Returning `INTERNAL` with the real error text.** It leaks internals to other teams' logs. Log it; send a plain message.
5. **`UNAVAILABLE` for errors that won't go away.** Callers will retry them over and over. Only for temporary failures.

## Check your understanding
<!-- bite: 86e06548-e5fa-415b-b4dc-1b7c6e796694 -->

Try each one before you open the answer.

1. <!-- q: open id="f5d72143" -->
   A new field `string description = 7;` is added to `Dish`. An old notifications service, built before the change, receives a `Dish`. What happens?

   <details><summary>Answer</summary>

   Nothing bad. The old service doesn't know field 7, so it skips it. Everything else reads normally.

   </details>

2. <!-- q: open id="58838c96" -->
   Someone removes `photo_url = 6`, and a month later adds `string spice_level = 6;`. What goes wrong?

   <details><summary>Answer</summary>

   Old services still think field 6 is `photo_url`. They read the spice level as a photo address, with no error at all. Reserving 6 when it was removed would have made the compiler refuse the new field.

   </details>

3. <!-- q: mcq id="ed852d1f" -->
   The menu service throws `notFound("Dish", "9")`. What does the gRPC caller see?

   - [x] NOT_FOUND, details "Dish 9 was not found.", and error-code: dish-not-found in metadata
   - [ ] INTERNAL with the stack trace
   - [ ] 404 Not Found
   - [ ] OK with an empty Dish

   <details><summary>Answer</summary>

   The kind maps to `NOT_FOUND`, the message goes in `details`, and our stable code travels in metadata.

   </details>

4. <!-- q: open id="79c95818" -->
   Why does the client set a deadline on every call?

   <details><summary>Answer</summary>

   Without one, a slow or stuck server makes the caller wait forever, and everything waiting on the caller waits too. A deadline turns "stuck" into a fast, clear `DEADLINE_EXCEEDED`.

   </details>

5. <!-- q: mcq id="e12d8c0e" -->
   A payment check fails because the database is down for a moment. Which status fits, so callers know to retry?

   - [x] UNAVAILABLE
   - [ ] FAILED_PRECONDITION
   - [ ] NOT_FOUND
   - [ ] INVALID_ARGUMENT

   <details><summary>Answer</summary>

   `UNAVAILABLE` means "temporary, try again". Use it only for failures that go away; permanent ones would be retried forever.

   </details>

## Practice
<!-- bite: b625a44a-f6b4-4ec4-8a66-4f857b4381a6 -->

1. Publish `menuEvents` when portions change (after placing an order, and on staff edits) through Redis, and finish `WatchPortions`. Watch it with `grpcurl -d '{}' ... MenuService/WatchPortions` while you place orders.
2. Add `@grpc/reflection` in development only, and call `GetDish` with `grpcurl` without `-proto`.
3. Write the contract test from step 8.
4. Add a `ListAvailableDishes` RPC with a `page_size` and `page_token`, the gRPC style of cursor pagination, reusing Pagination, Filtering, Searching, Sorting and Field Selection 2's cursor code.
5. Pretend to remove `photo_url`: replace it with `reserved`, then try adding a new field numbered 6 and read the error.

**Done when** `grpcurl` gets a dish, `NOT_FOUND` for an unknown one and `INVALID_ARGUMENT` for a bad id; the Node client fails fast on a short deadline; `WatchPortions` prints a message each time you place an order; and the gRPC port can't be reached from another machine on your network.

## Before moving on
<!-- bite: e988d601-0a0f-4b96-9bd6-4e34e33fa18d -->

Mama Put API now has three ways in: REST for everyone, GraphQL for the phone app, gRPC for our own services. All three are thin doors over the same services.

There's one more kind of client knocking, and it's very new. Customers are starting to ask AI assistants things like "order me two plates of jollof from Mama Put for lunch". For an assistant to do that, it needs to discover what Mama Put can do (read the menu, check an order, place one) and call it safely. There's now a standard for exactly that: the Model Context Protocol. Mama Put becomes an MCP server.

**Next:** [[backend/frameworks/express/55-mcp-server-1|Building an MCP Server 1]]. What MCP is, a first tool, and errors an AI model can act on.

## Related
<!-- bite: 015a0d37-de75-4451-aec7-f4492e676b29 -->

- [[backend/frameworks/express/53-grpc-1|Previous: gRPC 1]]
- [[backend/frameworks/express/66-calling-services-safely-1|Calling Other Services Safely]] — deadlines, retries, circuit breakers and authentication for these calls
- [[backend/frameworks/express/20-versioning-1|Versioning]] — the same "add, don't change" rules
- [[backend/03-api-engineering/index|API Design]] — REST, GraphQL and gRPC side by side

## About this lesson
<!-- bite: 1b057a9f-7aef-45aa-8587-0c891522bb8d -->

**Level:** Advanced. Lesson 54, part 2 of 2 on gRPC, in [[backend/frameworks/express/index|Express]]. Covers `AppError` kinds as gRPC status codes with our code in metadata, a reusable client with deadlines, `grpcurl`, server streaming, safe `.proto` changes (new numbers, `reserved`, never renumber), and testing handlers, a real server and deadlines. Split from the single "gRPC" lesson on 2026-12-09.
