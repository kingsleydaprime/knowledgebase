---
id: 2db551d6-4ef3-4579-927b-3495d56456b9
---

# Security 1: Headers, CORS and Rate Limits

**Web security, for an API, means assuming every request might come from someone trying to cause harm, and making each kind of harm either impossible or expensive.** Lessons 6, 8, 12 and 13 already closed the big ones: bad input, SQL injection, stolen passwords and reading other people's data. This lesson closes the rest of the common list: the headers browsers use to protect people, CORS, password guessing, trusting the wrong IP address, and files uploaded by strangers. In Axum, most of these are Tower layers from `tower-http`, plus two small pieces of our own.

## Before you start
<!-- bite: bf2427bb-655e-47f6-ae53-52b213f0bd7a -->

You should have:

1. Finished [[backend/frameworks/axum/04-who-can-do-what/032-authorization-1|lesson 13]], so roles and ownership are enforced and `cargo test` passes.
2. Read [[backend/08-cross-cutting/05-security-headers-and-cors-1/index|Security Headers and CORS]] and [[backend/03-api-engineering/06-rate-limiting-1/index|Rate Limiting]] if you want the ideas first. Not required.

After this lesson you will be able to:

1. Send the security headers every API response should carry, and a looser set for the one page that needs it.
2. Configure CORS, and say what it does and doesn't protect.
3. Rate-limit the routes that check passwords, with a token bucket per client.
4. Find a client's real address, without trusting what the client says.
5. Accept file uploads safely: size, real type, name and folder.

## What to install
<!-- bite: a8cca210-da4d-47d7-a501-be5ff83f3980 -->

```bash
cargo add tower-http --features timeout,catch-panic,trace,request-id,set-header,cors,fs
cargo add axum --features macros,multipart
```

Three new tower-http features: `set-header` (add headers to every response), `cors`, and `fs` (serve files from a folder). Axum's `multipart` reads the form format browsers and phones use to send files.

## Where we stopped
<!-- bite: 2ac7bcaf-5aae-4eca-b03e-684ef934565b -->

Four holes, each one used on real APIs every day:

1. **Nothing stops someone trying a million passwords.** Lesson 12 made each guess slow, but slow times a million is still doable, and every guess costs us 19 MiB of memory.
2. **Responses don't carry the headers** that tell a browser not to guess file types, not to show our pages inside someone else's, and to use HTTPS.
3. **Any website can try to call us** from a visitor's browser. Today the browser blocks it, by accident, because we never said who's allowed. When the phone team builds a web app, we'll need to say.
4. **The kitchen wants photos of each dish.** That means accepting files from people, and files are where attacks like to hide.

## Think of it like this
<!-- bite: 19024816-8b44-4972-bd1c-e44d72e8817f -->

Mama's stall now has a few rules that have nothing to do with food.

A sign on the counter says "no photos of the kitchen, no reselling our food under another name" (security headers: what browsers may do with our answers). A list at the gate says which delivery companies may collect on customers' behalf (CORS). Anyone who asks for the till's combination more than ten times in a minute is told to come back later (rate limiting). And when someone hands Mama a "photo of their dish", she looks at what it actually is before pinning it on the wall (upload checks).

**Where the picture stops working.** Mama's list at the gate protects *her*. CORS doesn't protect us at all: it protects visitors, from other websites using their browsers. Someone with `curl` ignores CORS completely, so it's never a replacement for logging in.

## Terms used in this lesson
<!-- bite: e306d650-30af-4f29-bf2b-34b07b9ed6d7 -->

1. **Security headers**: These are response headers that tell the browser how to treat what we send: what it may run, whether it may be framed, whether to guess types.
2. **Origin**: This is the scheme, host and port of a web page: `https://app.mamaput.example`. Browsers keep pages from different origins apart.
3. **CORS**: This stands for **Cross-Origin Resource Sharing**. It's how a server tells browsers which other origins' pages may read its responses.
4. **Preflight**: This is the `OPTIONS` request a browser sends first, asking "may I?", before a cross-origin request that isn't a simple `GET`.
5. **Rate limiting**: This is capping how many requests one client may make in a period.
6. **Token bucket**: This is a rate-limiting method: each client has a bucket of tokens that refills at a steady rate; each request takes one; an empty bucket means wait.
7. **Reverse proxy**: This is a server in front of ours (nginx, Caddy, a cloud load balancer) that receives requests and passes them on. To us, every request then seems to come from the proxy.
8. **Magic bytes**: These are the first few bytes of a file, which say what kind of file it really is, whatever its name says.

