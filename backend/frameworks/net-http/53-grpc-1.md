---
id: f077ea1c-2879-4ae2-b27f-9ee6077e701c
---

# gRPC 1: A .proto and a Server

**gRPC is a way for one program to call a function in another program over the network, as if it were a normal function call. You describe the functions and their messages in a `.proto` file; tools generate typed code for both sides; and the messages travel as small binary Protocol Buffers over HTTP/2.** REST is built around resources and URLs, for anyone. gRPC is built around functions and contracts, mostly for your own services talking to each other.

## Before you start
<!-- bite: 761918b7-6489-4ba4-b836-a323a0e5f8fd -->

You should have finished [[backend/frameworks/net-http/51-graphql-1|lesson 21]]. You've seen code generation twice already, oapi-codegen in lesson 11 and gqlgen in lesson 21, and gRPC is the third: a contract file in, typed Go out.

After this lesson you will be able to:

1. Write a `.proto` file: a service, its RPCs, messages, field numbers, `repeated` and `optional`.
2. Generate Go with `buf`, `protoc-gen-go` and `protoc-gen-go-grpc`, all run as Go tools.
3. Serve the menu over gRPC with grpc-go, beside the HTTP server, on the same services.
4. Turn `apperr` errors into gRPC status codes with an interceptor, with our stable code in the details.
5. Call it from Go with a deadline, stream changes to a caller, and test the whole thing in memory with `bufconn`.
6. Change a `.proto` without breaking callers, and let `buf breaking` check it for you.

## What to install
<!-- bite: ccd661a2-7f8b-4c6a-85c3-f4d129f79555 -->

No compiler to install by hand. The usual Protocol Buffers compiler, `protoc`, is a C++ program you'd download separately; **buf** is a modern replacement written in Go, so it can be a Go tool like oapi-codegen and gqlgen. In the `mama-put` folder:

```bash
go get -tool github.com/bufbuild/buf/cmd/buf@latest
go get -tool google.golang.org/protobuf/cmd/protoc-gen-go@latest
go get -tool google.golang.org/grpc/cmd/protoc-gen-go-grpc@latest
go get google.golang.org/grpc@latest
```

1. **buf** reads `.proto` files, checks their style (`buf lint`), checks a change won't break callers (`buf breaking`), and runs the code generators (`buf generate`).
2. **protoc-gen-go** generates the Go types for the messages.
3. **protoc-gen-go-grpc** generates the Go server interface and client for the services.
4. **grpc-go** (`google.golang.org/grpc`) is the gRPC library itself, which the generated code and our server use.

Check it worked: `go tool buf --version` prints a version number.

For calling the server by hand, install **grpcurl**, which is `curl` for gRPC. It's a tool for you, not for the project, so it goes in your own `~/go/bin` rather than in `go.mod`:

```bash
go install github.com/fullstorydev/grpcurl/cmd/grpcurl@latest
```

