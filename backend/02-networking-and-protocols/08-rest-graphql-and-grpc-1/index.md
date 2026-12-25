---
id: 57929868-02d9-4b96-b533-1a439419aa8e
---

# REST, GraphQL and gRPC 1: One Menu, Three Shapes

**REST gives each thing a URL, GraphQL lets the client ask for exactly the fields it wants, and gRPC calls server functions with compact binary messages.**

## Before you start
<!-- bite: 85ff4c48-d785-4ec0-ab86-1030ff61285e -->

You should have finished [[backend/02-networking-and-protocols/04-http-internals-2/index|HTTP Internals 2]] (for HTTP/2) and know what JSON is. You need Node.js 23.6 or later.

After this lesson you will be able to:

1. Write the same "menu for one branch" request in REST, GraphQL and gRPC.
2. Say what travels on the wire for each.
3. Encode a small protobuf message by hand, and say why it's smaller than JSON.

## What these three styles are
<!-- bite: 3622742c-aeba-4995-b771-cc8a7151a591 -->

Everything so far has been about *carrying* bytes. Now: what should a request *look like*? Your API's shape decides how many requests a phone needs, how big they are, how easily they're cached, and how painful it is to change later.

Mama Put's phone app needs, for the Yaba branch, each dish's name and price. We'll ask for that three ways. This part shows each shape; [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|part 2]] weighs what each costs, so you can choose.

## Where we stopped
<!-- bite: 39346bcc-3898-41c2-8875-61d04028268b -->

`wire/tiny-http.ts` answers `GET /menu` with JSON. That's REST already, in its simplest form.

## Think of it like this
<!-- bite: 4ac1c582-b12e-4bd4-9478-87874996c62b -->

You want lunch. In a **REST** restaurant there are separate counters: one for the menu, one for prices, one for photos. You walk to each one. In a **GraphQL** restaurant there's one counter and you hand over a written list: "jollof's name and price, and suya's name only". You get exactly that on one tray. In a **gRPC** restaurant, you and the cook agreed a numbered code sheet in advance, so you just say "3, 7" and he knows it means "Yaba menu, with prices".

**Where the picture stops working.** In real life the code sheet (the `.proto` file) has to be shared with every client before they can order at all, and changing it carelessly breaks old clients. That's the price of the short orders.

## Terms used in API styles
<!-- bite: ebf26772-f6fd-4001-a11d-822fc7d62285 -->

1. **REST (representational state transfer)**: This is a style where each thing (a resource) has its own URL, and HTTP methods say what to do with it: `GET /branches/yaba/menu`.
2. **Resource**: This is a thing your API exposes, such as a branch, a dish or an order.
3. **GraphQL**: This is a query language for APIs. The server publishes a **schema** of types and fields; the client sends one query to one URL (usually `POST /graphql`) asking for the exact fields it needs.
4. **gRPC (gRPC Remote Procedure Calls)**: This is a style where the client calls named functions on the server (`GetMenu`), with messages in protobuf, over HTTP/2.

## More terms used in API styles
<!-- bite: aef90f42-1625-4831-ae22-821cda7ab1ee -->

Four more, about gRPC and what goes wrong with REST:

5. **RPC (remote procedure call)**: This is calling a function that runs on another computer as if it were local.
6. **Protobuf (Protocol Buffers)**: This is Google's compact binary format. Messages are described in a `.proto` file, and both sides use code generated from it.
7. **Over-fetching**: This is getting more data than you need, such as a whole dish record when you only wanted the price.
8. **Under-fetching**: This is not getting enough in one request, so you have to make more.

## Style 1: REST
<!-- bite: 8b5663fb-d886-4bda-b5bd-bfa3eecde44a -->

```http
GET /branches/yaba/menu HTTP/1.1
Host: api.mamaput.example
Accept: application/json
```

```json
[
  { "id": 150, "name": "Suya", "price": 2000, "description": "Spicy beef skewers", "photo": "/img/150.jpg", "vendorId": 3 },
  { "id": 151, "name": "Jollof rice", "price": 1500, "description": "...", "photo": "/img/151.jpg", "vendorId": 1 }
]
```