## Step 1: security headers
<!-- bite: c3baf3e3-cf4c-4204-a21b-455fe5f1ccf8 -->

An API sends JSON, never web pages. That makes the strictest browser settings free: we lose nothing by forbidding everything. `src/http/security.rs`:

```rust
type SetHeader = SetResponseHeaderLayer<HeaderValue>;

fn set(name: HeaderName, value: &'static str) -> SetHeader {
    SetResponseHeaderLayer::if_not_present(name, HeaderValue::from_static(value))
}

/// For every response. An API sends JSON, never pages, so the strictest settings cost nothing.
pub fn security_headers(router: Router) -> Router {
    router
        // Don't guess a file's type from its contents: a "photo" that's really HTML stays a photo.
        .layer(set(header::X_CONTENT_TYPE_OPTIONS, "nosniff"))
        // Never show our responses inside someone else's page.
        .layer(set(header::X_FRAME_OPTIONS, "DENY"))
        // Load nothing, run nothing, and don't be framed. Pages that need more set their own first.
        .layer(set(header::CONTENT_SECURITY_POLICY, "default-src 'none'; frame-ancestors 'none'"))
        // Don't tell other sites which of our URLs a visitor came from.
        .layer(set(header::REFERRER_POLICY, "no-referrer"))
        // Only ever talk to us over HTTPS, for a year. Browsers ignore it on plain HTTP.
        .layer(set(header::STRICT_TRANSPORT_SECURITY, "max-age=31536000; includeSubDomains"))
}
```

1. **`X-Content-Type-Options: nosniff`** stops the browser "helpfully" deciding that a file we called `image/png` is really HTML and running it. That matters most for uploads (step 5).
2. **`X-Frame-Options: DENY`**, and **`frame-ancestors 'none'`** in the CSP, stop another site showing our pages in an invisible frame and tricking people into clicking (**clickjacking**).
3. **`Content-Security-Policy: default-src 'none'`** says "this response may load and run nothing". If a bug ever let someone's text into a response as HTML, there's nothing it could do.
4. **`Strict-Transport-Security`** (HSTS) tells the browser: for a year, never use plain HTTP to reach this site, even if a link says `http://`. It closes the gap where an attacker on café Wi-Fi intercepts the first, unencrypted request.
5. **`if_not_present`**: a response that already set its own header keeps it. That's how the docs page gets a looser policy.

`app` ends with `http::security_headers(app)`, so they wrap everything, errors included.

### The docs page

`/v2/docs` is the one real web page we serve, and it runs Scalar's script from a CDN. `default-src 'none'` would break it. So that route sets its own policy first:

```rust
/// The docs page is the one real web page we serve. It runs Scalar's script from a CDN.
pub fn docs_headers() -> SetHeader {
    SetResponseHeaderLayer::overriding(
        header::CONTENT_SECURITY_POLICY,
        HeaderValue::from_static(
            "default-src 'none'; script-src https://cdn.jsdelivr.net; style-src 'unsafe-inline' https://cdn.jsdelivr.net \
             https://fonts.scalar.com; font-src https://fonts.scalar.com https://cdn.jsdelivr.net data:; \
             img-src 'self' data: https:; connect-src 'self'; frame-ancestors 'none'",
        ),
    )
}
```

applied to that router alone:

```rust
        .merge(Router::from(Scalar::with_url("/v2/docs", docs::ApiDoc::openapi())).layer(http::docs_headers()))
```

Scripts only from `cdn.jsdelivr.net`, requests only back to us. If the page looks broken in a browser, open its console: a CSP refusal says exactly which source it blocked, and you add that one.

