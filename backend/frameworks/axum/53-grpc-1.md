---
id: 10976c3b-d5bd-4470-b090-1eba2153e598
---

# gRPC 1: A .proto and a Server

**gRPC is a way for one program to call a function in another program over the network, as if it were a function in its own code.** Both sides agree on a contract first, written in a `.proto` file: which calls exist, and exactly what goes in and comes out of each. From that file, code is generated for both sides, and messages travel in a small binary format, over HTTP/2. It's made for services talking to services: strict, fast, and with timeouts and streaming built in. In Rust, the library is **tonic**.

## Before you start
<!-- bite: a19e27dc-db1f-4203-8939-f8434ee72ea1 -->

You should have:

1. Finished [[backend/frameworks/axum/51-graphql-1|lesson 21]], so `cargo test` runs 75 tests.

After this lesson you will be able to:

1. Say what gRPC gives services that REST and JSON don't, and where it doesn't fit.
2. Write a `.proto` contract that can change safely later.
3. Generate Rust from it in `build.rs`, with nothing extra installed.
4. Serve a gRPC service beside the HTTP server, with health, reflection and logging.
5. Turn our errors into gRPC status codes that any language can read.
6. Stream changes to a caller, and know what does and doesn't end a stream.
7. Call it, and test it with a real client on a real port.

## What to install
<!-- bite: ffae0dbe-aee0-474a-a302-db998f2addc7 -->

```bash
cargo add tonic tonic-prost prost tonic-health tonic-reflection tonic-types
cargo add --build tonic-prost-build protox prost
cargo add tokio-stream --features sync,net
```

1. **`tonic`** is the gRPC library for Rust: servers, clients, and the HTTP/2 underneath. It's built on hyper and Tower, like Axum, so the same layers work on it.
2. **`prost`** turns protobuf messages into Rust structs and back; **`tonic-prost`** connects the two.
3. **`tonic-health`** and **`tonic-reflection`** are two standard services every gRPC server should have (step 4). **`tonic-types`** has gRPC's standard error details (step 5).
4. **`--build`** adds a crate to `[build-dependencies]`: crates used only by `build.rs`, the program Cargo runs before compiling ours (step 3). **`tonic-prost-build`** writes the Rust code. **`protox`** is a protobuf compiler written in Rust. The usual compiler, `protoc`, is a separate program you'd have to install on every computer and in CI; protox is just a crate.
5. **`net`** on tokio-stream gives `TcpListenerStream`, for serving on a listener we've already opened.

## Where we stopped
<!-- bite: b41bbf3b-93d1-4cef-9eb5-aba8b0073d3b -->

Mama Put API has REST for everyone and GraphQL for the phone app. Part 6 is coming: a separate **notifications service** that texts Ada "your jollof is ready". To write that message, it needs the dish's name, many times a day. And a stock screen in the kitchen wants to know the moment any dish is running low.

They could call `GET /v2/menu/1` like any client. But:

1. JSON is text: field names repeated in every message, numbers written out as digits, parsed on both sides.
2. Nothing makes the two services agree on the shape. Rename a field in the API and the notifications service breaks at runtime, in production, at 12:40.
3. Lesson 17's Paystack client needed a timeout we had to remember to add. Every service call needs one.

Services talking to services want a strict contract, small messages and built-in deadlines. That's gRPC.

## Think of it like this
<!-- bite: fd3f9c50-62d3-4187-9c46-98c2c037fc20 -->

Two kitchens share one building. The cook in kitchen A sometimes needs a dish's price from kitchen B.

The REST way: write a note in full sentences, "Dear kitchen B, kindly tell me the name and price of dish number one", walk it over, and wait for a note back in full sentences.

The gRPC way: both kitchens agreed on a printed form long ago. Box 1 is the dish number, box 3 is the price. You tick boxes and slide the form through a hatch in the wall. Kitchen B fills in boxes and slides it back. Fast, small, and nobody can misread it, because the boxes are numbered.

**Where the picture stops working.** In a real kitchen, if you add a box to the form, the old forms are thrown away. With services, old and new forms are in use at the same time for a while, because you can't update every service at the same instant. So the rules for changing the form (step 8) matter a lot.

