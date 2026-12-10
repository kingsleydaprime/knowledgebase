---
id: 030bb5cc-4eb0-4531-83c5-b45315e08ccf
---

# gRPC 2: Errors, Deadlines, Streams and Safe Changes

**This lesson carries on from [[backend/frameworks/net-http/53-grpc-1|gRPC 1: A .proto and a Server]].**

## Step 5: errors as status codes
<!-- bite: e4f4df38-1864-4320-856f-e3453037820c -->

gRPC has its own small set of status codes. Our `apperr` kinds map onto them. `internal/grpcapi/errors.go`:

```go
package grpcapi

import (
	"context"
	"errors"
	"log/slog"
	"runtime/debug"

	"google.golang.org/genproto/googleapis/rpc/errdetails"
	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"

	"mamaput/internal/apperr"
)

// codeFor is lesson 7's statusFor, for gRPC.
var codeFor = map[apperr.Kind]codes.Code{
	apperr.Invalid:         codes.InvalidArgument,
	apperr.Unauthenticated: codes.Unauthenticated,
	apperr.Forbidden:       codes.PermissionDenied,
	apperr.NotFound:        codes.NotFound,
	apperr.Conflict:        codes.Aborted,
	apperr.RuleBroken:      codes.FailedPrecondition,
	apperr.Upstream:        codes.Unavailable,
	apperr.TooLarge:        codes.ResourceExhausted,
}

// toStatus turns any error into a gRPC status a caller may see.
func toStatus(ctx context.Context, log *slog.Logger, err error) error {
	if err == nil {
		return nil
	}
	if _, ok := status.FromError(err); ok {
		return err // already a status, e.g. from Recover
	}
	switch {
	case errors.Is(err, context.Canceled):
		return status.Error(codes.Canceled, "the caller cancelled")
	case errors.Is(err, context.DeadlineExceeded):
		return status.Error(codes.DeadlineExceeded, "the caller's deadline passed")
	}

	var appErr *apperr.Error
	if errors.As(err, &appErr) {
		if code, ok := codeFor[appErr.Kind]; ok {
			st := status.New(code, appErr.Message)
			withInfo, derr := st.WithDetails(&errdetails.ErrorInfo{Domain: "mamaput", Reason: appErr.Code})
			if derr == nil {
				return withInfo.Err()
			}
			return st.Err()
		}
	}
	log.ErrorContext(ctx, "grpc call failed", "error", err)
	return status.Error(codes.Internal, "internal error")
}

// Errors is a unary interceptor: handlers return our errors, callers get statuses.
func Errors(log *slog.Logger) grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, handler grpc.UnaryHandler) (any, error) {
		resp, err := handler(ctx, req)
		return resp, toStatus(ctx, log, err)
	}
}

// StreamErrors does the same for streaming calls.
func StreamErrors(log *slog.Logger) grpc.StreamServerInterceptor {
	return func(srv any, ss grpc.ServerStream, info *grpc.StreamServerInfo, handler grpc.StreamHandler) error {
		return toStatus(ss.Context(), log, handler(srv, ss))
	}
}

// Recover turns a panic in a handler into INTERNAL, instead of killing the server.
func Recover(log *slog.Logger) grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, handler grpc.UnaryHandler) (resp any, err error) {
		defer func() {
			if p := recover(); p != nil {
				log.ErrorContext(ctx, "grpc handler panicked", "method", info.FullMethod, "panic", p, "stack", string(debug.Stack()))
				err = status.Error(codes.Internal, "internal error")
			}
		}()
		return handler(ctx, req)
	}
}

// Log records each call, like lesson 3's LogRequests.
func Log(log *slog.Logger) grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, handler grpc.UnaryHandler) (any, error) {
		resp, err := handler(ctx, req)
		log.InfoContext(ctx, "grpc", "method", info.FullMethod, "code", status.Code(err).String())
		return resp, err
	}
}
```

How it fits together:

1. **An interceptor is a function wrapped around the handler.** It gets the context, the request, `info` (which RPC this is: `info.FullMethod` is `/mamaput.menu.v1.MenuService/GetDish`) and `handler`, the next step. It calls `handler`, and can look at or change what comes back. Exactly lesson 3's `func(http.Handler) http.Handler`, with a different shape.
2. **One of ours** becomes the matching code, with our message. Our stable code (`dish-not-found`) goes into an **`ErrorInfo` detail**: a standard protobuf message from Google for exactly this, which any gRPC client in any language can read. A caller can tell `dish-not-found` from any other `NOT_FOUND`.
3. **A cancelled or timed-out call** gets `CANCELED` or `DEADLINE_EXCEEDED`, not `INTERNAL`. When a caller gives up, the context cancels our database query, the query returns `context.Canceled`, and that's not a bug on our side. `errors.Is` finds it even when pgx has wrapped it.
4. **Anything else is hidden**: `INTERNAL` with "internal error", and the real error in our log. In the test, a fake store fails with `pgx: connection refused 10.0.0.3`; the caller never sees the address.
5. **`Recover` uses a named result, `(resp any, err error)`.** A deferred function can change a named result after a panic, which is how a panic turns into a returned `INTERNAL`. Without this interceptor, a panic in a gRPC handler **crashes the whole program**, HTTP server and all: grpc-go doesn't recover panics for you, unlike `net/http`, which at least catches them per connection.

The `codeFor` map has the same weakness as lesson 13's policy map: a new `apperr.Kind` with no entry here falls through to `INTERNAL`. Safe, but silent. Add a test that loops over every kind and checks it has a code, like lesson 13's `TestEveryActionHasARule`.

`UNAVAILABLE` has a special meaning: "try again, this is temporary". Lesson 26's retries will retry only that one. Use it only for things that really are temporary (Paystack down, the database restarting), never for "you sent something wrong".

## Step 6: calling it
<!-- bite: 25bf728d-e65a-4047-9e15-6a446d79f605 -->

**From the command line.** Start the API, and with reflection on, grpcurl can find everything by itself:

```bash
grpcurl -plaintext 127.0.0.1:50051 list
```

```text
grpc.health.v1.Health
grpc.reflection.v1.ServerReflection
grpc.reflection.v1alpha.ServerReflection
mamaput.menu.v1.MenuService
```

```bash
grpcurl -plaintext -d '{"id": 1}' 127.0.0.1:50051 mamaput.menu.v1.MenuService/GetDish
```

```json
{
  "dish": {
    "id": "1",
    "name": "Jollof rice",
    "priceKobo": "150000",
    "available": true,
    "portionsLeft": 12
  }
}
```

grpcurl shows the binary answer as JSON, using protobuf's standard JSON rules: names in `camelCase`, and `int64` written as a string (`"150000"`), because JavaScript can't hold every `int64` exactly. On the wire it's a few bytes of binary, and in Go it's an `int64`.

Try `{"id": 999}` and see `Code: NotFound` with `"reason": "dish-not-found"` in the details, and `{"id": 0}` for `InvalidArgument`. Okay!!!!! The menu speaks gRPC.

**From Go.** This is what the notifications service will do in lesson 25, and what the test does:

```go
conn, err := grpc.NewClient("127.0.0.1:50051",
	grpc.WithTransportCredentials(insecure.NewCredentials()))
if err != nil {
	return err
}
defer conn.Close()
menuClient := menuv1.NewMenuServiceClient(conn)

// every call, a deadline
ctx, cancel := context.WithTimeout(ctx, 500*time.Millisecond)
defer cancel()
res, err := menuClient.GetDish(ctx, &menuv1.GetDishRequest{Id: 1})
switch status.Code(err) {
case codes.OK:
	fmt.Println(res.GetDish().GetName()) // Jollof rice
case codes.NotFound:
	// the dish was deleted; write the message without its name
default:
	return fmt.Errorf("get dish: %w", err)
}
```