One honest worry about this page: the HTML utoipa-scalar writes loads `https://cdn.jsdelivr.net/npm/@scalar/api-reference`, with **no version** in the URL. Whatever that package publishes next runs on our docs page. That's a **supply-chain** risk: our safety depends on someone else's account staying secure. For an internal docs page it's a fair trade; for anything handling secrets, pin the version and add a hash (`integrity="sha384-..."`, called Subresource Integrity), or serve the script yourself (practice 5).

## Step 2: CORS, and what it isn't
<!-- bite: b5be1a43-1728-4727-9028-642053b42b51 -->

A browser keeps pages from different origins apart. A page on `https://evil.example` can *send* a request to our API, but by default the browser won't let it *read* the answer. **CORS** is how we tell the browser which origins may read.

That's all it is. It protects *visitors*: it stops a page they're visiting from using their browser, and whatever it's logged into, against us. It doesn't protect *us*: `curl`, a Python script, or any server ignores CORS completely. Our protection is the login and the policy, not this.

```rust
/// Which websites' pages may call us from a browser, and with what.
pub fn cors(config: &HttpConfig) -> CorsLayer {
    CorsLayer::new()
        .allow_origin(AllowOrigin::list(config.allowed_origins.clone()))
        .allow_methods([Method::GET, Method::POST, Method::PATCH, Method::DELETE])
        .allow_headers([header::AUTHORIZATION, header::CONTENT_TYPE, HeaderName::from_static("idempotency-key")])
        .expose_headers([header::LOCATION, HeaderName::from_static("x-request-id"), header::RETRY_AFTER])
        .max_age(std::time::Duration::from_secs(3600))
}
```

1. **`allow_origin(AllowOrigin::list(...))`**: exactly the web apps we run, from `ALLOWED_ORIGINS`. Never `*` together with credentials, and never "echo back whatever origin asked", which is `*` with extra steps.
2. **`allow_headers`**: the request headers a page may send, including `Authorization` for the token and lesson 15's `Idempotency-Key`.
3. **`expose_headers`**: response headers a page may *read*. By default a page can only see a few, so `Location`, our request id and `Retry-After` must be listed.
4. **`max_age(1 hour)`**: the browser may remember a preflight's answer, instead of asking before every request.

The settings come from the environment, in a small config struct carried in `AppState` as `http`:

```rust
/// Settings for the HTTP edge, read once in `main`.
#[derive(Clone, Debug, Default)]
pub struct HttpConfig {
    /// Websites whose pages may call the API from a browser: `https://app.mamaput.example`.
    pub allowed_origins: Vec<HeaderValue>,
    /// True when a proxy we run sits in front, so X-Forwarded-For can be trusted.
    pub behind_proxy: bool,
}
```

`HttpConfig::from_env` reads `ALLOWED_ORIGINS` (comma-separated) and `BEHIND_PROXY`. For the phone team's web app on their laptops, `.env` gets `ALLOWED_ORIGINS=http://localhost:5173`.

The CORS layer goes early in `app`'s `ServiceBuilder`, right after the request id:

```rust
        .layer(PropagateRequestIdLayer::x_request_id())
        // Before anything can refuse: a browser's preflight `OPTIONS` must get its answer.
        .layer(http::cors(&state.http))
```

A preflight carries no token. If CORS sat inside the login check, the preflight would get a 401, and the browser would never send the real request.

From a run:

```text
$ preflight from the app (origin: http://localhost:5173)
HTTP/1.1 200 OK
access-control-allow-methods: GET,POST,PATCH,DELETE
access-control-allow-headers: authorization,content-type,idempotency-key
access-control-max-age: 3600
access-control-allow-origin: http://localhost:5173

$ preflight from evil.example
HTTP/1.1 200 OK
access-control-allow-methods: GET,POST,PATCH,DELETE
access-control-allow-headers: authorization,content-type,idempotency-key
access-control-max-age: 3600
```

The second is the "no": there's no `access-control-allow-origin`, so the browser refuses to let evil.example's page send the request or read the answer.

## Step 3: rate limiting the password routes
<!-- bite: 943d6117-1545-41ad-a522-ac5370c68130 -->

Each password guess costs an attacker one request, and costs us 19 MiB and tens of milliseconds. So the routes that check a password or a token get a limit: per address, ten at once, then one every six seconds. Plenty for a person who mistyped; useless for a program trying a list of a million passwords.