## Terms used in this lesson
<!-- bite: 8cc7b0ee-945a-40d9-bdca-2184a0408681 -->

1. **RPC**: This means remote procedure call. It's calling a function that runs in another program, usually on another machine.
2. **Protocol Buffers**: This is also called **protobuf**. It's Google's format for messages: a typed schema, and a small binary encoding.
3. **`.proto` file**: This is the file where the services and messages are described. It's the contract.
4. **Message**: This is a typed record, like `Dish`, with numbered fields.
5. **Field number**: This is the number each field has in the `.proto` (`name = 2`). On the wire only the numbers are sent, never the names.
6. **Stub** (or **client**): This is the generated code a caller uses: a Rust type whose methods make the remote calls.
7. **Deadline**: This is how long the caller will wait, sent with the call, so the server knows it too.
8. **Status code**: This is gRPC's version of an HTTP status: `OK`, `NOT_FOUND`, `INVALID_ARGUMENT`, `UNAVAILABLE` and so on.
9. **Streaming**: This is one call carrying many messages instead of one: from the server, from the client, or both.
10. **Build script**: This is `build.rs`, a small Rust program Cargo compiles and runs before compiling your crate. It can generate code for the crate to include.

## Step 1: what gRPC gives you
<!-- bite: 8eeabc16-e463-4bb8-8bcf-8970f1de8b48 -->

| | REST and JSON | gRPC |
|---|---|---|
| Contract | Optional (OpenAPI, which we wrote in lesson 11) | Required: the `.proto` file is the API |
| Message size | Text, field names repeated | Binary, field numbers, much smaller |
| Speed | Parse JSON on each side | Fast binary encoding, one HTTP/2 connection carrying many calls at once |
| Timeouts | You remember to add them | A deadline goes with every call |
| Streaming | SSE (one way), WebSockets | Built in, both directions |
| Generated clients | Optional | In almost every language, from the same `.proto` |
| Browsers | Natively | Not directly; needs a proxy or gRPC-Web |
| Reading it by hand | `curl` and your eyes | Needs tools; the bytes aren't readable |

Those last two rows are why gRPC is mostly *between services*: browsers can't speak plain gRPC, and you can't debug it by looking at it. For internal calls, nobody needs to read it by hand, and every other row is a win.

And in Rust, the contract row is even stronger than it sounds. The generated code is Rust types and a Rust trait, so a server that forgets a call, or returns the wrong message, doesn't **compile**.

## Step 2: the `.proto` file
<!-- bite: a25fd832-4fd7-4fee-9e04-1b11df799e8d -->

`proto/mamaput/menu/v1/menu.proto`:

```proto
syntax = "proto3";

package mamaput.menu.v1;

// Read-only menu access for Mama Put's own services.
service MenuService {
  // One dish by id. NOT_FOUND if there's no such dish.
  rpc GetDish(GetDishRequest) returns (GetDishResponse);
  // Many dishes at once, at most 100 ids. Unknown ids are left out of the response.
  rpc BatchGetDishes(BatchGetDishesRequest) returns (BatchGetDishesResponse);
  // A message each time a dish's portions change, until the caller hangs up.
  rpc WatchPortions(WatchPortionsRequest) returns (stream WatchPortionsResponse);
}

message GetDishRequest {
  int64 id = 1;
}

message GetDishResponse {
  Dish dish = 1;
}

message BatchGetDishesRequest {
  repeated int64 ids = 1;
}

message BatchGetDishesResponse {
  repeated Dish dishes = 1;
}

message Dish {
  int64 id = 1;
  string name = 2;
  int64 price_kobo = 3;
  bool available = 4;
  int32 portions_left = 5;
  optional string thumbnail_url = 6;
}

message WatchPortionsRequest {
  repeated int64 dish_ids = 1; // empty means every dish
}

message WatchPortionsResponse {
  int64 dish_id = 1;
  int32 portions_left = 2;
}
```

Reading it:

1. **`package mamaput.menu.v1`**: the full name of everything in the file. The `v1` is the version, in the name itself. A breaking change means a new package, `v2`, served side by side, like lesson 10's `/v1` and `/v2`.
2. **Every RPC has its own request and its own response message**, even when the request is one id and the response is one dish. `GetDishRequest` can gain fields later, and so can `GetDishResponse`. A bare `Dish` as the response would make that impossible without breaking callers.
3. **`repeated`** means a list.
4. **`int64` for money and ids.** Kobo can grow past what `int32` holds (about ₦21 million), and money must never overflow. In Rust it's just `i64`.
5. **`optional`** means "may be absent, and you can tell". Without it, a missing `string` reads as `""`, and you can't tell "no thumbnail" from "a thumbnail with an empty name". In Rust, an `optional string` becomes an `Option<String>`.
6. **`stream`** on the response of `WatchPortions` makes it a server stream: one request, then a message each time something changes.
7. **Field names are `snake_case`** by protobuf convention, which suits Rust exactly: `price_kobo` stays `price_kobo`.
8. **Comments are documentation.** The `.proto` file is the contract other teams read, so it says what each call does and what errors it gives.

The file lives in its own `proto/` folder, beside `src/`. It isn't Rust; it's the contract. When there are several services in several repositories, teams often move `.proto` files to a shared one, so every service builds from the same copy.

## Step 3: generating Rust, in `build.rs`
<!-- bite: 4080c9a9-bc11-4e62-a578-5dd4878694ad -->

`build.rs`, at the root of the project, beside `Cargo.toml`:

```rust
//! Runs before the crate compiles: turns the `.proto` contract into Rust.
//! protox is a protobuf compiler written in Rust, so nothing needs installing.

use std::{env, path::PathBuf};

use prost::Message;

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let proto = "proto/mamaput/menu/v1/menu.proto";
    println!("cargo:rerun-if-changed={proto}");

    // Read and check the .proto (and anything it imports), as protoc would.
    let descriptors = protox::compile([proto], ["proto"])?;
    // Keep the compiled description too: gRPC reflection serves it to tools like grpcurl.
    let out = PathBuf::from(env::var("OUT_DIR")?);
    std::fs::write(out.join("menu_descriptor.bin"), descriptors.encode_to_vec())?;
    // Messages as Rust structs, the service as a trait to implement, and a client.
    tonic_prost_build::configure().compile_fds(descriptors)?;
    Ok(())
}
```