1. **`grpc.NewClient`** makes a client connection. It doesn't connect yet; it connects on the first call, and reconnects by itself if the connection drops. (Older code uses `grpc.Dial`, which is deprecated.) **Make it once and share it**: one connection carries many calls at the same time over HTTP/2. A new connection per call throws that away.
2. **`insecure.NewCredentials()`** means no TLS. Fine on one machine; lesson 26 changes it.
3. **The deadline is the context.** `context.WithTimeout(ctx, 500*time.Millisecond)`: if there's no answer in half a second, the call fails with `DEADLINE_EXCEEDED`. gRPC sends the deadline to the server, where it becomes the deadline of the handler's `ctx`, which our services pass to Postgres. Nobody keeps working on an answer nobody's waiting for. And if the notifications service was itself handling something with a deadline, passing its `ctx` along means the menu call can never outlive it. Deadlines **travel**, which is the key idea of lesson 26.
4. **`status.Code(err)`** reads the code from any error: `OK` for `nil`, `UNKNOWN` for an error that isn't a status. The `ErrorInfo` reason is in `status.Convert(err).Details()`.
5. **`defer cancel()`** is required. A context with a timeout holds a timer until it's cancelled; forgetting `cancel` leaks it, and `go vet` warns you.

## Step 7: streaming
<!-- bite: 5003a304-f2d0-4e8e-991b-3b81bbb0fc5d -->

`WatchPortions` returns `stream WatchPortionsResponse`: one request, then many messages, until someone hangs up. It's lesson 20's SSE idea, for services:

```go
func (s *MenuServer) WatchPortions(req *menuv1.WatchPortionsRequest, stream menuv1.MenuService_WatchPortionsServer) error {
	wanted := map[int64]bool{}
	for _, id := range req.GetDishIds() {
		wanted[id] = true
	}
	changes, unsubscribe := s.portions.Subscribe()
	defer unsubscribe()

	for {
		select {
		case <-stream.Context().Done():
			return nil // the caller hung up, or its deadline passed
		case c, ok := <-changes:
			if !ok {
				return apperr.New(apperr.Upstream, "too-slow", "You fell behind; call WatchPortions again.")
			}
			if len(wanted) > 0 && !wanted[c.DishID] {
				continue
			}
			err := stream.Send(&menuv1.WatchPortionsResponse{DishId: c.DishID, PortionsLeft: int32(c.Left)})
			if err != nil {
				return err
			}
		}
	}
}
```

Compare it with lesson 20's kitchen stream: subscribe, then `select` on "the caller went away" and "an event arrived", `defer unsubscribe()` so nothing leaks, and a feed that drops listeners who fall too far behind. The differences are small:

1. **`stream.Send`** writes one message and flushes it. No SSE format, no `ResponseController`: gRPC frames each message itself.
2. **No heartbeat.** HTTP/2 has its own keepalive pings; grpc-go's `keepalive` server options control them, and lesson 28 sets them for the proxy.
3. **A dropped listener gets `UNAVAILABLE`**, through `StreamErrors`, which tells a well-written caller "call again". Lesson 20's screen reconnected by itself; here the caller's code does it, in a loop with a short wait.

On the client, a stream is a loop over `Recv`:

```go
stream, err := menuClient.WatchPortions(ctx, &menuv1.WatchPortionsRequest{DishIds: []int64{1}})
if err != nil {
	return err
}
for {
	msg, err := stream.Recv()
	if err != nil {
		return err // io.EOF when the server ends the stream cleanly
	}
	fmt.Println(msg.GetDishId(), msg.GetPortionsLeft())
}
```

No timeout on this `ctx`: a watch is meant to stay open. Cancelling the context is how the caller hangs up.

gRPC can stream in both directions too (`stream` on the request *and* the response), for things like a chat or a live game. We won't need it.

## Step 8: changing a `.proto` safely
<!-- bite: ad164f40-85a0-482c-b1c6-8ef62846f42c -->

Every service that talks to this one was built from the same `.proto`. When you change it, old and new versions run side by side for a while, because you can't redeploy every service at the same instant. Protobuf is designed for that, as long as you follow its rules, which are [[backend/frameworks/net-http/20-versioning-1|lesson 10]]'s rules, made precise:

**Safe:**

1. **Add a new field with a new number.** Old readers skip numbers they don't know. Old writers don't send it, so new readers get its zero value.
2. **Add a new RPC.** Old clients just don't call it, and old servers answer `UNIMPLEMENTED` (thanks to the embedded struct from step 4).
3. **Rename a field.** The wire only has numbers, so the bytes don't change. (Your Go code changes, because `PriceKobo` becomes a different name; and anything using the JSON form, like grpcurl, sees the new name.)

