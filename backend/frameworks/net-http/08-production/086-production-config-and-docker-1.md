---
id: ab1362b5-0b08-47a1-a692-2143729b4aaf
---

# Production Config and Docker 1: Config, Health and Shutdown

**Getting a backend ready for production means making it predictable: every setting checked the moment the program starts, a way for machines to ask "are you alive, and can you take work?", and a polite way to stop without dropping anyone's request.**

## Before you start
<!-- bite: 89507b59-314c-40e9-99c9-0086fb091300 -->

You should have finished [[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]], with every service logging, counting and tracing, on its own admin port. This lesson gathers up promises made all along the way: [[backend/frameworks/net-http/02-the-core-backend/002-what-net-http-is-and-a-first-server|Your First net/http Server]]' timeouts, [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]' migrations, [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' streams that need ending, [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]' `GracefulStop`, [[backend/frameworks/net-http/07-more-than-one-service/062-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]' separate databases, and [[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]]' admin port.

After this lesson you will be able to:

1. Read every setting once into a typed `Config`, report every problem at once, and keep secrets out of logs.
2. Serve `/livez` and `/readyz`, and know which one a machine should ask when.
3. Stop a Go service politely: stop being ready, drain, finish running requests, end streams, then stop everything else, in order.

## What production config is
<!-- bite: 265091b9-42a3-4bbb-b09a-8abc0b6d726e -->

Today Mama Put runs from `go run` in four terminals, each with a dozen environment variables nobody checks, and deploys kill it mid-request. What would it take to check every setting before the first request, let machines ask "alive? ready?", and stop without dropping anyone? Docker does the packaging that goes with it: [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]] gives the app a database role that can't drop tables and builds each program into a tiny image, and [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]] runs the whole system with Docker Compose.

## What to install
<!-- bite: fa058fdc-1ff2-49ed-98df-b114b9e267d1 -->

**Docker Compose.** It comes with Docker Desktop; on Linux it's the `docker-compose-plugin` package from Docker's own repository. Check it's there:

```bash
docker compose version
```

You want version 2 or later (it prints `Docker Compose version v2...` or higher). Note it's `docker compose`, with a space: the old `docker-compose` program with a hyphen is retired.

Nothing new for Go. Everything in this lesson's code is standard library, plus the modules you already have.

## Where we stopped
<!-- bite: b157616f-a36e-438d-8a9d-befddb7a26ee -->

Count what it takes to run Mama Put on your laptop today:

1. Postgres, two Redis servers, NATS, Jaeger and Prometheus, each started with its own `docker run` and flags you have to remember.
2. `go run ./cmd/migrate`, then `./cmd/api`, `./cmd/worker` and `./cmd/notifications`, each in its own terminal, each with a dozen environment variables.
3. A typo in one of those variables (`DATABSE_URL`) and the program starts anyway, then fails on the first request, or worse, uses a default nobody meant.

And on a real server it gets worse. When you deploy a new version, the old one is killed: what happens to the order being placed at that instant? To the kitchen screens' streams? To the event notifications was halfway through?

## Think of it like this
<!-- bite: e550a92a-b8fe-401c-90e9-0186f0300c3b -->

Mama is opening a second stall, and her cousin will run it. Mama can't be there, so she packs everything into one box: the pots, the gas, the recipes, the price list. Her cousin opens the box anywhere and the stall works exactly the same.

Before opening each morning, the cousin checks the list taped inside the lid: gas? Yes. Rice? Yes. Change for the till? No: then don't open yet. That's checking the config, and the health check.

At closing time, she doesn't just walk away. She stops taking new customers, finishes the plates already being served, tells the people still waiting "we're closing, come back tomorrow", and only then turns off the gas. That's stopping politely.

**Where the picture stops working.** A stall closes once a day. Our programs are stopped and started every time we deploy, maybe several times a day, while customers are still ordering. So closing politely isn't a nicety: it's what decides whether every deploy drops a few orders.

## Terms used in this lesson
<!-- bite: bfb88733-7487-4472-ad49-af5827dcd54b -->

1. **Config**: This is every setting a program needs (addresses, URLs, limits, secrets), read from its environment when it starts.
2. **Secret**: This is a setting that grants access (passwords, keys, tokens), which must never be logged, printed or committed to git.
3. **Liveness**: This answers "is the process running at all?". If not, restart it.
4. **Readiness**: This answers "can it take work right now?". If not, send work elsewhere, but don't restart it.
5. **Graceful shutdown**: This is stopping in order: stop accepting new work, finish what's in progress, then exit.
6. **`SIGTERM`**: This is the signal Docker (and most systems) send a program to ask it to stop. If it hasn't stopped after a grace period, they send `SIGKILL`, which can't be caught.

## Step 1: config, checked once
<!-- bite: d05ce1cf-2a92-46a0-9d3e-97ed8132852a -->

Every program has been calling `getenv("SOMETHING")` wherever it needed something, since [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] made `run(getenv, stdout)` the composition root. That was right for learning. For production, three things are wrong with it:

1. **Mistakes show up late.** A missing `PAYSTACK_SECRET_KEY` is only noticed when the first customer pays.
2. **Mistakes show up one at a time.** Fix one, restart, find the next.
3. **Secrets can be printed** by any code that logs what it was given.

So each program reads all its settings once, at the top of `run`, into a typed struct, and refuses to start if anything's wrong. `internal/config/config.go`:

```go
// Package config reads and checks every setting once, when a program starts.
package config

import (
	"errors"
	"fmt"
	"log/slog"
	"net/url"
	"os"
	"strconv"
	"strings"
	"time"
)

// Reader collects every problem with the settings, so one start shows them all.
type Reader struct {
	getenv func(string) string
	errs   []error
}

func NewReader(getenv func(string) string) *Reader { return &Reader{getenv: getenv} }

func (r *Reader) fail(name, format string, args ...any) {
	r.errs = append(r.errs, fmt.Errorf("%s: "+format, append([]any{name}, args...)...))
}

// String is a required setting.
func (r *Reader) String(name string) string {
	v := strings.TrimSpace(r.getenv(name))
	if v == "" {
		r.fail(name, "is required")
	}
	return v
}

// Optional is a setting with a default.
func (r *Reader) Optional(name, def string) string {
	if v := strings.TrimSpace(r.getenv(name)); v != "" {
		return v
	}
	return def
}

// Secret reads NAME, or the file named by NAME_FILE (how Docker and most platforms hand over secrets).
func (r *Reader) Secret(name string) Secret {
	if path := r.getenv(name + "_FILE"); path != "" {
		b, err := os.ReadFile(path)
		if err != nil {
			r.fail(name+"_FILE", "can't read %s: %v", path, err)
			return ""
		}
		return Secret(strings.TrimSpace(string(b)))
	}
	v := r.getenv(name)
	if v == "" {
		r.fail(name, "is required (or set %s_FILE)", name)
	}
	return Secret(v)
}

func (r *Reader) Duration(name string, def time.Duration) time.Duration {
	v := r.getenv(name)
	if v == "" {
		return def
	}
	d, err := time.ParseDuration(v)
	if err != nil || d <= 0 {
		r.fail(name, "must be a duration like 30s or 5m, not %q", v)
	}
	return d
}

// Int, Float, URL and OneOf follow the same pattern: parse, check the range or the
// allowed values, and on any problem call r.fail with a message that says what's wanted.

// Err is every problem found, joined, or nil.
func (r *Reader) Err() error { return errors.Join(r.errs...) }

// Secret is a string that never prints itself.
type Secret string

func (s Secret) String() string               { return "[secret]" }
func (s Secret) GoString() string             { return "[secret]" }
func (s Secret) LogValue() slog.Value         { return slog.StringValue("[secret]") }
func (s Secret) MarshalText() ([]byte, error) { return []byte("[secret]"), nil }
func (s Secret) Reveal() string               { return string(s) }
```

And each program's settings, `internal/config/api.go`:

```go
// API is everything the API program needs. Built once in run, passed down; nothing else reads the environment.
type API struct {
	Env             string // development, test, production
	Addr            string
	AdminAddr       string
	GRPCAddr        string
	PublicURL       string
	DatabaseURL     Secret
	QueueRedisURL   Secret
	CacheRedisURL   Secret
	NATSURL         string
	JWTSecret       Secret
	PaystackSecret  Secret
	OTELEndpoint    string
	TraceSampling   float64
	ShutdownTimeout time.Duration
	DBMaxConns      int
}

func LoadAPI(getenv func(string) string) (API, error) {
	r := NewReader(getenv)
	c := API{
		Env:             r.OneOf("APP_ENV", "development", "development", "test", "production"),
		Addr:            r.Optional("ADDR", ":8080"),
		AdminAddr:       r.Optional("ADMIN_ADDR", ":9100"),
		GRPCAddr:        r.Optional("GRPC_ADDR", "127.0.0.1:50051"),
		PublicURL:       r.URL("PUBLIC_URL", "https", "http"),
		DatabaseURL:     r.Secret("DATABASE_URL"),
		QueueRedisURL:   r.Secret("QUEUE_REDIS_URL"),
		CacheRedisURL:   r.Secret("CACHE_REDIS_URL"),
		NATSURL:         r.Optional("NATS_URL", "nats://127.0.0.1:4222"),
		JWTSecret:       r.Secret("JWT_SECRET"),
		PaystackSecret:  r.Secret("PAYSTACK_SECRET_KEY"),
		OTELEndpoint:    r.Optional("OTEL_ENDPOINT", ""),
		TraceSampling:   r.Float("TRACE_SAMPLING", 1, 0, 1),
		ShutdownTimeout: r.Duration("SHUTDOWN_TIMEOUT", 20*time.Second),
		DBMaxConns:      r.Int("DB_MAX_CONNS", 10, 1, 100),
	}
	if c.Env == "production" {
		if len(c.JWTSecret) < 32 {
			r.fail("JWT_SECRET", "must be at least 32 characters in production")
		}
		if len(c.PublicURL) < 8 || c.PublicURL[:8] != "https://" {
			r.fail("PUBLIC_URL", "must be https:// in production")
		}
		if c.TraceSampling == 1 && getenv("TRACE_SAMPLING") == "" {
			c.TraceSampling = 0.1
		}
	}
	return c, r.Err()
}
```

(`config.Notifications` and `config.Worker` are the same shape, with their own fields.) What a start with a messy environment prints, from the test:

```text
APP_ENV: must be one of development, test, production, not "prod"
PUBLIC_URL: is not a URL
DATABASE_URL: is required (or set DATABASE_URL_FILE)
QUEUE_REDIS_URL: is required (or set QUEUE_REDIS_URL_FILE)
CACHE_REDIS_URL: is required (or set CACHE_REDIS_URL_FILE)
JWT_SECRET: is required (or set JWT_SECRET_FILE)
PAYSTACK_SECRET_KEY: is required (or set PAYSTACK_SECRET_KEY_FILE)
SHUTDOWN_TIMEOUT: must be a duration like 30s or 5m, not "20"
DB_MAX_CONNS: must be a whole number from 1 to 100, not "500"
```

## Seeing the check
<!-- bite: 89008391-666f-4700-a0ae-654ca48cedd1 -->

![An environment in production with no JWT_SECRET, an http PUBLIC_URL and DB_MAX_CONNS 500: LoadAPI finds all three problems at once, names and wants, never values, and run exits before taking a request](../../../images/nh-config-check.svg)

Nine problems, one start, in the test above. Look at what makes it work:

1. **The reader keeps going.** Each method records a problem and returns something, so `LoadAPI` reads every setting before it gives up. `errors.Join` turns the list into one error that prints as one problem per line (Go 1.20).
2. **Messages say what's wanted.** "must be a duration like 30s or 5m, not "20"" fixes itself; "invalid SHUTDOWN_TIMEOUT" sends you to the code.
3. **Production is stricter.** A short JWT secret is fine on a laptop and a disaster on the internet, so the check only bites when `APP_ENV=production`. The default trace sampling drops from 100% to 10% there too ([[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]]).
4. **`run` reads the environment, and nothing else does.** `cfg, err := config.LoadAPI(getenv)` is the first line of `run`; everything below gets values from `cfg`. Tests pass a map for `getenv`, as since [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]].