The URL names the resource, `GET` says "read it", and the server decides which fields come back. Our phone only wanted names and prices, so `description`, `photo` and `vendorId` are over-fetched. If it also wanted each vendor's name, that's another request per vendor (under-fetching), unless you add a special endpoint or a `?include=vendor` option.

What REST is good at: it's plain HTTP, so every tool understands it (`curl`, browsers, caches, proxies). A `GET` can be cached by the browser and any CDN, by URL. Most public APIs are REST.

## Style 2: GraphQL
<!-- bite: 4b596f2f-279d-428f-8692-c99aa3507da8 -->

```http
POST /graphql HTTP/1.1
Host: api.mamaput.example
Content-Type: application/json

{"query":"{ branch(id: \"yaba\") { menu { name price vendor { name } } } }"}
```

```json
{ "data": { "branch": { "menu": [
  { "name": "Suya", "price": 2000, "vendor": { "name": "Mallam Musa" } },
  { "name": "Jollof rice", "price": 1500, "vendor": { "name": "Mama Titi" } }
] } } }
```

One URL, one request, and the answer has exactly the shape of the question. Vendors came along in the same trip. The server has a **schema** (`type Dish { name: String!, price: Int!, vendor: Vendor! }`) and a **resolver** function for each field that knows how to fetch it.

What GraphQL is good at: screens that need data from many places, apps whose screens change often (the client changes its query without a new endpoint), and many different clients (web, phone, partners) wanting different fields.

## Style 3: gRPC
<!-- bite: c04ceca3-428d-43a5-888e-4741400203f5 -->

First, both sides share a contract, `menu.proto`:

```proto
syntax = "proto3";

service Menu {
  rpc GetMenu (MenuRequest) returns (MenuReply);
}

message MenuRequest { string branch = 1; }
message Dish { int32 id = 1; string name = 2; int32 price = 3; }
message MenuReply { repeated Dish dishes = 1; }
```

From this file, a tool generates client and server code in each language. The client then just calls a function:

```ts
const reply = await menuClient.getMenu({ branch: "yaba" });
```

## What gRPC sends, and when to use it
<!-- bite: b887a672-3104-44ea-9585-a30103f5011c -->

On the wire it's an HTTP/2 `POST /Menu/GetMenu` whose body is protobuf bytes, not JSON. The numbers (`= 1`, `= 2`) are what travel instead of field names.

What gRPC is good at: calls between your own services, where you control both ends. It's fast and compact, has strict types on both sides, and supports streaming in both directions.

## Step 1: count the bytes yourself
<!-- bite: cbeaee53-d2dc-4c01-b486-386efa7ac870 -->

Why is protobuf smaller? Encode one dish, `{ id: 150, name: "Suya" }`, by hand. Each field is a **tag** byte, `(field number << 3) | wire type` (0 for a number, 2 for bytes with a length), then the value. Numbers are **varints**: 7 bits per byte, lowest first, with the top bit set when more bytes follow. 150 is `10010110` in binary, which becomes `96 01`.

![The same dish as JSON is 24 bytes; as protobuf it is 9 bytes: 08, 96 01, 12, 04, then 53 75 79 61 for Suya](../../images/bn-protobuf-bytes.svg)

## Step 1: check it in code
<!-- bite: 64dfb44c-1b12-4e49-bb3e-0550f49978ef -->

Check the bytes in code. In `wire/`, create `protobuf.ts`:

```ts
// Protobuf by hand for:  message Dish { int32 id = 1; string name = 2; }

// A varint stores 7 bits per byte, lowest bits first; a top bit of 1 means "more bytes follow".
export function varint(n: number): number[] {
  const out: number[] = [];
  while (n > 0x7f) {
    out.push((n & 0x7f) | 0x80);
    n >>>= 7;
  }
  out.push(n);
  return out;
}

// Each field starts with a tag: (field number << 3) | wire type. 0 = varint, 2 = length-delimited.
export function encodeDish(id: number, name: string): Uint8Array {
  const nameBytes = new TextEncoder().encode(name);
  return Uint8Array.from([
    (1 << 3) | 0, ...varint(id),
    (2 << 3) | 2, ...varint(nameBytes.length), ...nameBytes,
  ]);
}

export function hex(bytes: Uint8Array): string {
  return [...bytes].map((b) => b.toString(16).padStart(2, "0")).join(" ");
}
```