**Breaking:**

1. **Changing a field's number**, or **reusing an old number** for something new. Old services read the new data as the old field. It's the worst kind of bug: no error, just wrong data.
2. **Changing a field's type** (`int32` to `string`).
3. **Removing a field** without reserving its number.
4. **Changing what a field means** (kobo to naira, the most dangerous, again).

When you remove a field, reserve it, so nobody reuses it by accident:

```proto
message Dish {
  reserved 6;
  reserved "thumbnail_url";
  // ...
}
```

The compiler then refuses any new field numbered 6 or named `thumbnail_url`.

You don't have to remember all this: **`buf breaking`** compares the `.proto` files with an earlier version and lists every breaking change. I tried it by changing `price_kobo = 3` to `price_kobo = 7`:

```bash
go tool buf breaking --against '.git#branch=main'
```

```text
proto/mamaput/menu/v1/menu.proto:35:1:Previously present field "3" with name "price_kobo" on message "Dish" was deleted.
```

`--against '.git#branch=main'` means "compare with the `proto` files as they are on `main`". A non-empty answer exits with an error, so in lesson 29's pipeline it fails the build. For a change that really must break, make `mamaput.menu.v2` in `proto/mamaput/menu/v2/`, serve both, move callers over, and retire `v1`, exactly like lesson 10.

## Step 9: testing
<!-- bite: 0f523a1b-8f13-41cc-9875-69c8853ce128 -->

gRPC tests don't need a real port. **`bufconn`** (from grpc-go's `test/bufconn` package) is a network listener that lives entirely in memory: the server listens on it, the client dials it, and everything between them is real gRPC, interceptors and all. `internal/grpcapi/menu_test.go`:

```go
func client(t *testing.T, m Menu, p Portions) menuv1.MenuServiceClient {
	t.Helper()
	lis := bufconn.Listen(1 << 20)
	srv := NewServer(slog.New(slog.NewTextHandler(io.Discard, nil)), NewMenuServer(m, p), Options{})
	go srv.Serve(lis)
	t.Cleanup(srv.Stop)

	conn, err := grpc.NewClient("passthrough:///bufnet",
		grpc.WithContextDialer(func(ctx context.Context, _ string) (net.Conn, error) { return lis.DialContext(ctx) }),
		grpc.WithTransportCredentials(insecure.NewCredentials()))
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { conn.Close() })
	return menuv1.NewMenuServiceClient(conn)
}

func reason(err error) string {
	for _, d := range status.Convert(err).Details() {
		if info, ok := d.(*errdetails.ErrorInfo); ok {
			return info.Reason
		}
	}
	return ""
}

func TestGetDishNotFound(t *testing.T) {
	c := client(t, fakeMenu{}, &fakeFeed{})

	_, err := c.GetDish(t.Context(), &menuv1.GetDishRequest{Id: 99})

	if status.Code(err) != codes.NotFound || reason(err) != "dish-not-found" {
		t.Fatalf("got %v (reason %q), want NOT_FOUND dish-not-found", err, reason(err))
	}
}

func TestDeadlineReachesTheServer(t *testing.T) {
	c := client(t, fakeMenu{delay: time.Second}, &fakeFeed{})
	ctx, cancel := context.WithTimeout(t.Context(), 100*time.Millisecond)
	defer cancel()

	start := time.Now()
	_, err := c.GetDish(ctx, &menuv1.GetDishRequest{Id: 1})

	if status.Code(err) != codes.DeadlineExceeded {
		t.Fatalf("got %v, want DEADLINE_EXCEEDED", err)
	}
	if took := time.Since(start); took > 300*time.Millisecond {
		t.Fatalf("took %v; the deadline didn't work", took)
	}
}
```

`passthrough:///bufnet` is a made-up address; `passthrough` tells grpc-go not to look the name up, and `WithContextDialer` hands it our in-memory connection instead. The fake menu's slow `Get` waits on `ctx.Done()`, like a real query does, so the deadline test proves the whole chain: the client's timeout travels to the server, the server's context ends, and the "query" stops.