### Secrets that can't leak

`Secret` is a `string` underneath, so it costs nothing, but it has five methods that change how it behaves:

1. **`String()` and `GoString()`** make `fmt.Println(cfg.JWTSecret)`, `%v`, `%+v` and `%#v` all print `[secret]`.
2. **`LogValue()`** makes slog print `[secret]` ([[backend/frameworks/net-http/08-production/076-observability-1|Observability 1]]' trick).
3. **`MarshalText()`** makes `encoding/json` write `"[secret]"`, so even a config dumped as JSON is safe.
4. **`Reveal()`** is the only way to get the real value, and it's a word you can search the code for. `pgxpool.New(ctx, cfg.DatabaseURL.Reveal())` is honest about what it's doing.

So the API can log its whole config at start-up, which is wonderful when something's misconfigured:

```go
logger.Info("starting", "config", cfg)
```

```json
{"msg":"starting","config":{"Env":"production","Addr":":8080","AdminAddr":":9100","GRPCAddr":"127.0.0.1:50051","PublicURL":"https://api.mamaput.example","DatabaseURL":"[secret]","QueueRedisURL":"[secret]","CacheRedisURL":"[secret]","NATSURL":"nats://127.0.0.1:4222","JWTSecret":"[secret]","PaystackSecret":"[secret]","OTELEndpoint":"","TraceSampling":0.1,"ShutdownTimeout":20000000000,"DBMaxConns":10}}
```

(Database URLs are secrets because they contain the password.)

### `_FILE`: secrets as files

Environment variables are easy to leak: `docker inspect` shows them, crash reports copy them, child processes inherit them. Docker Compose, Kubernetes and most hosting platforms can instead put each secret in a **file** that only the container can read, usually under `/run/secrets/`. `Secret("JWT_SECRET")` reads `JWT_SECRET_FILE` first, if it's set, so the same program works both ways: a plain variable on your laptop, a file in production. (Official images like Postgres follow the same `_FILE` convention, which is where it comes from.)

## Step 2: health checks
<!-- bite: fe6da00c-06b7-4205-af74-0f8d0c5869cb -->

Machines will ask our programs two different questions, and they need two different answers. `internal/health/health.go`:

```go
// Package health answers "are you alive?" and "can you take work?", and stops a program politely.
package health

// Check is one thing a program needs in order to take work, like its database.
type Check func(ctx context.Context) error

// Handler serves GET /livez (the process is running) and GET /readyz (it can take work right now).
func Handler(ready *atomic.Bool, checks map[string]Check) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /livez", func(w http.ResponseWriter, r *http.Request) {
		w.Write([]byte("ok\n"))
	})
	mux.HandleFunc("GET /readyz", func(w http.ResponseWriter, r *http.Request) {
		if !ready.Load() {
			writeStatus(w, http.StatusServiceUnavailable, map[string]string{"status": "stopping"})
			return
		}
		ctx, cancel := context.WithTimeout(r.Context(), time.Second)
		defer cancel()
		var (
			mu     sync.Mutex
			wg     sync.WaitGroup
			failed = map[string]string{}
		)
		for name, check := range checks {
			wg.Add(1)
			go func() {
				defer wg.Done()
				if err := check(ctx); err != nil {
					mu.Lock()
					failed[name] = "unavailable" // the detail goes to the log, not to whoever asked
					mu.Unlock()
				}
			}()
		}
		wg.Wait()
		if len(failed) > 0 {
			writeStatus(w, http.StatusServiceUnavailable, failed)
			return
		}
		writeStatus(w, http.StatusOK, map[string]string{"status": "ready"})
	})
	return mux
}

func writeStatus(w http.ResponseWriter, code int, body any) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(code)
	json.NewEncoder(w).Encode(body)
}
```

1. **`/livez` checks nothing but itself.** If the process can answer HTTP at all, it's alive. If it can't, Docker should restart it. It must **never** check the database: if Postgres is down for a minute, restarting every API container would only add to the trouble, and they'd all come back to the same down database.
2. **`/readyz` checks what's needed to do the job**: for the API, a Postgres `pool.Ping`, a Redis `PING` on the queue Redis, and NATS's `nc.Status() == nats.CONNECTED`. A proxy or orchestrator asks it to decide **where to send work**, not whether to restart. (Not the cache Redis: [[backend/frameworks/net-http/05-what-real-products-need/045-caching-1|Caching with Redis 1]] made the API work without it, so it isn't needed to be ready.)
3. **The checks run at the same time**, each with the same 1-second budget, so `/readyz` answers in at most about a second even if every dependency hangs.
4. **It says which check failed, but not how.** From the test, with NATS down: `503 {"nats":"unavailable"}`. The error itself goes to the log; the health endpoint might be asked by things we don't fully control.
5. **`ready` is an `atomic.Bool`**, which step 3 flips to `false` the moment shutdown begins, before anything else stops.
6. **Both live on the admin port** ([[backend/frameworks/net-http/08-production/077-observability-2|Observability 2]]' `:9100`), beside `/metrics`, never on the public one.

## Seeing the two answers
<!-- bite: 007ea34e-d034-40af-bb9c-23a5cbf3d318 -->

![Liveness stays 200 whatever the dependencies do; readiness is 503 when Postgres, the queue Redis or NATS is down, or while shutting down, and stays 200 when only the cache Redis is down](../../../images/nh-health.svg)

### A health check with no tools

Docker can run a command inside a container to check its health. The usual command is `curl http://localhost:9100/livez`. But [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]' image has **no curl, no shell, nothing**: just our program. So the program checks itself. At the very top of each `main`:

```go
func main() {
	if len(os.Args) > 1 && os.Args[1] == "healthcheck" {
		os.Exit(healthcheck(os.Getenv("ADMIN_ADDR")))
	}
	// ... the normal start
}

// healthcheck asks this program's own admin server whether it's alive. Docker runs it inside the container.
func healthcheck(addr string) int {
	if addr == "" {
		addr = ":9100"
	}
	_, port, _ := net.SplitHostPort(addr)
	c := http.Client{Timeout: 2 * time.Second}
	res, err := c.Get("http://127.0.0.1:" + port + "/livez")
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		return 1
	}
	res.Body.Close()
	if res.StatusCode != http.StatusOK {
		return 1
	}
	return 0
}
```

`/app healthcheck` starts a second copy of the same binary, which makes one HTTP request to the first and exits 0 (healthy) or 1 (not). The Go standard library has an HTTP client built in, so this costs a few lines and no extra file in the image.

## Step 3: stopping politely
<!-- bite: 5faf07f8-b59d-4604-bf4f-29de1b1d3a66 -->

When Docker stops a container (every deploy, every restart), it sends **`SIGTERM`**, waits a grace period, then sends **`SIGKILL`**, which ends the process instantly, mid-request. Our job is to finish properly inside the grace period.

First, `main` turns the signal into a cancelled context:

```go
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()
if err := run(ctx, os.Getenv, os.Stdout); err != nil {
	fmt.Fprintln(os.Stderr, err)
	os.Exit(1)
}
```

`signal.NotifyContext` gives a context that's cancelled when the program gets `SIGTERM` (from Docker) or `os.Interrupt` (Ctrl+C in your terminal). That context has been the `ctx` passed to `run` since [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]], so every goroutine already watching `ctx.Done()` ([[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' event listener, [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' relay and consumer) starts stopping by itself.

Then the order matters. `health.Serve` runs the servers and stops them in the right order:

```go
// Server is an HTTP server and the listener it serves on.
type Server struct {
	Name string
	HTTP *http.Server
	Lis  net.Listener
}

type Options struct {
	Public     []Server // stopped first
	Admin      Server   // health and metrics: stopped last
	Ready      *atomic.Bool
	DrainDelay time.Duration // how long "not ready" is shown before we stop taking requests
	Timeout    time.Duration // how long running requests get to finish
	Stop       []func(ctx context.Context) error // other things to stop: gRPC, consumers, the tracer
}

// Serve runs every server until ctx is cancelled (or one fails), then stops them politely, in order.
func Serve(ctx context.Context, log *slog.Logger, o Options) error {
	g, gctx := errgroup.WithContext(ctx)
	for _, s := range append([]Server{o.Admin}, o.Public...) {
		g.Go(func() error {
			log.Info("listening", "server", s.Name, "addr", s.Lis.Addr().String())
			if err := s.HTTP.Serve(s.Lis); !errors.Is(err, http.ErrServerClosed) {
				return err
			}
			return nil
		})
	}
	o.Ready.Store(true)

	g.Go(func() error {
		<-gctx.Done()
		log.Info("stopping: no longer ready")
		o.Ready.Store(false)
		time.Sleep(o.DrainDelay) // load balancers see /readyz fail and send new requests elsewhere

		sctx, cancel := context.WithTimeout(context.WithoutCancel(ctx), o.Timeout)
		defer cancel()
		var errs []error
		for _, s := range o.Public {
			if err := s.HTTP.Shutdown(sctx); err != nil {
				errs = append(errs, err) // the timeout passed with requests still running
				s.HTTP.Close()
			}
		}
		for _, stop := range o.Stop {
			errs = append(errs, stop(sctx))
		}
		errs = append(errs, o.Admin.HTTP.Shutdown(sctx))
		log.Info("stopped")
		return errors.Join(errs...)
	})
	return g.Wait()
}
```

Step by step, when `SIGTERM` arrives:

1. **Stop being ready.** `/readyz` starts answering 503 `stopping`. Nothing else changes yet: we're still serving.
2. **Wait a moment (`DrainDelay`, 5 seconds in production).** The proxy in front is still sending us requests; it only stops when it notices. That takes a health-check interval or a failed request. Shutting the listener at once would turn those requests into connection errors. So we keep answering normally for a few seconds while traffic moves away.
3. **`Shutdown` the public servers.** `http.Server.Shutdown` closes the listener (no new connections), closes idle connections, and **waits for running requests to finish**, up to the context's deadline. If the deadline passes first, `Close` cuts the rest off.
4. **Stop everything else**, in the order given: [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]' gRPC server, [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' consumer, [[backend/frameworks/net-http/05-what-real-products-need/040-background-jobs-1|Background Jobs and Queues 1]]' asynq worker, the tracer's last batch ([[backend/frameworks/net-http/08-production/078-observability-3|Observability 3]]).
5. **Stop the admin server last**, so health checks and metrics keep answering until the very end.

## Seeing a polite shutdown
<!-- bite: 63b0bd54-feaf-44f0-bc50-1cf39eb4f51c -->

![A polite shutdown: SIGTERM flips readiness to 503; 5 s of still answering while the proxy moves traffic; Shutdown the public servers with hub.CloseAll ending the streams; then gRPC, consumers and the tracer's last batch; the admin server last. Our deadline is 20 s, inside Compose's 30 s grace; Docker's default 10 s would be too short](../../../images/nh-shutdown.svg)

From the test, with a 200 ms drain and a 2-second timeout:

```text
readyz: 503 Service Unavailable {"nats":"unavailable"}
during drain readyz: 503 Service Unavailable {"status":"stopping"}
slow request during drain: 200 OK done
stream ended after 250ms
Serve returned <nil> after 470ms
after: dial tcp 127.0.0.1:38125: connect: connection refused
```

A request that arrived during the drain was answered normally. Then nothing new was accepted.

Some Go details hold this together:

1. **`errgroup.WithContext`** (from `golang.org/x/sync`) runs each server in its own goroutine. If any of them fails (say the port is taken), `gctx` is cancelled, which starts the same orderly stop, and `g.Wait()` returns the first error. One goroutine per server, and they all live or die together.
2. **`http.ErrServerClosed`** is what `Serve` returns after a `Shutdown`: the normal ending, not an error.
3. **`context.WithoutCancel(ctx)`** for the shutdown deadline: `ctx` is already cancelled (that's why we're stopping), so a timeout made from it would be over before it began. [[backend/frameworks/net-http/04-who-can-do-what/033-idempotency-1|Idempotency 1]]' trick again.
4. **The listeners are made in `run`** with `net.Listen` and passed in. That's what lets a test use `127.0.0.1:0` (any free port) and find out which port it got.

### Streams, which never finish

`Shutdown` waits for running requests, and [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' kitchen streams never finish by themselves. They'd hold the shutdown for the whole timeout, then be cut off. The standard library has a hook for exactly this. In `run`:

```go
publicSrv := &http.Server{Handler: handler /* ... Your First Server's timeouts */}
publicSrv.RegisterOnShutdown(hub.CloseAll)
```

`RegisterOnShutdown` runs a function the moment `Shutdown` begins. `hub.CloseAll` (a few lines added to [[backend/frameworks/net-http/05-what-real-products-need/049-real-time-1|Real-time Updates 1]]' hub: lock, close every listener's channel, empty the map) ends every stream at once. Each stream's handler sees its channel closed and returns, the request finishes, and `Shutdown` stops waiting for it. The screens' `EventSource` reconnects in 3 seconds, to a server that's still running. In the test, the stream ended 250 ms after the signal: the drain delay, plus a moment.

### gRPC, which waits too

`GracefulStop` on the gRPC server waits for every call, including [[backend/frameworks/net-http/06-other-ways-to-talk/056-grpc-2|gRPC 2]]' `WatchPortions` streams, with no timeout of its own. So it goes in `Stop` with one:

```go
func stopGRPC(srv *grpc.Server) func(context.Context) error {
	return func(ctx context.Context) error {
		done := make(chan struct{})
		go func() { srv.GracefulStop(); close(done) }()
		select {
		case <-done:
			return nil
		case <-ctx.Done():
			srv.Stop() // out of time: end the rest now
			return ctx.Err()
		}
	}
}
```

Polite while there's time, firm when there isn't.

### The grace period

Docker's default grace period is **10 seconds**. Our stop takes up to 5 seconds of drain plus up to 20 of shutdown timeout. So each Go service in Compose gets `stop_grace_period: 30s`, a little more than we need. If the grace period is shorter than the shutdown, `SIGKILL` arrives in the middle of it and all this care is wasted.

The worker and notifications use the same `health.Serve` (they have only the admin server, plus their consumers and relay in `Stop`), and the same grace period. A message being handled when notifications stops is either finished and acked during the drain, or left un-acked and redelivered to another copy after [[backend/frameworks/net-http/07-more-than-one-service/064-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]' ack wait. Either way, nothing is lost.

## The Go in this lesson
<!-- bite: f0baaf4a-9bc8-4dc3-aed4-4ff5967b9c09 -->

1. **`errors.Join`**: many errors in, one error out that prints one problem per line. The `Reader` collects them all before `LoadAPI` gives up.
2. **`Secret`'s five methods**: `String`/`GoString` (fmt), `LogValue` (slog), `MarshalText` (JSON) all print `[secret]`; `Reveal()` is the one honest way back to the value.
3. **`os.ReadFile` for `_FILE` secrets**: Docker hands secrets over as files under `/run/secrets/`; the reader checks the `NAME_FILE` variable first.
4. **Concurrent health checks with `sync.WaitGroup` + `sync.Mutex`**: each check in its own goroutine under one 1-second context, so `/readyz` answers in about a second however many dependencies hang.
5. **`signal.NotifyContext`**: SIGTERM and Ctrl+C become a cancelled context that every goroutine already watching `ctx.Done()` obeys.
6. **`errgroup.WithContext`**: one goroutine per server, all living and dying together; the first failure cancels the rest.
7. **`context.WithoutCancel` + `WithTimeout`**: a fresh deadline for stopping, made from a context that is already cancelled.
8. **`RegisterOnShutdown`**: a hook that runs the moment `Shutdown` begins — where `hub.CloseAll` ends the streams that would otherwise hold the shutdown hostage.
9. **`atomic.Bool` for readiness**: one goroutine flips it, the health handler reads it, no lock needed.

## Your project so far
<!-- bite: ad3928e3-1341-4f58-b349-f02f6c274357 -->

```text
mama-put/
├── internal/
│   ├── config/
│   │   ├── config.go            ← NEW: Reader (collects every problem), Secret
│   │   └── api.go               ← NEW: LoadAPI (plus Worker, Notifications)
│   └── health/
│       ├── health.go            ← NEW: /livez, /readyz, Serve (the polite stop)
│       └── health_test.go       ← NEW: drain, streams ending, ordered stop
└── cmd/ (api, worker, notifications, gateway)
                               ← run starts with Load…, healthcheck subcommand in main
```

Only the new and changed files are shown. The database roles and the images are [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]]; the one-command system is [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]].

## Common mistakes
<!-- bite: a75fa4ee-467a-406c-8013-e9f6d492a584 -->

1. **`getenv` scattered through the code.** Mistakes show up late, one at a time, on the first request. Read once, in `run`, into a typed struct that refuses to start.
2. **Logging a config with plain string fields.** Passwords end up in the logs. A `Secret` type that prints `[secret]` through every interface makes it impossible.
3. **Liveness checking the database.** Postgres blips restart every container into the same outage. `/livez` checks only itself; dependencies belong to readiness.
4. **Stopping in the wrong order.** `Shutdown` before flipping readiness drops the requests the proxy still sends you; admin server first blinds every health check. Ready off, drain, public, the rest, admin last.
5. **A grace period shorter than your shutdown.** Docker's default 10 s kills a 20 s polite stop mid-flight. `stop_grace_period` must be the larger number.

## Check your understanding
<!-- bite: d966056b-1b68-42b5-946b-b80117794f4c -->

Try each one before you open the answer.

1. <!-- q: mcq id="a9615232" -->
   A start with a messy environment prints nine problems at once, not one. What makes that possible?

   - [ ] `LoadAPI` retries each setting until it works
   - [x] The `Reader` records every problem and keeps reading; `errors.Join` prints them all when `run` gives up
   - [ ] The test prints them from the logs afterwards
   - [ ] Each setting is checked in its own goroutine

   <details><summary>Answer</summary>

   Each `Reader` method records a problem with `fail` and returns something usable, so `LoadAPI` reads every setting before returning `r.Err()`. Fix-one-restart-find-the-next becomes fix-them-all-at-once.

   </details>

2. <!-- q: open id="3f0e3435" -->
   The API logs its whole config at start-up, database URLs and JWT secret included, and the log line shows `[secret]` everywhere. Name the three interfaces `Secret` implements to make `fmt`, `slog` and `encoding/json` all safe, and the one method that gives the value back.

   <details><summary>Answer</summary>

   `String()`/`GoString()` for `fmt`, `LogValue() slog.Value` for slog, and `MarshalText()` for JSON — all returning `[secret]`. `Reveal()` is the only way back to the real value, and grep finds every place it's used.

   </details>

3. <!-- q: mcq id="e687a853" -->
   Postgres goes down for a minute. What do `/livez` and `/readyz` on the admin port answer, and what should Docker/the proxy do with each?

   - [ ] Both 503; restart the container
   - [x] `/livez` 200 (restart nothing), `/readyz` 503 `{"postgres":"unavailable"}` (send it no traffic)
   - [ ] Both 200; keep serving, the cache will cover it
   - [ ] `/livez` 503, `/readyz` 200

   <details><summary>Answer</summary>

   Liveness checks only the process, so it stays 200 and nothing restarts into the same down database. Readiness names the failed check (`postgres`) without its error detail, and the proxy stops routing work there until it passes again.

   </details>

4. <!-- q: open id="0013cc94" -->
   `SIGTERM` arrives with orders in flight and kitchen screens streaming. Walk the shutdown order, and say why readiness flips *before* the drain, and the admin server stops *last*.

   <details><summary>Answer</summary>

   Flip `ready` to false (so `/readyz` answers 503 `stopping`), wait the drain delay while still answering (the proxy needs a moment to notice), `Shutdown` the public servers — `hub.CloseAll` via `RegisterOnShutdown` ends the streams so `Shutdown` doesn't wait on them forever — then stop gRPC, consumers and the tracer inside the deadline, and the admin server last, so health checks and metrics keep answering until the very end.

   </details>

5. <!-- q: mcq id="f61b4a81" -->
   Mama Put's polite stop takes up to 5 s of drain plus a 20 s shutdown timeout. Docker's default grace period is 10 s. What happens on a plain `docker stop`, and what's the fix?

   - [ ] Nothing: Docker waits for the process
   - [x] `SIGKILL` arrives mid-shutdown and in-flight requests are cut off; set `stop_grace_period: 30s` in Compose
   - [ ] The drain delay is skipped automatically
   - [ ] The container restarts instead

   <details><summary>Answer</summary>

   After the grace period Docker sends `SIGKILL`, which cannot be caught, in the middle of the drain. The grace period must be the larger number: 30 s in Compose, a little more than the 5 + 20 the stop can take.

   </details>

## Practice
<!-- bite: 254ee131-4057-49ab-8ca5-b4b2f14064f6 -->

1. Write `internal/config`: the `Reader` (`String`, `Optional`, `Secret` with `_FILE`, `Duration`, `Int`, `Float`, `URL`, `OneOf`, `Err` joining everything) and `LoadAPI` with its production checks. Test it with a map for `getenv` and a messy environment.
2. Write `internal/health`: `/livez`, `/readyz` with concurrent checks under one context, and the `healthcheck` subcommand in each `main`.
3. Write `health.Serve` with the ordered stop, `hub.CloseAll` registered on the public server, and the test from step 3 (a slow request finishing during the drain, a stream ending on signal, the port refusing after).

**Done when** a start with nine things wrong prints all nine and exits non-zero before taking a request; no log line ever contains a secret value; with Postgres stopped, `/livez` is 200 and `/readyz` is 503 naming `postgres`; and `SIGTERM` during a slow request and a live stream stops the process cleanly inside the deadline, with the slow request answered.

## Before moving on
<!-- bite: e6254735-3424-4548-93ce-24695bd0747e -->

Settings are checked when a program starts, secrets can't leak through a log line, machines can ask "alive?" and "ready?" separately, and deploys stop politely. But the programs still connect to Postgres as the user that owns everything — one missed SQL injection away from `DROP TABLE orders` — and they still run from `go run` in four terminals.

**Next:** [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2: Least Power and the Dockerfile]]. A database user that can change rows but never drop tables, migrations as their own step, and a small, safe image with nothing in it but the program.

## Related
<!-- bite: 1d809cdc-719e-4b7d-9cd5-9d9f15802119 -->

- [[backend/frameworks/net-http/08-production/078-observability-3|Previous: Observability 3]]
- [[backend/frameworks/express/08-production/085-production-config-and-docker-1|The same lesson in Express]] — a zod schema and `process.exit(1)` where Go has a collecting `Reader`
- [[backend/frameworks/net-http/02-the-core-backend/006-wiring-dependencies|Wiring Dependencies]] — the composition root this lesson's config reading completes

## About this lesson
<!-- bite: 7902ca78-cc1c-428d-91e0-921885981982 -->

- **Not run yet:** brought to the standard on 2026-12-12, code unchanged; not re-run. Live checks are in `~/.cache/mama-put-build/LIVE-RUNS-TODO.md`.
- **Level:** Advanced. Lesson 86, part 1 of 3 on production config and Docker, in [[backend/frameworks/net-http/index|net/http]]. Covers reading every setting once into a typed config with every problem reported at once (`errors.Join`), `Secret` types that can't leak through fmt, slog or JSON (and `_FILE` secrets), `/livez` and `/readyz` on the admin port with concurrent checks, a self-healthcheck for tool-less images, and a polite ordered shutdown (`signal.NotifyContext`, drain, `Shutdown`, `RegisterOnShutdown` for streams, a deadline for gRPC, the admin server last). Written for Go 1.24 or later and Docker Compose v2.
- **History:** part 1 of the old lesson *Production Config and Docker*, split on 2026-12-10; brought to the standard on 2026-12-12. Parts 2 and 3: [[backend/frameworks/net-http/08-production/087-production-config-and-docker-2|Production Config and Docker 2]] and [[backend/frameworks/net-http/08-production/088-production-config-and-docker-3|Production Config and Docker 3]].