## Step 1: run it and predict
<!-- bite: 5921ed56-b101-43fe-a7f5-b66be9754d36 -->

Add `console.log(hex(encodeDish(150, "Suya")))` at the bottom, run it, and you should see `08 96 01 12 04 53 75 79 61`. Then change the name and id and predict the bytes before you run it again.

**Done when** you can predict the protobuf bytes for `{ id: 1, name: "Moi" }` before running the code, and the run agrees.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py rest-graphql-and-grpc-1/typescript` runs the tests and checks this page still shows the same code.

## Where the bytes went
<!-- bite: 76deab38-3a93-48c7-b908-30193e875924 -->

JSON repeats `"id":` and `"name":` in every single message, as text. Protobuf sends one byte, `08`, meaning "field 1, a number". The names live once, in the `.proto` file both sides already have. On a menu of 200 dishes that's thousands of bytes saved per request, and a binary parser is faster than a JSON parser too.

The cost: you can't read protobuf with your eyes, a browser can't call gRPC directly (it needs **gRPC-Web** and a proxy), and every client needs the generated code.

## Check your understanding
<!-- bite: bb9de5a2-4c03-4d05-ac09-ae433b9de1b0 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a85112ba" -->
   A phone screen needs each order's total and its rider's name. With plain REST it calls `GET /orders` and then `GET /riders/{id}` for each order. What is this problem called?

   - [ ] over-fetching
   - [x] under-fetching
   - [ ] head-of-line blocking
   - [ ] chunking

   <details><summary>Answer</summary>

   Under-fetching: one request didn't return enough, so the client makes many more.

   </details>

2. <!-- q: exact id="85b50c71" answer="ac 02" accept="ac02|AC 02|0xac 0x02" -->
   Encode the number 300 as a protobuf varint. Give the two bytes in hexadecimal. (300 is `1 0010 1100` in binary.)

   <details><summary>Answer</summary>

   `ac 02`. The low 7 bits are `0101100` (0x2c); there's more, so set the top bit: 0xac. The remaining bits are `10` = 0x02.

   </details>

3. <!-- q: exact id="06be1ed0" answer="21" -->
   How many bytes is the JSON `{"id":7,"name":"Moi"}` (no spaces, all plain ASCII)?

   <details><summary>Answer</summary>

   21. Its protobuf version, `08 07 12 03 4d 6f 69`, is 7 bytes.

   </details>

4. <!-- q: mcq id="2ea424e8" -->
   Which style sends every query to one URL, usually `POST /graphql`?

   - [ ] REST
   - [x] GraphQL
   - [ ] gRPC
   - [ ] all three

   <details><summary>Answer</summary>

   GraphQL. REST uses a URL per resource; gRPC uses a path per method (`/Menu/GetMenu`).

   </details>

5. <!-- q: open id="ad8db57a" -->
   Why is a protobuf message smaller than the same data in JSON?

   <details><summary>Answer</summary>

   JSON writes every field name as text in every message, and numbers as decimal text. Protobuf sends a one-byte tag (field number and type) instead of the name, because both sides share the `.proto` file, and stores numbers as compact varints.

   </details>

## Before moving on
<!-- bite: 219fb26a-4499-46b5-aff8-f6c8d755326b -->

You've seen the three shapes. But "smaller" and "one request" aren't free. In [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|REST, GraphQL and gRPC 2]], a GraphQL menu sends 21 database queries where 2 would do, and we compare caching, browser support and changing the API over time, so you can pick the right one for each job.

## Related
<!-- bite: 79f4805a-cbc4-4df5-b7f0-9826848ce45c -->

- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]]: designing REST resources and status codes well.
- [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|Express: GraphQL]] and [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-1|Express: gRPC]]: building both for the Mama Put API.

## About this lesson
<!-- bite: 6d11179a-dfbf-443a-9679-1edd11466820 -->

- **Level:** intermediate. Part 1 of 2 on API styles, in backend section 02.
- **Checked:** `08 96 01 12 04 53 75 79 61` (9 bytes) against 24 bytes of JSON is asserted both by the lab's tests and by `scripts/diagrams/backend_networking.py`, which encodes it independently. The protobuf rules are from the official encoding guide (protobuf.dev).