What to test:

1. A dish comes back, with `ThumbnailUrl` `nil` when there's no photo.
2. An unknown ID gives `NOT_FOUND` with reason `dish-not-found`; ID 0 gives `INVALID_ARGUMENT`; 101 IDs give `too-many-ids`.
3. A fake store failing with an address inside gives `INTERNAL` with "internal error", and nothing more.
4. A handler that panics gives `INTERNAL`, and the server keeps answering the next call.
5. The deadline test above: about 100 milliseconds, not 1 second.
6. `WatchPortions` for dish 1 receives dish 1's change and not dish 2's.
7. Every `apperr.Kind` has an entry in `codeFor`.

All of these ran under `-race` while I wrote this lesson, in about a second.

## The Go in this lesson
<!-- bite: 6fadbbbb-3ba0-4424-97a8-475db56916ca -->

1. **`go get -tool` for three tools**, and buf's `local: ["go", "tool", "protoc-gen-go"]`: Generators run at the versions in `go.mod`, with nothing installed globally.
2. **`option go_package = "path;name"`**: The import path and package name of the generated code. Names like `menuv1` let versions sit side by side.
3. **Generated getters, `req.GetId()`**: Safe on `nil` messages, returning the zero value. Prefer them to reading fields.
4. **`optional string` becomes `*string`**: `nil` means "not sent".
5. **Embedding `menuv1.UnimplementedMenuServiceServer` by value**: Gives every RPC a default answer, so adding RPCs to the `.proto` never breaks the build.
6. **Interceptors**: `grpc.UnaryServerInterceptor` is `func(ctx, req any, info, handler) (any, error)`. `grpc.ChainUnaryInterceptor` runs them outermost first.
7. **`status.New(code, msg).WithDetails(&errdetails.ErrorInfo{...})`**: A status with a typed detail attached. `status.Code(err)` and `status.Convert(err).Details()` read them back.
8. **A named result changed by `defer`**: `func(...) (resp any, err error)`, with `err = ...` inside a deferred `recover`. The only way to turn a panic into a return value.
9. **`grpc.NewClient`**, once, shared: It connects lazily and carries many calls on one HTTP/2 connection.
10. **`context.WithTimeout` as the deadline**: The same context as everywhere else, sent to the server with the call.
11. **Generics in generated code, `grpc.ServerStreamingServer[WatchPortionsResponse]`**: A stream whose `Send` only takes that message type.
12. **`d.(*errdetails.ErrorInfo)`**: A type assertion with `ok`, picking one kind of detail out of a list of `any`.
13. **`bufconn.Listen`** and **`grpc.WithContextDialer`**: A real gRPC server and client, connected in memory, for tests.
14. **`defer grpcSrv.GracefulStop()`**: Stop taking calls and finish the running ones when `run` returns.

## Your project so far
<!-- bite: 9facec87-ba51-4130-a9b5-96f698869c8f -->

```text
mama-put/
├── go.mod                         ← tools: buf, protoc-gen-go, protoc-gen-go-grpc; google.golang.org/grpc
├── buf.yaml                       ← NEW: where the protos are; lint STANDARD; breaking FILE
├── buf.gen.yaml                   ← NEW: the two Go generators, run through go tool
├── Makefile                       ← generate runs buf generate too; lint runs buf lint
├── proto/
│   └── mamaput/menu/v1/
│       └── menu.proto             ← NEW: MenuService: GetDish, BatchGetDishes, WatchPortions
├── cmd/
│   └── api/main.go                ← listens on GRPC_ADDR (127.0.0.1:50051), Serve in a goroutine, GracefulStop
└── internal/
    ├── gen/mamaput/menu/v1/       ← GENERATED: menu.pb.go, menu_grpc.pb.go — never edit
    ├── grpcapi/                   ← NEW package
    │   ├── menu.go                ← MenuServer: thin calls into the menu service; toProto; WatchPortions
    │   ├── errors.go              ← codeFor, toStatus with ErrorInfo, Errors, StreamErrors, Recover, Log
    │   ├── server.go              ← NewServer: interceptor chains, size limit, health, reflection outside production
    │   └── menu_test.go           ← bufconn: dishes, NOT_FOUND reasons, hidden errors, panics, deadlines, streams
    └── menu/
        └── portions.go            ← NEW: PortionsChanged, and the Redis feed (practice)
```

