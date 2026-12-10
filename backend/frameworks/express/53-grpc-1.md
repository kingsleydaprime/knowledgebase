---
id: 2a1098f6-28b1-4d8e-a462-485573deebc3
---

# gRPC 1: A .proto and a Server

Soon our own services will ask the main API "what's dish 1 called?" thousands of times a day. JSON over HTTP is loose and wordy for that. So how should services talk to each other, with a contract both sides can check?

## Before you start
<!-- bite: fcfaa2d0-229d-4635-9cf0-47a57d4c7434 -->

You should have the REST and GraphQL APIs from [[backend/frameworks/express/52-graphql-2|GraphQL 2]], both built on the same services.

After this lesson you will be able to:

1. Explain what gRPC gives services that JSON over HTTP doesn't, and why browsers rarely use it.
2. Write a `.proto` file: a package, a service, messages, field numbers.
3. Serve it from Node with `@grpc/grpc-js`, next to Express, using the same services.

## What gRPC is
<!-- bite: 6d421b88-7f93-4607-b54a-fca560130b10 -->

**gRPC is a way for one program to call a function in another program over the network as if it were a local function. You describe the functions and their messages in a `.proto` file, both sides are built from that file, and the messages travel as small binary Protocol Buffers over HTTP/2.** REST and GraphQL are built for clients far away that you don't control. gRPC is built for services you *do* control, talking to each other quickly and strictly, many times a second.

This is part 1 of 2. Here we see what gRPC is for, write the `.proto` file, and serve it. Part 2 maps our errors to gRPC codes, calls it with deadlines, streams, and changes the `.proto` safely.

## What to install
<!-- bite: aaddbd07-e420-4dfe-8d96-3ae9f5232b2a -->

1. **Two npm packages**, in the `api` folder:

   ```bash
   npm install @grpc/grpc-js @grpc/proto-loader
   ```

   `@grpc/grpc-js` is gRPC itself for Node (server and client). `@grpc/proto-loader` reads `.proto` files when the program starts.

2. **`grpcurl`**, a command-line tool for calling gRPC services, like `curl` for REST. It's in most package managers (`brew install grpcurl`, `dnf install grpcurl`), or download it from its GitHub releases page. You only need it for trying calls by hand.

3. **Not needed: `protoc`**, the Protocol Buffers compiler. Many gRPC tutorials start by installing it to generate code from `.proto` files. We don't generate code: `proto-loader` reads the `.proto` file at start-up instead (step 7 explains the trade-off). The `.proto` file in step 2 is just a text file you create, `proto/mamaput/menu/v1/menu.proto`.