(If `grpcurl` isn't found afterwards, add `$(go env GOPATH)/bin` to your `PATH`.) For syntax colours in your editor, install a Protocol Buffers extension; for VS Code, the "Buf" extension also shows lint problems as you type.

## Where we stopped
<!-- bite: 6456161c-cef5-4924-aedc-3e92d8397409 -->

Mama Put API has REST for everyone and GraphQL for the phone app. Part 6 is coming: a separate **notifications service** that texts Ada "your jollof is ready". To write that message, it needs the dish's name, many times a day. It could call `GET /v2/menu/1` like any client. But:

1. JSON is text: field names repeated in every message, numbers written out as digits, parsed on both sides.
2. Nothing makes the two services agree on the shape. Rename a field in the API and the notifications service breaks at runtime, in production, at 12:40.
3. Lesson 17's Paystack client needed a timeout we had to remember to add. Every service call needs one.

Services talking to services want a strict contract, small messages and built-in deadlines. That's gRPC. It was made at Google for exactly this, and much of the world's gRPC code is Go.

## Think of it like this
<!-- bite: 618b9b9b-7a18-4b9a-8afe-12c24e865566 -->

Two kitchens share one building. The cook in kitchen A sometimes needs a dish's price from kitchen B.

The REST way: write a note in full sentences, "Dear kitchen B, kindly tell me the name and price of dish number one", walk it over, wait for a note back in full sentences.

The gRPC way: both kitchens agreed on a printed form long ago. Box 1 is the dish number, box 3 is the price. You tick boxes and slide the form through a hatch in the wall. Kitchen B fills boxes and slides it back. Fast, small, and nobody can misread it, because the form is the same on both sides.

**Where the picture stops working.** In a real kitchen, if you add a box to the form, the old forms are just thrown away. With services, old and new forms are in use at the same time for a while, because you can't update every service at the same instant. So there are rules for changing the form (step 8).

## Terms used in this lesson
<!-- bite: 9d10400d-09a1-424b-a365-d9c04213e302 -->

1. **RPC**: This means remote procedure call. It's calling a function that runs in another program, usually on another machine.
2. **Protocol Buffers**: This is also called **protobuf**. It's Google's format for messages: a typed schema, and a small binary encoding.
3. **`.proto` file**: This is the file where the services and messages are described. It's the contract.
4. **Message**: This is a typed record, like `Dish`, with numbered fields.
5. **Field number**: This is the number each field has in the `.proto` (`name = 2`). On the wire only the numbers are sent, never the names.
6. **Stub**: This is the generated client code: a Go type whose methods make the remote calls.
7. **Interceptor**: This is gRPC's middleware. It wraps every call on the server (or client), to log, recover panics or turn errors into statuses.
8. **Deadline**: This is the moment a call must be finished by. It's sent with the call, so the server knows it too.
9. **Status code**: This is gRPC's version of an HTTP status: `OK`, `NOT_FOUND`, `INVALID_ARGUMENT`, `UNAVAILABLE` and so on.
10. **Streaming**: This is when one call carries many messages instead of one: from the server, from the client, or both.

## Step 1: what gRPC gives you
<!-- bite: b635a046-a06e-4073-af6f-829e863cc89d -->

| | REST + JSON | gRPC |
|---|---|---|
| Contract | Optional (OpenAPI, which we wrote in lesson 11) | Required: the `.proto` file is the API |
| Message size | Text, field names repeated | Binary, field numbers, much smaller |
| Speed | Parse JSON on each side | Fast binary encoding, one HTTP/2 connection carrying many calls at once |
| Timeouts | You remember to add them | Deadlines are part of every call, and travel to the next service |
| Streaming | SSE (one way), WebSockets | Built in, both directions |
| Generated clients | Optional | In almost every language from the same `.proto` |
| Browsers | Natively | Not directly; needs a proxy or gRPC-Web |
| Reading it by hand | `curl` and your eyes | Needs tools; the bytes aren't readable |

Those last two rows are why gRPC is mostly *between services*: browsers can't speak plain gRPC, and you can't debug it by looking at it. For internal calls, nobody needs to read it by hand, and every other row is a win.

In Go, the deadline row is even better than it sounds. A gRPC deadline arrives on the server as the **`context.Context`** of the call, the same kind of context we've passed to every database query since lesson 8. So when a caller gives up, our Postgres query is cancelled too, with no extra code.

## Step 2: the `.proto` file
<!-- bite: 0de501f4-c70d-4e4e-a514-75192c0212b3 -->

`proto/mamaput/menu/v1/menu.proto`:

```proto
syntax = "proto3";

package mamaput.menu.v1;

option go_package = "mamaput/internal/gen/mamaput/menu/v1;menuv1";

// Read-only menu access for Mama Put's own services.
service MenuService {
  // One dish by ID. NOT_FOUND if there's no such dish.
  rpc GetDish(GetDishRequest) returns (GetDishResponse);

  // Many dishes at once, at most 100 IDs. Unknown IDs are left out of the response.
  rpc BatchGetDishes(BatchGetDishesRequest) returns (BatchGetDishesResponse);

  // Sends a message each time a dish's portions change, until the caller hangs up.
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
2. **`option go_package`**: where the generated Go goes, and what its package is called. Before the `;` is the import path (`mamaput/internal/gen/mamaput/menu/v1`); after it is the package name, `menuv1`. Every Go project with protobuf uses names like `menuv1`, so `v1` and `v2` can be imported side by side.
3. **Every RPC has its own request and its own response message**, even when the request is one ID and the response is one dish. `GetDishRequest` can gain fields later, and so can `GetDishResponse` (a "this dish is new" flag, say). A bare `Dish` as the response couldn't. `buf lint` insists on this, and on the names: `GetDish` takes `GetDishRequest` and returns `GetDishResponse`.
4. **`repeated`** means a list.
5. **`int64` for money and IDs.** Kobo can grow past what `int32` holds (about ₦21 million), and money must never overflow. In Go, `int64` is just `int64`. (In JavaScript it isn't, which is why the Express lesson sends prices as strings. One less problem here.)
6. **`optional`** means "may be absent, and you can tell". Without it, a missing `string` reads as `""`, and you can't tell "no photo" from "a photo with an empty name". In Go, an `optional string` becomes a `*string`: `nil` means absent.
7. **Field names are `snake_case`** by protobuf convention. The Go generator turns `price_kobo` into `PriceKobo`.
8. **Comments are documentation.** The `.proto` file is the contract other teams read, so it says what each call does and what errors it gives.

Where does the file live? In this repository for now, in its own `proto/` folder, outside `internal/`. It isn't Go; it's the contract. When there are several services in several repositories, teams often move `.proto` files to a shared one, so every service builds from the same copy.

## Step 3: generating Go
<!-- bite: d264e70b-11e5-4863-968a-d806df490ae1 -->

Two small config files at the root of the module. `buf.yaml` says where the `.proto` files are and which rules to check:

```yaml
version: v2
modules:
  - path: proto
lint:
  use:
    - STANDARD
breaking:
  use:
    - FILE
```

`buf.gen.yaml` says which generators to run:

```yaml
version: v2
plugins:
  - local: ["go", "tool", "protoc-gen-go"]
    out: internal/gen
    opt: paths=source_relative
  - local: ["go", "tool", "protoc-gen-go-grpc"]
    out: internal/gen
    opt: paths=source_relative
```

`local: ["go", "tool", "protoc-gen-go"]` is the useful trick: buf runs the generator through `go tool`, at the version in `go.mod`, so nobody needs it installed anywhere else. `paths=source_relative` means `proto/mamaput/menu/v1/menu.proto` becomes `internal/gen/mamaput/menu/v1/...`, the same folders under a different root.

Then:

```bash
go tool buf lint
go tool buf generate
```

`lint` prints nothing when the file follows the rules. `generate` writes two files:

1. **`internal/gen/mamaput/menu/v1/menu.pb.go`**: a Go struct for every message (`menuv1.Dish`, `menuv1.GetDishRequest`, ...), with the code to encode and decode them, and a getter for every field: `GetName()`, `GetPriceKobo()`.
2. **`internal/gen/mamaput/menu/v1/menu_grpc.pb.go`**: the service in Go. A `MenuServiceServer` interface for us to implement, a `MenuServiceClient` for callers, `RegisterMenuServiceServer` and `NewMenuServiceClient`.

The server interface it wrote:

```go
type MenuServiceServer interface {
	GetDish(context.Context, *GetDishRequest) (*GetDishResponse, error)
	BatchGetDishes(context.Context, *BatchGetDishesRequest) (*BatchGetDishesResponse, error)
	WatchPortions(*WatchPortionsRequest, grpc.ServerStreamingServer[WatchPortionsResponse]) error
	mustEmbedUnimplementedMenuServiceServer()
}
```

Ordinary Go: a context first, a request pointer in, a response pointer and an `error` out. Like gqlgen's files, these are never edited by hand.

buf has to run from the module root, where `buf.yaml` is, so instead of a `//go:generate` line, the `Makefile`'s `generate` target gets one more command:

```makefile
generate:
	go generate ./...
	go tool buf generate
```

`make generate` now regenerates OpenAPI types, GraphQL and gRPC together.

**Use the getters.** `req.GetId()` instead of `req.Id`. Getters work on a `nil` message (they return the zero value), so `res.GetDish().GetName()` can never panic, even when `Dish` is missing. Reaching through fields would.

## Step 4: the server
<!-- bite: 666e1df5-9560-451e-b81a-3748763415bb -->

`internal/grpcapi/menu.go`:

```go
// Package grpcapi serves Mama Put's gRPC API, for our own services.
package grpcapi

import (
	"context"

	"mamaput/internal/apperr"
	menuv1 "mamaput/internal/gen/mamaput/menu/v1"
	"mamaput/internal/menu"
)

// Menu is what the gRPC menu service needs from the menu package.
type Menu interface {
	Get(ctx context.Context, id int64) (menu.Dish, error)
	Many(ctx context.Context, ids []int64) ([]menu.Dish, error)
}

// Portions is a feed of portion changes (lesson 20's hub idea, for dishes).
type Portions interface {
	Subscribe() (<-chan menu.PortionsChanged, func())
}

type MenuServer struct {
	menuv1.UnimplementedMenuServiceServer
	menu     Menu
	portions Portions
}

func NewMenuServer(m Menu, p Portions) *MenuServer {
	return &MenuServer{menu: m, portions: p}
}

var (
	errBadID   = apperr.New(apperr.Invalid, "bad-id", "IDs are positive whole numbers.")
	errTooMany = apperr.New(apperr.Invalid, "too-many-ids", "Ask for at most 100 dishes per call.")
)

func (s *MenuServer) GetDish(ctx context.Context, req *menuv1.GetDishRequest) (*menuv1.GetDishResponse, error) {
	if req.GetId() < 1 {
		return nil, errBadID
	}
	d, err := s.menu.Get(ctx, req.GetId())
	if err != nil {
		return nil, err
	}
	return &menuv1.GetDishResponse{Dish: toProto(d)}, nil
}

func (s *MenuServer) BatchGetDishes(ctx context.Context, req *menuv1.BatchGetDishesRequest) (*menuv1.BatchGetDishesResponse, error) {
	ids := req.GetIds()
	if len(ids) > 100 {
		return nil, errTooMany
	}
	for _, id := range ids {
		if id < 1 {
			return nil, errBadID
		}
	}
	dishes, err := s.menu.Many(ctx, ids)
	if err != nil {
		return nil, err
	}
	out := &menuv1.BatchGetDishesResponse{Dishes: make([]*menuv1.Dish, 0, len(dishes))}
	for _, d := range dishes {
		out.Dishes = append(out.Dishes, toProto(d))
	}
	return out, nil
}

func toProto(d menu.Dish) *menuv1.Dish {
	out := &menuv1.Dish{
		Id:           d.ID,
		Name:         d.Name,
		PriceKobo:    int64(d.Price),
		Available:    d.Available,
		PortionsLeft: int32(d.PortionsLeft),
	}
	if d.PhotoThumb != "" {
		url := "/photos/" + d.PhotoThumb
		out.ThumbnailUrl = &url
	}
	return out
}
```

The same lesson again: the handlers are **thin**. `s.menu.Get` is the menu service from lesson 4, with lesson 19's cache in front of it, and `Many` is the one lesson 21 added for the dataloader. REST, GraphQL and gRPC are three doors into one kitchen.

Things to notice:

1. **`menuv1.UnimplementedMenuServiceServer` is embedded.** The generated interface has a hidden method, `mustEmbedUnimplementedMenuServiceServer`, so you *must* embed this. It gives every RPC a default that answers `UNIMPLEMENTED`. The point is the future: when someone adds a `ListSpecials` RPC to the `.proto` and regenerates, our server still compiles, and callers of the new RPC get a clear `UNIMPLEMENTED` until we write it. Embed it **by value**, as here, not as a pointer (a `nil` pointer would panic when one of its methods is called; the generated code checks for this when you register).
2. **`toProto` is the presenter.** Like lesson 10's wire types, the message is its own type, separate from `menu.Dish`. The domain type can change without changing the contract.
3. **Input is still checked at the door** (lesson 6). The `.proto` guarantees `id` is an `int64`; it doesn't guarantee it's a sensible one. A missing `id` arrives as `0`, since proto3 fields without `optional` can't be absent, so `< 1` catches both "zero" and "not sent". And lists get limits, like every list in every API.
4. **Handlers return our own errors.** `errBadID` is an `*apperr.Error`, and `s.menu.Get` returns `menu.ErrDishNotFound` as always. Turning those into gRPC statuses is one interceptor's job, in step 5, so it can't be forgotten in one handler.

### The server itself

`internal/grpcapi/server.go`:

```go
package grpcapi

import (
	"log/slog"

	"google.golang.org/grpc"
	"google.golang.org/grpc/health"
	healthpb "google.golang.org/grpc/health/grpc_health_v1"
	"google.golang.org/grpc/reflection"

	menuv1 "mamaput/internal/gen/mamaput/menu/v1"
)

type Options struct {
	Production bool
}

// NewServer builds the gRPC server with every service on it. The caller starts it.
func NewServer(log *slog.Logger, m *MenuServer, opt Options) *grpc.Server {
	srv := grpc.NewServer(
		grpc.ChainUnaryInterceptor(Log(log), Errors(log), Recover(log)),
		grpc.ChainStreamInterceptor(StreamErrors(log)),
		grpc.MaxRecvMsgSize(1<<20),
	)
	menuv1.RegisterMenuServiceServer(srv, m)

	healthpb.RegisterHealthServer(srv, health.NewServer())
	if !opt.Production {
		reflection.Register(srv)
	}
	return srv
}
```

1. **`ChainUnaryInterceptor(Log, Errors, Recover)`** is lesson 3's middleware chain, for gRPC. The first is the outermost: `Log` sees the final status, after `Errors` has converted it; `Recover` is closest to the handler, so it catches its panics. Unary calls (one request, one response) and streaming calls have separate chains.
2. **`MaxRecvMsgSize(1<<20)`**: the most a single incoming message may be, 1 MB. (4 MB is grpc-go's default; our requests are a few bytes.) Lesson 6's size limit, again.
3. **The health service** is gRPC's standard "are you alive?" RPC. Lesson 28's Docker health checks and load balancers know how to ask it.
4. **Reflection** lets tools ask the server for its own `.proto`, so `grpcurl` works without being given the file. Handy in development; off in production for the same reason as GraphQL introspection.

### Running it beside the HTTP server

In `cmd/api/main.go`'s `run`, after the services are built:

```go
lis, err := net.Listen("tcp", getenv("GRPC_ADDR")) // "127.0.0.1:50051" in development
if err != nil {
	return fmt.Errorf("grpc listen: %w", err)
}
grpcSrv := grpcapi.NewServer(logger, grpcapi.NewMenuServer(menuService, portions),
	grpcapi.Options{Production: production})
go func() {
	if err := grpcSrv.Serve(lis); err != nil {
		logger.Error("grpc server stopped", "error", err)
	}
}()
defer grpcSrv.GracefulStop()
logger.Info("grpc listening", "addr", lis.Addr().String())
```

Two ports now: 8080 for the outside world (REST, GraphQL, webhooks), 50051 for our own services. **50051 is never exposed to the internet**: `127.0.0.1` means only programs on this machine can connect, and in lesson 28, Docker only lets other containers reach it. There's no TLS and no login on it yet. That's acceptable for this lesson on one laptop; lesson 26 adds authentication between services, before anything else calls it.

`GracefulStop` stops taking new calls and waits for running ones to finish, the gRPC version of `http.Server.Shutdown`. Lesson 28 puts both shutdowns together properly, with a time limit, because `GracefulStop` waits for streams too, and a `WatchPortions` stream never finishes by itself.

`portions` is a feed built exactly like lesson 20's `Hub` and `Events`, on a Redis channel called `portions`, with the orders service publishing after every order and every restock. You've written that code once already, so it's in the practice.

**Next:** [[backend/frameworks/net-http/54-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]].

## About this lesson
<!-- bite: 6c004536-f143-408c-951b-6ee571ac4a6d -->

Part 1 of 2 of the old lesson *gRPC*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/net-http/54-grpc-2|gRPC 2: Errors, Deadlines, Streams and Safe Changes]] until it is brought to the standard.