## Common mistakes
<!-- bite: d76dbcce-69ee-4ec7-aac9-546cb7e1f49c -->

1. **Business rules in gRPC handlers.** The three APIs drift apart. Handlers call services.
2. **No deadline on a call.** It can wait forever, holding a goroutine and a connection. Every call gets `context.WithTimeout`, or a context that already has a deadline.
3. **A new client connection per call.** One `grpc.NewClient`, made at start-up and shared.
4. **Changing or reusing a field number.** Silent data corruption. Add new numbers; `reserved` old ones; run `buf breaking`.
5. **Returning a bare message type from an RPC.** It can never grow. Every RPC gets its own request and response, as `buf lint` insists.
6. **No `Recover` interceptor.** A panic in a gRPC handler takes the whole program down.
7. **Sending internal errors to callers.** `INTERNAL` with a plain message; the details go to the log.
8. **`UNAVAILABLE` for a bad request.** Callers will retry it forever. Only temporary problems are `UNAVAILABLE`.
9. **Reading fields instead of using getters.** `res.Dish.Name` panics when `Dish` is `nil`; `res.GetDish().GetName()` doesn't.
10. **The gRPC port open to the internet.** It's for our own services; bind to `127.0.0.1` or a private network, and add authentication (lesson 26).
11. **Editing generated code.** The next `buf generate` throws it away.

## Check your understanding
<!-- bite: 2f861154-0454-4e5e-9011-4ad702d2caad -->

1. Why does `GetDish` return a `GetDishResponse` with a `Dish` inside, instead of a `Dish`?
2. What happens on the wire if someone changes `price_kobo = 3` to `price_kobo = 7` and only the API is redeployed? How would you have been warned?
3. The notifications service calls `GetDish` with a 500 ms deadline, and the menu's database query is slow today. Follow what happens on both sides.
4. Why does `toStatus` check for `context.Canceled` before anything else, instead of letting it become `INTERNAL`?
5. Why must `MenuServer` embed `UnimplementedMenuServiceServer`, and what does it buy you next month?
6. What does `bufconn` give a test that calling `MenuServer.GetDish` directly wouldn't?

<details>
<summary>Answers, after your attempt</summary>

1. So the response can grow. Next month `GetDishResponse` can gain a field without touching `Dish` or breaking anyone. A bare `Dish` as the response would make that impossible without a new RPC. `buf lint`'s STANDARD rules insist on it.
2. The new API sends the price under number 7. The old notifications service doesn't know 7, so it skips it, and reads field 3 as missing: every price is 0, with no error anywhere. `buf breaking` would have reported "Previously present field 3 ... was deleted" and failed the build.
3. The client sends the deadline with the call. On the server, the handler's `ctx` has the same deadline; the menu service passes it to pgx. After 500 ms the client stops waiting and gets `DEADLINE_EXCEEDED`; at the same moment the server's context ends, pgx cancels the query, and the handler returns `context.DeadlineExceeded`, which `toStatus` turns into `DEADLINE_EXCEEDED` rather than an `INTERNAL` error in the logs.
4. Because a caller giving up isn't a bug on our side. Reporting it as `INTERNAL` would fill the logs with false alarms and make lesson 27's error rate lie. `errors.Is` finds it even when the database driver has wrapped it.
5. The generated interface has a hidden method only the embedded struct provides, so it won't compile without it. Next month, when someone adds an RPC to the `.proto` and regenerates, the server still compiles, and the new RPC answers `UNIMPLEMENTED` until it's written.
6. Real gRPC between a real client and server: the interceptors run (so errors become statuses and panics are recovered), messages are encoded and decoded, and deadlines travel. A direct call would test the handler alone, with our raw `apperr` coming straight back.

</details>

## Practice
<!-- bite: d3cddd12-a2a5-44fc-b55c-c7e8bfa3263a -->