For syntax colours, install a Protocol Buffers extension in your editor (in VS Code, "vscode-proto3" or Buf's extension).

## Where we stopped
<!-- bite: 265a2250-699d-49de-b896-23dcc943f0d2 -->

In [[backend/frameworks/express/60-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], sending emails and texts moves out of the main API into its own **notifications service**. To write "Your jollof rice (x2) is ready!", it needs the dish's name. It will ask the main API, for every message, all day.

Could it use the REST API? It could. But look at what it would be signing up for:

1. **No contract it can check.** It would read `res.body.data.name` and hope. If someone renames a field, it finds out in production.
2. **Text where numbers would do.** JSON sends `"priceKobo":150000` as 18 characters, field name and all, every time.
3. **Our public API's concerns.** Versions for old phones, rate limits for strangers, CORS, presenters for customers. None of that is for an internal service.

What services want from each other is different: a strict, shared contract, small fast messages, and built-in deadlines. That's what gRPC is for.

## Think of it like this
<!-- bite: 5aa0977f-7165-47b6-8790-c4d92f44dfb5 -->

When Mama sends her son to the market, she doesn't say "buy some stuff". She writes a list on a form they both know: "Line 1: tomatoes, how many. Line 2: pepper, how many." She fills in numbers; he reads numbers. No long sentences, no confusion about what "some" means.

And she adds: "Be back in 30 minutes. If the tomato seller isn't there, don't wait all day."

The form is the `.proto` file. The numbers on the lines are field numbers. The 30 minutes is a deadline.

**Where the picture stops working.** If Mama adds a new line to the form, her son's old copy of the form doesn't have it. With gRPC, that's fine *by design*: old readers skip lines they don't know. But she must never reuse an old line number for something new, or he'll buy pepper when she meant onions.

## Terms used in gRPC
<!-- bite: d2df53e5-b4bf-493a-8e41-02d034173c82 -->

1. **Protocol Buffers (protobuf)**: This is a way of turning structured messages into compact binary, and back, using a schema both sides share.
2. **`.proto` file**: This is the schema: the messages and the services, written in protobuf's own language.
3. **Message**: This is a structure with numbered, typed fields, like `Dish { string id = 1; string name = 2; }`.
4. **Field number**: This is the number after each field. On the wire, the field is identified by its number, not its name.
5. **Service** and **RPC**: A service is a group of functions; each function is an RPC (remote procedure call), with one request message and one response message.
6. **Unary** and **streaming**: A unary RPC is one request, one response. A streaming RPC sends many messages one way, or both ways.

## Step 1: what gRPC gives you
<!-- bite: ec003778-3d07-42d6-b8c7-4777df7aebee -->

| | REST + JSON | gRPC |
|---|---|---|
| Contract | Optional (OpenAPI, written beside the code) | Required: the `.proto` file is the API |
| Message size | Text, field names repeated | Binary, field numbers, much smaller |
| Speed | Parse JSON on each side | Fast binary encoding, one HTTP/2 connection reused for many calls at once |
| Timeouts | You remember to add them | Deadlines are part of every call, and travel to the next service |
| Streaming | SSE (one way), WebSockets | Built in, both directions |
| Generated clients | Optional | In almost every language from the same `.proto` |
| Browsers | Natively | Not directly; needs a proxy or gRPC-Web |
| Reading it by hand | `curl` and your eyes | Needs tools; the bytes aren't readable |

Those last two rows are why gRPC is mostly *between services*: browsers can't speak plain gRPC, and you can't debug it by looking at it. For internal calls, nobody needs to read it by hand, and every other row is a win.

## Step 2: the `.proto` file
<!-- bite: 8d1607fc-f77f-450f-9497-dab9c214e9cf -->

`proto/mamaput/menu/v1/menu.proto`:

```proto
syntax = "proto3";

package mamaput.menu.v1;

// Read-only menu access for Mama Put's own services.
service MenuService {
  // One dish by id. NOT_FOUND if there's no such dish.
  rpc GetDish(GetDishRequest) returns (Dish);

  // Many dishes at once. Unknown ids are left out of the response.
  rpc BatchGetDishes(BatchGetDishesRequest) returns (BatchGetDishesResponse);

  // Streams a message each time a dish's portions change, until the caller hangs up.
  rpc WatchPortions(WatchPortionsRequest) returns (stream PortionsChanged);
}

message GetDishRequest {
  string id = 1;
}

message BatchGetDishesRequest {
  repeated string ids = 1;
}

message BatchGetDishesResponse {
  repeated Dish dishes = 1;
}

message Dish {
  string id = 1;
  string name = 2;
  int64 price_kobo = 3;
  bool available = 4;
  int32 portions_left = 5;
  optional string photo_url = 6;
}

message WatchPortionsRequest {
  repeated string dish_ids = 1;    // empty means every dish
}

message PortionsChanged {
  string dish_id = 1;
  int32 portions_left = 2;
}
```

Reading it:

1. **`package mamaput.menu.v1`**: the full name of everything in the file. The `v1` is the version, in the name itself. A breaking change means a new package, `v2`, served side by side, like Versioning 2's `/v1` and `/v2`.
2. **Every RPC has its own request and response message**, even when the request is just an id. `GetDishRequest` can gain fields later; a bare `string` can't.
3. **`repeated`** means a list.
4. **`int64` for money.** Kobo can grow past what `int32` holds (about ₦21 million), and money must never overflow.
5. **`optional`** means "may be absent, and you can tell". Without it, a missing `string` reads as `""`, and you can't tell "no photo" from "photo with an empty name".
6. **Field names are `snake_case`** in protobuf, by convention. The loader turns them into `camelCase` for JavaScript.
7. **Comments are documentation.** The `.proto` file is the contract other teams read, so it says what each call does and what errors it gives.

Where does the file live? In this repository for now, in its own `proto/` folder. When there are several services, teams often move `.proto` files to a shared repository, so every service builds from the same copy.

## Seeing one gRPC call
<!-- bite: c3b60a6c-3bfb-4f27-967a-01c64d05617b -->

The whole path of one call between our services, from the shared `.proto` to the same menu service REST uses.

![One gRPC call: both sides load menu.proto at start; the notifications service calls GetDish with id 1 and a 500 ms deadline over 127.0.0.1:50051, the message travels as small binary with field numbers, and the main API's thin handler calls the same menuService as REST](../../images/ex-grpc-call.svg)

## Step 3: the server
<!-- bite: 46cec7cd-056d-4e76-aa30-92c2bb6aca77 -->

You installed `@grpc/grpc-js` and `@grpc/proto-loader` in "What to install". First, a file that loads the `.proto`.

`src/grpc/load.ts`:

```ts
import * as protoLoader from "@grpc/proto-loader";
import * as grpc from "@grpc/grpc-js";

const PROTO_ROOT = new URL("../../proto/", import.meta.url).pathname;

export const menuDefinition = protoLoader.loadSync("mamaput/menu/v1/menu.proto", {
  includeDirs: [PROTO_ROOT],
  keepCase: false,   // price_kobo → priceKobo
  longs: String,     // int64 → string in JavaScript (see "The TypeScript in this lesson")
  enums: String,
  defaults: true,    // missing fields get their default values
  oneofs: true,
});

export const menuPackage = grpc.loadPackageDefinition(menuDefinition) as unknown as {
  mamaput: { menu: { v1: { MenuService: grpc.ServiceClientConstructor } } };
};
```

The message types, written once by hand to match the `.proto` (step 7 talks about generating them instead), `src/grpc/menu.types.ts`:

```ts
export type GetDishRequest = { id: string };
export type BatchGetDishesRequest = { ids: string[] };
export type DishMessage = {
  id: string;
  name: string;
  priceKobo: string;          // int64 arrives and leaves as text
  available: boolean;
  portionsLeft: number;
  photoUrl?: string;
};
export type WatchPortionsRequest = { dishIds: string[] };
export type PortionsChanged = { dishId: string; portionsLeft: number };
```

Now the handlers, `src/grpc/menu.server.ts`:

```ts
import * as grpc from "@grpc/grpc-js";
import { menuPackage } from "./load.ts";
import { toGrpcError } from "./errors.ts";
import type { MenuService } from "../menu/menu.service.ts";
import type { Dish } from "../menu/menu.types.ts";
import type { GetDishRequest, BatchGetDishesRequest, DishMessage } from "./menu.types.ts";

const toMessage = (dish: Dish): DishMessage => ({
  id: dish.id,
  name: dish.name,
  priceKobo: String(dish.priceKobo),
  available: dish.available,
  portionsLeft: dish.portionsLeft,
  ...(dish.photo ? { photoUrl: `/photos/${dish.photo}` } : {}),
});

export function createMenuGrpcHandlers(menu: MenuService) {
  return {
    async GetDish(
      call: grpc.ServerUnaryCall<GetDishRequest, DishMessage>,
      callback: grpc.sendUnaryData<DishMessage>,
    ) {
      try {
        if (!/^\d{1,18}$/.test(call.request.id)) {
          return callback({ code: grpc.status.INVALID_ARGUMENT, details: "id must be a number" });
        }
        callback(null, toMessage(await menu.get(call.request.id)));
      } catch (err) {
        callback(toGrpcError(err));
      }
    },

    async BatchGetDishes(
      call: grpc.ServerUnaryCall<BatchGetDishesRequest, { dishes: DishMessage[] }>,
      callback: grpc.sendUnaryData<{ dishes: DishMessage[] }>,
    ) {
      try {
        const ids = call.request.ids;
        if (ids.length > 100) {
          return callback({ code: grpc.status.INVALID_ARGUMENT, details: "at most 100 ids per call" });
        }
        const dishes = await menu.getMany(ids);
        callback(null, { dishes: dishes.map(toMessage) });
      } catch (err) {
        callback(toGrpcError(err));
      }
    },
  };
}

export function startGrpcServer(handlers: grpc.UntypedServiceImplementation, address: string) {
  const server = new grpc.Server();
  server.addService(menuPackage.mamaput.menu.v1.MenuService.service, handlers);
  return new Promise<grpc.Server>((resolve, reject) => {
    server.bindAsync(address, grpc.ServerCredentials.createInsecure(), (err) =>
      err ? reject(err) : resolve(server),
    );
  });
}
```

The same lesson again: the handlers are **thin**. `menu.get(id)` is the menu service from Structuring an Express App, with Caching with Redis 1's cache in front of it. REST, GraphQL and gRPC are three doors into one kitchen.

Input still gets validated at the door (Input Validation 2). The `.proto` guarantees `id` is a string; it doesn't guarantee it's a sensible one. And lists get limits, like every list in every API.

Each handler sends exactly one answer through `callback`: `callback(null, response)` for success, `callback(error)` for failure. A handler that forgets to call it leaves the caller waiting until its deadline.

In `server.ts`, start it next to Express:

```ts
const grpcServer = await startGrpcServer(createMenuGrpcHandlers(menuService), "127.0.0.1:50051");
console.log("gRPC listening on 50051");
```

Two ports now: 3000 for the outside world (REST, GraphQL, webhooks), 50051 for our own services. **50051 is never exposed to the internet.** In Production Config and Docker 3, Docker only lets other containers reach it. `createInsecure()` means no encryption; that's acceptable for this lesson on one laptop, and Calling Other Services Safely 3 adds authentication between services.

## The TypeScript in this lesson
<!-- bite: 527d834a-e63d-4807-a016-6eeeb40dfdd0 -->

1. **`import * as grpc from "@grpc/grpc-js"`**: Imports everything the package exports as one object, `grpc`, so you write `grpc.Server`, `grpc.status.NOT_FOUND`.
2. **`as unknown as { mamaput: ... }`**: `loadPackageDefinition` returns a very general type, because it can't know what's in your `.proto` until it runs. Casting to `unknown` first, then to the shape we know is there, is how you tell TypeScript "trust me" for something only known at runtime. Keep such casts in one place, like here.
3. **`priceKobo: string`**: JavaScript numbers are exact only up to about 9 quadrillion ($2^{53}$). An `int64` can be bigger. `longs: String` makes the loader give int64 values as text so nothing is ever silently rounded. We turn it back into a number where we know it's small enough.
4. **`grpc.ServerUnaryCall<GetDishRequest, DishMessage>`**: A generic type for "a unary call whose request is this and response is that". `call.request` is then typed.

## The TypeScript in this lesson, continued
<!-- bite: 2884826d-1b94-4b7e-ae47-90ee623a769d -->

The rest of the TypeScript this lesson used.

5. **`grpc.sendUnaryData<DishMessage>`**: The type of the callback: it takes an error or `null`, and a response.
6. **`return callback(...)`**: Calling the callback and returning in one line, so nothing after it runs. The function's return value is ignored by gRPC.
7. **`...(dish.photo ? { photoUrl: ... } : {})`**: Adds `photoUrl` only when there is a photo. Spreading an empty object adds nothing. That's how you leave an `optional` field truly absent rather than `undefined`.

## Your project so far
<!-- bite: a85b4e66-1651-4497-ac75-89b818be3e2a -->

```text
mama-put-api/
├── package.json                  ← NEW: @grpc/grpc-js, @grpc/proto-loader
├── proto/mamaput/menu/v1/
│   └── menu.proto                ← NEW: MenuService: GetDish, BatchGetDishes, WatchPortions
└── src/
    ├── server.ts                 ← starts Express on 3000 AND gRPC on 127.0.0.1:50051
    ├── grpc/
    │   ├── load.ts               ← NEW: loads the .proto (camelCase, int64 as text, defaults)
    │   ├── menu.types.ts         ← NEW: the message types, by hand
    │   └── menu.server.ts        ← NEW: thin handlers over the menu service; startGrpcServer
    └── menu/
        └── menu.service.ts       ← NEW: getMany(ids), through the cache
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ae44c3e2-5943-40c2-9260-978fa20764c6 -->

1. **Exposing the gRPC port to the internet.** It's for our services. Keep it on an internal network, and add authentication (Calling Other Services Safely 3).
2. **int64 as JavaScript numbers.** Big values get rounded without any error. Use `longs: String`.
3. **Fat handlers.** Rules inside gRPC handlers drift from REST and GraphQL. Call the service.
4. **Using gRPC for browsers.** They can't speak it without a proxy. REST or GraphQL for the outside world.

## Check your understanding
<!-- bite: 4ecbe72b-33c6-4d07-ac97-02bbb5557f3c -->

Try each one before you open the answer.

1. <!-- q: open id="f2add7dd" -->
   Why is gRPC a good fit between our services but not for the phone app?

   <details><summary>Answer</summary>

   Between services we control both sides, so a strict shared contract, small binary messages, deadlines and generated clients are all wins. Phones and browsers can't speak plain gRPC without a proxy, and for the outside world REST and GraphQL are easier to use, cache and debug.

   </details>

2. <!-- q: mcq id="6b59e567" -->
   Why is `priceKobo` loaded as a string in JavaScript?

   - [x] int64 can be bigger than JavaScript numbers hold exactly, so text avoids silent rounding
   - [ ] Protobuf has no numbers
   - [ ] Strings are smaller on the wire
   - [ ] Kobo amounts have decimals

   <details><summary>Answer</summary>

   `int64` can hold numbers bigger than JavaScript numbers can represent exactly (about 9 quadrillion). Loading it as text means nothing is rounded silently.

   </details>

3. <!-- q: gap id="4eb191c8" answers="numbers" -->
   In a `.proto` message like `Dish { string id = 1; string name = 2; }`, the `1` and `2` are field ___, and they, not the names, identify each field on the wire.

   <details><summary>Answer</summary>

   Field numbers.

   </details>

4. <!-- q: mcq id="33334dd2" -->
   `GetDish` is one request and one response. What kind of RPC is it?

   - [x] Unary
   - [ ] Server streaming
   - [ ] Client streaming
   - [ ] Bidirectional

   <details><summary>Answer</summary>

   One request, one response is unary; streaming RPCs send many messages in one or both directions.

   </details>

5. <!-- q: open id="8c3cdb02" -->
   Why do the gRPC handlers call `menuService` instead of the repository?

   <details><summary>Answer</summary>

   So the same rules apply as in REST and GraphQL: cache, validation, permissions. Fat handlers with their own rules drift from the other doors.

   </details>

## Practice
<!-- bite: 2546ac70-76e9-4ec1-b672-18c6599aae12 -->

1. Install `grpcurl` and call `GetDish` for dish 1 with `-proto` and `-plaintext`.
2. Call `BatchGetDishes` with three ids, one of them unknown.

**Done when** `grpcurl` prints dish 1 with `priceKobo` as text, and the batch call returns the two dishes that exist.

## Before moving on
<!-- bite: 72c2cd94-31a2-4bc4-80ba-3e894ee09152 -->

The main API now has a third door: a gRPC server on an internal port, built from a `.proto` contract, calling the same services.

But our errors don't mean anything to a gRPC caller yet, nobody calls it with a deadline, and changing the `.proto` could quietly break every service built from it.

**Next:** [[backend/frameworks/express/54-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]]. Status codes, a reusable client with deadlines, a stream of portion changes, and the rules for changing a `.proto`.

## Related
<!-- bite: c2dc450b-5e6a-46ab-854f-71e7437b86e1 -->

- [[backend/03-api-engineering/index|API Design]]: REST, GraphQL and gRPC side by side
- [[backend/frameworks/express/52-graphql-2|Previous: GraphQL 2]]

## About this lesson
<!-- bite: d2f8fd65-6d6a-4ce8-8ae3-9f042b85f7bd -->

**Level:** Advanced. Lesson 53, part 1 of 2 on gRPC, in [[backend/frameworks/express/index|Express]]. Covers what gRPC gives services, Protocol Buffers, packages, services, messages and field numbers, loading a `.proto` at runtime with proto-loader (int64 as text), and a gRPC server next to Express over the same services. Split from the single "gRPC" lesson on 2026-12-09.