A **token bucket** in `src/http/rate_limit.rs`:

```rust
#[derive(Clone)]
pub struct RateLimiter {
    behind_proxy: bool,
    burst: f64,
    per: Duration,
    buckets: Arc<Mutex<HashMap<IpAddr, Bucket>>>,
}

struct Bucket {
    tokens: f64,
    updated: Instant,
}
```

```rust
    /// Takes a token for `ip`. `Err` says how long until the next one.
    pub fn check(&self, ip: IpAddr, now: Instant) -> Result<(), Duration> {
        let mut buckets = self.buckets.lock().unwrap();
        if buckets.len() > 10_000 {
            // Forget addresses whose buckets have refilled, so the map can't grow without end.
            let (burst, per) = (self.burst, self.per);
            buckets.retain(|_, b| b.tokens + now.duration_since(b.updated).as_secs_f64() / per.as_secs_f64() < burst);
        }
        let bucket = buckets.entry(ip).or_insert(Bucket { tokens: self.burst, updated: now });
        let refilled = now.duration_since(bucket.updated).as_secs_f64() / self.per.as_secs_f64();
        bucket.tokens = (bucket.tokens + refilled).min(self.burst);
        bucket.updated = now;
        if bucket.tokens >= 1.0 {
            bucket.tokens -= 1.0;
            Ok(())
        } else {
            Err(self.per.mul_f64(1.0 - bucket.tokens))
        }
    }
```

1. **Each address starts with a full bucket** of `burst` tokens. Each request takes one.
2. **Refilling is worked out, not timed.** There's no background task adding tokens. Each time an address is seen, the bucket is topped up by "time since last seen ÷ `per`", up to `burst`. One subtraction per request.
3. **`buckets.entry(ip).or_insert(...)`**: the bucket for this address, made full if it's new.
4. **The map can't grow forever.** Every new address adds an entry; an attacker with many addresses could fill memory. Past 10,000 entries, buckets that have refilled are dropped: a full bucket and no bucket mean the same thing.
5. **It takes `now` as an argument**, the clock idea from lesson 5 again, so the test can step time forward without waiting.
6. **`std::sync::Mutex` is right**: the lock is held for a few arithmetic steps and never across an `.await` (lesson 2).

The middleware:

```rust
/// Middleware: 429 Too Many Requests, with `Retry-After`, once an address runs out.
pub async fn rate_limit(State(limiter): State<RateLimiter>, req: Request, next: Next) -> Response {
    let ClientIp(ip) = ClientIp::of(req.headers(), req.extensions(), limiter.behind_proxy);
    match limiter.check(ip, Instant::now()) {
        Ok(()) => next.run(req).await,
        Err(wait) => {
            let seconds = wait.as_secs() + 1;
            tracing::warn!(%ip, path = req.uri().path(), "rate limited");
            let mut response = ApiError::new(
                StatusCode::TOO_MANY_REQUESTS,
                "rate-limited",
                "Too many requests",
                format!("Slow down. Try again in {seconds} seconds."),
            )
            .into_response();
            response.headers_mut().insert(header::RETRY_AFTER, HeaderValue::from(seconds));
            response
        }
    }
}
```

`Retry-After` tells a well-behaved client exactly when to try again. lesson 7's `write_problems` keeps headers set further in, so it survives the problem being written.

The auth router puts it on the three routes that check something guessable:

```rust
/// `limiter` guards the routes that check a password or a token, so nobody can try millions.
pub fn router<S>(limiter: RateLimiter) -> Router<S>
where
    S: Clone + Send + Sync + 'static,
    AuthService: FromRef<S>,
    Keys: FromRef<S>,
{
    let guessable = Router::new()
        .route("/auth/signup", post(sign_up))
        .route("/auth/login", post(log_in))
        .route("/auth/refresh", post(refresh))
        .route_layer(middleware::from_fn_with_state(limiter, rate_limit));
    guessable
        .route("/auth/logout", post(log_out))
```

and in `main`:

```rust
    // Ten tries at once, then one every six seconds: plenty for a person, useless for a guessing program.
    let login_limiter = RateLimiter::new(10, Duration::from_secs(6), http.behind_proxy);
```

**This limit is per copy of the app**, because the buckets are in memory. Three copies behind a load balancer give an attacker three buckets. That's still a good first defence. A shared limit across copies needs a shared store, like Redis (lesson 19).

## Step 4: who is the client, really?
<!-- bite: d003426c-9ef3-48f0-9b00-938cc5e1c287 -->

The limit is per address. Which address?

Running on its own, the address that connected is the client's. `main` keeps it, by serving with connection info:

```rust
    // `with_connect_info` keeps each connection's address, for `ClientIp`.
    let app = mama_put::app(state).into_make_service_with_connect_info::<SocketAddr>();
    axum::serve(listener, app).with_graceful_shutdown(shutdown_signal()).await?;
```

But in production, Mama Put will sit behind a **reverse proxy** (lesson 38). Then every request "comes from" the proxy, every customer shares one bucket, and the first attacker locks everyone out. Proxies solve this by adding a header, `X-Forwarded-For`, listing the address they saw.

The trap: **anyone can send `X-Forwarded-For`**. A client can write `X-Forwarded-For: 1.2.3.4` itself, and if we believed it, every guess could claim a new address and get a fresh bucket. `src/http/client_ip.rs`:

```rust
impl ClientIp {
    pub fn of(headers: &HeaderMap, extensions: &Extensions, behind_proxy: bool) -> ClientIp {
        // Tests built with `oneshot` have no connection at all.
        let peer = extensions.get::<ConnectInfo<SocketAddr>>().map_or(IpAddr::V4(Ipv4Addr::UNSPECIFIED), |c| c.0.ip());
        if !behind_proxy {
            return ClientIp(peer);
        }
        // Our proxy appends the address it saw to X-Forwarded-For. Anything before that was sent by the
        // client and can be made up, so only the last entry counts.
        let forwarded = headers
            .get_all("x-forwarded-for")
            .iter()
            .filter_map(|v| v.to_str().ok())
            .flat_map(|v| v.split(','))
            .last()
            .and_then(|ip| ip.trim().parse().ok());
        ClientIp(forwarded.unwrap_or(peer))
    }
}
```

1. **Not behind a proxy (the default): the header is ignored completely.** Only the real connection counts.
2. **Behind *our* proxy: only the last entry counts.** A proxy *appends* the address it saw. Whatever the client wrote comes before it, and can be made up; the last entry was written by our proxy.
3. **`BEHIND_PROXY=true` is a promise** that the app can only be reached through that proxy. If the app's port is also open to the internet, anyone can connect directly and send a fake header, and the promise is broken.

`ClientIp` is also an extractor, for handlers that want the address (reading `HttpConfig` from state). The rate limiter has its own state, so it calls `ClientIp::of` directly; both share the same rule.

From a run, twelve wrong logins in a row, each claiming a different `X-Forwarded-For`:

```text
401 401 401 401 401 401 401 401 401 401 429 429
retry-after: 2
{"type":".../problems/rate-limited","title":"Too many requests","status":429,"detail":"Slow down. Try again in 2 seconds.",...}
```

Ten tries, then refused. The made-up addresses bought nothing.

### Size limits and timeouts, once more

Lesson 1's ten-second timeout and lesson 6's 16 KB body limit are security too: they cap what one slow or greedy client can hold. One gap remains from lesson 1: `axum::serve` has no timeout for a client that sends its headers *very* slowly (a **slowloris** attack, holding thousands of connections open for almost nothing). In production, the reverse proxy closes that gap, which is one more reason to have one.

**Next:** [[backend/frameworks/axum/04-who-can-do-what/035-security-2|Security 2: Limits, Uploads and the Boring Things]].

## About this lesson
<!-- bite: efeecef0-c333-4e94-b9b9-54f3ead49d3e -->

Part 1 of 2 of the old lesson *Security*, split on 2026-12-10 without re-checking the content. Its quiz, practice and project tree are in [[backend/frameworks/axum/04-who-can-do-what/035-security-2|Security 2: Limits, Uploads and the Boring Things]] until it is brought to the standard.