1. Write the tests from step 9, including the panic test (the server still answers after it) and the `codeFor` completeness test.
2. Build the portions feed: `menu.PortionsFeed` with `Publish` and `Listen` on a Redis channel called `portions`, like lesson 20's `Events`, and a hub like lesson 20's `Hub`. Publish from the orders service after every order, and from the menu service when staff change portions. Check with `grpcurl -plaintext -d '{"dishIds":[1]}' 127.0.0.1:50051 mamaput.menu.v1.MenuService/WatchPortions` while you place orders with `curl`.
3. Add a stream interceptor that recovers panics, the streaming twin of `Recover`.
4. Add `ListSpecials(ListSpecialsRequest) returns (ListSpecialsResponse)` to the `.proto`. Run `buf lint` and `buf breaking` (adding an RPC isn't breaking), regenerate, and watch the server still compile before you've written the method.
5. Add `make proto-check` that runs `go tool buf lint` and `go tool buf breaking --against '.git#branch=main'`, ready for lesson 29's pipeline.

**Done when** `grpcurl` lists `mamaput.menu.v1.MenuService` and `GetDish` returns a dish; unknown and bad IDs give `NOT_FOUND` and `INVALID_ARGUMENT` with their reasons; a 100 ms deadline on a slow call fails in about 100 ms; a watch receives changes as orders are placed; changing a field number makes `make proto-check` fail; and `make test` passes with `-race`.

## Before moving on
<!-- bite: 367e6a67-7454-48fc-ae63-c5683ec38ccc -->

Mama Put API now has three doors: REST for everyone, GraphQL for the phone app, and gRPC for our own services, all on the same services underneath. The `.proto` is a contract that tools check for you, every call carries a deadline that travels as a Go context, and a slow database is cancelled the moment nobody's waiting.

All three doors are made for programs written by people who know what they're asking for. The next kind of client is different: an **AI assistant**. Ada asks her assistant "order me two plates of jollof from Mama Put", and the assistant needs to find the menu, understand it, and place the order, without a human writing the code for each step. For that there's a protocol made for AI: MCP. That's the next lesson.

## Related
<!-- bite: abb8235b-1ad1-4a97-83a7-dd769212805f -->

- [[backend/frameworks/net-http/55-mcp-server-1|Next: Building an MCP Server]]
- [[backend/frameworks/express/53-grpc-1|The same lesson in Express]] — `@grpc/grpc-js` with proto-loader at runtime, and `int64` as strings
- [[backend/frameworks/net-http/20-versioning-1|Versioning]] — the same rules, which protobuf makes precise
- [[backend/frameworks/net-http/04-middleware|Middleware]] — what interceptors are, in HTTP
- [[backend/03-api-engineering/index|API Design]] — REST, GraphQL and gRPC side by side

## About this lesson
<!-- bite: 42bbb59f-482c-4c31-96cf-faac39a6b61c -->

**Level:** Advanced. Lesson 22 of the [[backend/frameworks/net-http/index|net/http]] subject. Written for Go 1.24 or later, grpc-go 1.64 or later and protoc-gen-go-grpc 1.5 or later (for the generic stream types) and buf v2 configs. Covers what gRPC is for and why it suits service-to-service calls, the `.proto` language (services, messages, field numbers, `repeated`, `optional`, `go_package`), generating Go with buf and both protoc plugins as Go tools, `buf lint`'s request and response rules, a thin server on the existing services with the embedded `Unimplemented` struct, interceptor chains for logging, errors and panic recovery, mapping `apperr` kinds to status codes with `ErrorInfo` details, cancelled and timed-out calls, health checks and reflection, a shared client with `grpc.NewClient`, deadlines as contexts that reach the database, server streaming with the same subscribe-and-select shape as SSE, safe and breaking `.proto` changes with `reserved` and `buf breaking`, and testing in memory with `bufconn`.

Split from the old lesson *gRPC* on 2026-12-10 into 2 parts, without re-checking the content; this is part 2. Earlier parts: [[backend/frameworks/net-http/53-grpc-1|gRPC 1: A .proto and a Server]].