Cargo finds `build.rs` by itself, compiles it, and runs it before compiling the crate, every time `menu.proto` changes (that's what the `rerun-if-changed` line asks for).

1. **`protox::compile`** reads the `.proto`, checks it (a typo in a type name is an error here, with a line number), and returns a `FileDescriptorSet`: the whole contract, as data.
2. **We save that set** as `menu_descriptor.bin`, for reflection (step 4).
3. **`tonic_prost_build`** writes Rust from it into `OUT_DIR`, a folder Cargo gives every build script for generated files. It's in `target/`, never in `src/`: generated code isn't something to edit or commit.

The crate includes the generated code, in `src/grpc/mod.rs`:

```rust
/// The messages, the service trait and a client, generated from `proto/` by `build.rs`.
pub mod pb {
    tonic::include_proto!("mamaput.menu.v1");

    /// The compiled `.proto`, for reflection: tools like grpcurl ask the server what it offers.
    pub const FILE_DESCRIPTOR_SET: &[u8] = tonic::include_file_descriptor_set!("menu_descriptor");
}
```

`include_proto!` pastes in the generated file. Inside `pb` there are now:

1. **A struct per message**: `pb::Dish { id, name, price_kobo, available, portions_left, thumbnail_url }`, with `#[derive(prost::Message)]` doing the binary encoding.
2. **A trait per service**, `pb::menu_service_server::MenuService`, with one async method per RPC. Our server implements it.
3. **A client per service**, `pb::menu_service_client::MenuServiceClient`, with the same methods, which make the calls.

## Step 4: the server
<!-- bite: 2621460f-ca3c-4da6-b6fe-b653322a6ec5 -->

The trait's name, `MenuService`, is also the name of our own menu service, so the generated one is imported as `MenuGrpc`. `src/grpc/menu.rs`:

```rust
use std::{collections::HashSet, pin::Pin};

use axum::http::StatusCode;
use tokio_stream::{Stream, StreamExt, wrappers::BroadcastStream};
use tonic::{Request, Response, Status};

use super::{
    errors::status,
    pb::{
        BatchGetDishesRequest, BatchGetDishesResponse, GetDishRequest, GetDishResponse, WatchPortionsRequest, WatchPortionsResponse,
        menu_service_server::MenuService as MenuGrpc,
    },
};
use crate::{
    http::ApiError,
    kitchen::{Hub, KitchenEvent},
    menu::{Dish, MenuService},
};

/// The `MenuService` from `menu.proto`, answered by the same `MenuService` as REST and GraphQL.
#[derive(Clone)]
pub struct MenuApi {
    pub menu: MenuService,
    pub hub: Hub,
}

impl From<Dish> for super::pb::Dish {
    fn from(d: Dish) -> Self {
        super::pb::Dish {
            id: d.id,
            name: d.name,
            price_kobo: d.price.0,
            available: d.available,
            portions_left: d.portions_left,
            thumbnail_url: d.thumb.map(|name| format!("/uploads/{name}")),
        }
    }
}

type PortionsStream = Pin<Box<dyn Stream<Item = Result<WatchPortionsResponse, Status>> + Send>>;

#[tonic::async_trait]
impl MenuGrpc for MenuApi {
    async fn get_dish(&self, request: Request<GetDishRequest>) -> Result<Response<GetDishResponse>, Status> {
        let dish = self.menu.get(request.into_inner().id).await.map_err(status)?;
        Ok(Response::new(GetDishResponse { dish: Some(dish.into()) }))
    }

    async fn batch_get_dishes(&self, request: Request<BatchGetDishesRequest>) -> Result<Response<BatchGetDishesResponse>, Status> {
        let ids = request.into_inner().ids;
        if ids.len() > 100 {
            return Err(status(ApiError::new(StatusCode::BAD_REQUEST, "too-many-ids", "Too many ids", "Ask for at most 100 dishes at once.")));
        }
        let dishes = self.menu.many(&ids).await.map_err(status)?;
        Ok(Response::new(BatchGetDishesResponse { dishes: dishes.into_iter().map(Into::into).collect() }))
    }

    type WatchPortionsStream = PortionsStream;

    /// Every change to the dishes asked about, from this moment, until the caller hangs up.
    /// Subscribe first, then call `BatchGetDishes` for the starting numbers: nothing falls between.
    async fn watch_portions(&self, request: Request<WatchPortionsRequest>) -> Result<Response<PortionsStream>, Status> {
        let wanted: HashSet<i64> = request.into_inner().dish_ids.into_iter().collect();
        let changes = BroadcastStream::new(self.hub.subscribe())
            .map_while(move |got| match got {
                Ok(KitchenEvent::Portions { dish_id, portions_left }) if wanted.is_empty() || wanted.contains(&dish_id) => {
                    Some(Some(Ok(WatchPortionsResponse { dish_id, portions_left })))
                }
                // Missed changes: end with UNAVAILABLE, "call again", and the caller starts afresh.
                Ok(KitchenEvent::Resync) | Err(_) => Some(Some(Err(status(ApiError::new(
                    StatusCode::SERVICE_UNAVAILABLE,
                    "missed-updates",
                    "Missed updates",
                    "Some changes were missed. Call again, and read the dishes afresh.",
                ))))),
                Ok(_) => Some(None), // another dish, or not about stock
            })
            .filter_map(|change| change);
        Ok(Response::new(Box::pin(changes)))
    }
}
```

1. **`MenuApi` holds our `MenuService`**, the same one REST and GraphQL use, and lesson 20's hub. gRPC is a third door into the same house: `get_dish` is cached by lesson 19, and its "not found" is the same error.
2. **`#[tonic::async_trait]`**: the generated trait uses async-trait, so our `impl` must too.
3. **`Request<T>` and `Response<T>`** wrap the messages with their metadata (gRPC's headers). `into_inner()` takes the message out.
4. **`Option<Dish>` in the response.** In proto3, a message field is always optional underneath, so prost makes `dish` an `Option`. We always send `Some`.
5. **`From<Dish> for pb::Dish`** turns our domain type into the contract's type, the way lesson 10's `DishV2::from` did for JSON. The domain type knows nothing of protobuf.
6. **`BatchGetDishes` refuses more than 100 ids.** The contract says so, and it stops one call from asking for the whole table.

### Serving it

The rest of `src/grpc/mod.rs`:

```rust
/// Serves gRPC on `listener` until `shutdown` finishes, then lets running calls end.
/// `reflection`: whether tools may ask what the server offers (yes while developing).
pub async fn serve(
    listener: TcpListener,
    menu: MenuApi,
    reflection: bool,
    shutdown: impl Future<Output = ()>,
) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
    // The standard health service: load balancers and Docker ask it "are you serving?" (lesson 38).
    let (health, health_service) = tonic_health::server::health_reporter();
    health.set_serving::<MenuServiceServer<MenuApi>>().await;

    let reflection = match reflection {
        true => Some(
            tonic_reflection::server::Builder::configure()
                .register_encoded_file_descriptor_set(pb::FILE_DESCRIPTOR_SET)
                .register_encoded_file_descriptor_set(tonic_health::pb::FILE_DESCRIPTOR_SET)
                .build_v1()?,
        ),
        false => None,
    };

    Server::builder()
        // No call runs longer than 10 seconds, whatever deadline the caller sent; a shorter one wins.
        .timeout(Duration::from_secs(10))
        // The same Tower layers as the HTTP side: one log line per call.
        .layer(TraceLayer::new_for_grpc().on_response(DefaultOnResponse::new().level(Level::INFO)))
        .add_service(health_service)
        .add_service(MenuServiceServer::new(menu))
        .add_optional_service(reflection)
        .serve_with_incoming_shutdown(TcpListenerStream::new(listener), shutdown)
        .await?;
    Ok(())
}
```

1. **Health.** `grpc.health.v1.Health` is a standard service every gRPC server should offer: "is `mamaput.menu.v1.MenuService` serving?". Load balancers, Kubernetes and lesson 38's Docker health checks ask it.
2. **Reflection**, while developing: tools like `grpcurl` can ask the server what services and messages it offers, using the descriptor set `build.rs` saved. Off in production, like GraphQL's introspection.
3. **`.timeout(10s)`** and **`TraceLayer::new_for_grpc()`** are Tower layers, as on the HTTP side: the same 10 seconds, and one log line per call. tonic is built on Tower, so the layers you know work here too.
4. **`serve_with_incoming_shutdown`** serves on a listener we opened ourselves, until `shutdown` finishes, then lets calls in progress end. Opening the listener ourselves is what lets tests use port 0 (step 9).

And in `main`, beside the HTTP server:

```rust
    // gRPC, for our own services, on a port of its own. 127.0.0.1: only programs on this machine.
    let grpc_addr = std::env::var("GRPC_ADDR").unwrap_or_else(|_| "127.0.0.1:50051".into());
    let grpc_listener = TcpListener::bind(&grpc_addr).await?;
    info!(addr = %grpc_listener.local_addr()?, "gRPC listening");
    let menu_api = grpc::MenuApi { menu: state.menu.clone(), hub: state.kitchen.hub.clone() };
    tokio::spawn(async move {
        if let Err(e) = grpc::serve(grpc_listener, menu_api, introspection, shutdown_signal()).await {
            tracing::error!(cause = %e, "gRPC server stopped");
        }
    });
```

Two ports now: 8080 for the outside world (REST, GraphQL, webhooks), 50051 for our own services. **50051 is never exposed to the internet**: `127.0.0.1` means only programs on this machine can connect, and in lesson 38, Docker only lets other containers reach it. There's no login on it yet, because only our own services can reach it; lesson 33 adds service-to-service authentication, so that "on our network" isn't the only protection.

**Next:** [[backend/frameworks/axum/54-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]].

## About this lesson
<!-- bite: 2f4bb127-1f2f-4fc3-9bb1-ef0e53d03cd5 -->

Part 1 of 2 of the old lesson *gRPC*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/54-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]] until it is brought to the standard.
