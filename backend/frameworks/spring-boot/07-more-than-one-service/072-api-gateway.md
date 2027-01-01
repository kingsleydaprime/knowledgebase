---
id: 307c7df4-a784-401c-ae86-7ae70f13e71d
---

# API Gateway: One Front Door

**An API gateway is one program in front of all the others, and the only one that people outside can reach.**

## Before you start
<!-- bite: 7a5c861f-d23f-5110-b999-5393fcbe1687 -->

You should have both programs and their keys from [[backend/frameworks/spring-boot/07-more-than-one-service/071-calling-services-safely-3|the last lesson]].

You should also know what CORS and a rate limit are, from [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]].

After this lesson you will be able to:

1. Put one gateway in front of two programs.
2. Do the work at the door only once: numbers, clean headers, CORS and limits.
3. Let other programs check a login without letting them make one.
4. Say what doesn't belong in a gateway.

## What an API gateway is
<!-- bite: 7043d134-7d12-5035-b9c4-6f98be1f96b9 -->

Bayo wants his messages by email instead of SMS. `notifications` keeps this wish. So must his phone know two addresses now? And do we write the login, the limits and the CORS rules a second time, and forget half of them?

No. We put one more program in front:

![One door for two programs. The phone knows only the gateway. Paths that begin with /notifications go to notifications, and everything else goes to the app. Nobody outside reaches the two programs directly](../../../images/sb12-one-door.svg)

> **An API gateway is a server that receives all requests from outside, does the work that each request needs, and sends each one on to the right service.**

"The work that each request needs" means things like a limit, or a number for the log. "A service" is one of our programs. The gateway knows nothing about rice or orders.

## Think of it like this
<!-- bite: 04f1a3b0-c4f0-5fa4-a4e7-aa8c9c5d1aea -->

A big estate in Lagos has one gate and a gateman. All visitors come through this gate.

He asks where you're going, writes you into his book, and shows you the way. He doesn't let a lorry in. But he can't open the houses. When you knock on a door, somebody there looks at you once more.

**Where the picture stops working.** A gateman knows his people by face. Our gateway knows nobody. It only checks whether a token is good, and it does this again for every request.

## Terms used in this lesson
<!-- bite: a72b2d09-2f3c-59f2-8c91-4f715632c18e -->

1. **Reverse proxy**: A program that takes requests and passes them on to another one. The phone sees only the proxy.
2. **Route**: A line that says which path goes to which program.
3. **Filter**: Something that a request goes through before it's passed on.
4. **JWKS** (JSON Web Key Set): A list of public keys at a known address. With them, others can check your tokens.

## Step 1: a third program
<!-- bite: 9debdf3d-be01-5a14-b3dc-a0c7a21b2f5c -->

You could write a proxy yourself. But Spring has one: **Spring Cloud Gateway**. Make a new folder `gateway/`, with its own `pom.xml`. These are the important lines:

```xml
    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.cloud</groupId>
                <artifactId>spring-cloud-dependencies</artifactId>
                <version>2026.0.1</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>

    <dependencies>
        <dependency>
            <groupId>org.springframework.cloud</groupId>
            <artifactId>spring-cloud-starter-gateway-server-webflux</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-data-redis-reactive</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.security</groupId>
            <artifactId>spring-security-oauth2-jose</artifactId>
        </dependency>
        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-webflux-test</artifactId>
            <scope>test</scope>
        </dependency>
    </dependencies>
```

Spring Cloud has its own version numbers. `2026.0.1` belongs to Spring Boot 4.2. If you take one that doesn't fit, the program often doesn't even start.

There are two kinds of this gateway. Ours, with `webflux` in its name, doesn't use one thread for each request. That's good here, because a gateway mostly waits. And only this kind can pass on our chat.

## Step 2: who goes where?
<!-- bite: 5b2571d9-9908-5bed-beed-dcb9590f942e -->

The routes are in `application.yml`, not in Java:

```yaml
    routes:   # from the top to the bottom, and the first one that fits wins
      - id: receipts
        uri: ${NOTIFICATIONS_URL:http://localhost:8082}
        predicates: [ "Path=/notifications/receipts/**" ]
        filters: [ StripPrefix=1 ]
      - id: preferences
        uri: ${NOTIFICATIONS_URL:http://localhost:8082}
        predicates: [ Path=/notifications/preferences ]
        filters: [ Limit, Login=customer, StripPrefix=1 ]
      - id: office
        uri: ${NOTIFICATIONS_URL:http://localhost:8082}
        predicates: [ "Path=/notifications/**" ]
        filters: [ Limit, Login=staff, StripPrefix=1 ]
      - id: long-lines
        uri: ${APP_URL:http://localhost:8080}
        predicates: [ "Path=/orders/*/stream,/kitchen/orders/stream,/orders/*/chat" ]
        filters: [ Limit ]
        metadata: { response-timeout: -1 }
      - id: many-behind-one-address
        uri: ${APP_URL:http://localhost:8080}
        predicates: [ "Path=/webhooks/**,/l/**,/mcp" ]
      - id: app
        uri: ${APP_URL:http://localhost:8080}
        predicates: [ "Path=/**" ]
        filters: [ Limit ]
```

1. **The first line that fits wins.** So the special ones are at the top, and `/**` is the last one.
2. **`StripPrefix=1`** takes the first part away. From `/notifications/preferences`, only `/preferences` is left.
3. **`Limit` and `Login=staff`** are our own filters. We write them in a minute.
4. **`many-behind-one-address`** has no limit. All of Paystack's news comes from a few addresses, and thousands of phones can share one.
5. **`response-timeout: -1`** is for the kitchen's screen and the chat. They stay open for an hour. All others get 30 seconds.

## Step 3: the work at the door
<!-- bite: e5ea8680-f454-5678-a8d3-05afb40e10f0 -->

![What happens at the door. The request gets a number, and headers that only we may write are taken away. Too many requests: 429. No good token for a closed path: 401. Then it goes on, with the same token, and the program behind looks at it again](../../../images/sb12-at-the-door.svg)

`Edge` runs first, for every request:

```java
    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        String id = UUID.randomUUID().toString();
        String caller = callerOf(exchange.getRequest());
        String scheme = schemeOf(exchange.getRequest());
        ServerHttpRequest request = exchange.getRequest().mutate().headers(headers -> {
            List.copyOf(headers.headerNames()).stream().filter(Edge::isOnlyOurs).forEach(headers::remove);
            headers.set("X-Request-Id", id);
            headers.set("X-Forwarded-For", caller);
            headers.set("X-Forwarded-Proto", scheme);
            // A browser always says from which page it comes. A phone app doesn't, and then Netty would make something up.
            if ("websocket".equalsIgnoreCase(headers.getUpgrade()) && headers.getOrigin() == null) {
                headers.setOrigin(website);
            }
        }).build();
        exchange.getAttributes().put(CALLER, caller);
        exchange.getResponse().getHeaders().set("X-Request-Id", id);
        exchange.getResponse().beforeCommit(() -> {
            HttpHeaders headers = exchange.getResponse().getHeaders();
            headers.set("X-Request-Id", id);   // the app says the same number, and one is enough
            headers.set("X-Content-Type-Options", "nosniff");
            headers.set("X-Frame-Options", "DENY");
            headers.set("Referrer-Policy", "no-referrer");
            return Mono.empty();
        });
        return chain.filter(exchange.mutate().request(request).build());
    }

    /** Headers with which somebody could play one of our programs. */
    private static boolean isOnlyOurs(String name) {
        String small = name.toLowerCase(Locale.ROOT);
        return small.startsWith("x-forwarded-") || small.startsWith("x-mama-put-")
                || List.of("forwarded", "x-real-ip", "x-request-id").contains(small);
    }
```

What's a `Mono`? It's a promise: "something comes later". `chain.filter(…)` means "now pass it on".

1. **Each request gets a number**, `X-Request-Id`. The app writes the same number into its log. So you can follow one request through both programs.
2. **Some headers are thrown away.** `X-Forwarded-For` says who the caller is. Anybody can write `1.2.3.4` into it, and get around our limit. So we delete it and write in the address that we really see.
3. **A phone app has no web page**, so it sends no `Origin` for the chat. The library then makes one up, and the app refuses it. This took me a while to find: the phone heard "connected", and one moment later "goodbye".

## Step 4: a limit for all copies
<!-- bite: 2533e096-ad1c-5f96-84fe-f30e6bf3bb6e -->

Until now, each copy of the app counted for itself. With three copies, you could send three times as much. The gateway counts in Redis, so all copies count together:

```java
@Component
public class LimitGatewayFilterFactory extends AbstractGatewayFilterFactory<Object> {

    private final RedisRateLimiter limiter;

    public LimitGatewayFilterFactory(RedisRateLimiter limiter) {
        this.limiter = limiter;
    }

    @Override
    public GatewayFilter apply(Object nothing) {
        return (exchange, chain) -> limiter.isAllowed("all", exchange.getAttribute(Edge.CALLER)).flatMap(answer -> {
            if (!answer.isAllowed()) {
                throw new ResponseStatusException(HttpStatus.TOO_MANY_REQUESTS, "too many requests, wait a little");
            }
            return chain.filter(exchange);
        });
    }
```

The name of the class matters. `LimitGatewayFilterFactory` becomes `Limit` in the file.

`RedisRateLimiter` is a **bucket**. It holds 600 tokens. Each request takes one, and each second, one comes back.

What if Redis is away? Then everybody gets in. That's a decision: a missing limit is bad, but a closed restaurant is worse.

## Step 5: check a login, but don't make one
<!-- bite: b256cf15-ddd0-5403-8847-60f9d095f18c -->

Here's a problem. Until now, we sign our customers' tokens with a secret, `JWT_SECRET`. Whoever wants to check a token needs this secret. But with the same secret, you can also **make** a token, even one for Mama herself!

If we give it to the gateway and to `notifications`, three programs can make tokens. A hole in one of them is enough.

You know the way out from the last lesson: a key pair. Only the app has the private key. The public key is for everybody:

```java
/** With this key, everybody can check a token of ours, and nobody can make one. */
@Tag(name = "Auth")
@RestController
public class PublicKeysController {

    private final Map<String, Object> keys;

    public PublicKeysController(ECKey usersKey) {
        this.keys = new JWKSet(usersKey).toJSONObject();   // only the public half: that's what this method does
    }

    @GetMapping("/.well-known/jwks.json")
    public ResponseEntity<Map<String, Object>> keys() {
        return ResponseEntity.ok().cacheControl(CacheControl.maxAge(Duration.ofMinutes(5)).cachePublic()).body(keys);
    }
```

`toJSONObject()` gives only the public half. A test makes sure of this, because one wrong `true` here would be the end of all our logins.

The gateway fetches this list and checks the token:

```java
    @Override
    public GatewayFilter apply(Config config) {
        boolean staffOnly = config.getWho().equals("staff");
        return (exchange, chain) -> {
            String header = exchange.getRequest().getHeaders().getFirst("Authorization");
            if (header == null || !header.startsWith("Bearer ")) {
                return Mono.error(new ResponseStatusException(HttpStatus.UNAUTHORIZED, "please log in"));
            }
            return decoder.decode(header.substring(7))
                    .onErrorMap(BadJwtException.class, ex -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "this token is no good"))
                    .onErrorMap(ex -> !(ex instanceof ResponseStatusException), ex -> new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, "we can't check your login right now", ex))
                    .filter(token -> !staffOnly || isStaff(token))
                    .switchIfEmpty(Mono.error(() -> new ResponseStatusException(HttpStatus.FORBIDDEN, "only for Mama's helpers")))
                    .flatMap(token -> chain.filter(exchange));   // the token goes on as it is, and we add nothing
        };
    }
```

Look at two things:

1. **`503` and not `401`, if we can't get the keys.** It's our problem, not Bayo's. With a 401, his phone would throw his good login away.
2. **The token goes on as it is.** We don't add a header like `X-User-Id: 7`. Otherwise, anybody who gets around the gateway could write this header, too.

## Step 6: nobody gets logged out
<!-- bite: a992769c-dbac-5f65-80fc-fe59f4103e35 -->

Right now, phones hold tokens of the old kind. If we only take new ones from today on, everybody is logged out in the middle of lunch. So we do it in three steps:

1. **Take both, make new ones.** The app signs with the new key. It still accepts old tokens, as long as `JWT_SECRET` is there.
2. **Wait 15 minutes.** That's how long a token lives. After that, there are no old ones left.
3. **Take the secret away.** Start the app without `JWT_SECRET`. Done.

This is the part of `AccessTokens` that takes both:

```java
    private Jwt decode(String token) {
        try {
            return decoder.decode(token);
        } catch (JwtException ex) {
            return oldDecoder.orElseThrow(() -> ex).decode(token);   // maybe it's from before we changed to a key pair
        }
    }
```

There's a famous trick here: somebody takes our **public** key, which everybody knows, and signs a token with it as if it were the shared secret. A careless program accepts this. Each of our decoders knows only one kind of signature, and a test tries the trick.

One more thing: phones that still have an old token get a 401 for `/notifications` in these 15 minutes. They fetch a new one then, as they always do after a 401. So open these paths only after step 3 if you want nobody to notice.

## Step 7: every house keeps its lock
<!-- bite: 76bb8351-ef1f-5622-a769-1fe0612ef839 -->

The gateway has looked at the token already. Does `notifications` still have to look? Yes! Since [[backend/frameworks/spring-boot/07-more-than-one-service/066-splitting-out-a-microservice-4|lesson 66]], its office has stood open. Now it gets a lock of its own:

```java
    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws IOException {
        String header = request.getHeader("Authorization");
        if (header == null || !header.startsWith("Bearer ")) {
            return refuse(response, 401);
        }
        try {
            Jwt token = decoder.decode(header.substring(7));
            boolean staff = List.of("staff", "admin").contains(String.valueOf(token.getClaimAsString("role")));
            if (!staff && !"/preferences".equals(request.getAttribute(HandlerMapping.BEST_MATCHING_PATTERN_ATTRIBUTE))) {
                return refuse(response, 403);
            }
            request.setAttribute(CUSTOMER, Long.valueOf(token.getSubject()));
            return true;
        } catch (BadJwtException | NumberFormatException ex) {
            return refuse(response, 401);
        } catch (JwtException ex) {
            LOG.warn("can't get the app's keys: {}", ex.getMessage());
            return refuse(response, 503);
        }
    }
```

**What isn't named is only for staff.** If you write a new route and forget about it, customers can't get in. That's the better mistake.

`BEST_MATCHING_PATTERN_ATTRIBUTE` is the route that Spring has really chosen. Don't compare the path yourself: `/preferences/../messages` also begins with `/preferences`.

And Bayo's own route doesn't ask who he is:

```java
    @GetMapping("/preferences")
    public Preference mine(@RequestAttribute(Login.CUSTOMER) long customerId) {
        return preferences.of(customerId);
    }

    @PutMapping("/preferences")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void prefer(@RequestAttribute(Login.CUSTOMER) long customerId, @RequestBody Preference wish) {
        preferences.save(customerId, wish);
    }
```

The number comes from his token. If it were in the path, somebody would try the next number.

There's a price. The role is in the token, and `notifications` doesn't look into the app's database. If Mama takes somebody's job away, they can still get into this office for up to 15 minutes.

## Step 8: the app behind the door
<!-- bite: 672855c2-3714-5032-9733-b3d256ecbad7 -->

In the app, CORS and the limit for each address must go. Otherwise the browser gets the CORS header twice, and refuses the answer. We make a profile, `behind-gateway`:

```properties
# Only the gateway can reach us, so we may believe what it says about the caller's address.
server.address=${APP_ADDRESS:127.0.0.1}
server.forward-headers-strategy=native
```

`native` tells Tomcat: believe `X-Forwarded-For`. Without this, all customers have the same address for the app, the gateway's.

**Only do this if nobody can get around the gateway.** Otherwise, you're back to believing what anybody writes.

And both classes that do this work get one line:

```java
@Profile("!behind-gateway")   // there, the gateway does this
```

The limit for wrong passwords stays in the app. Only the app knows whether a password was wrong.

## What doesn't belong in a gateway
<!-- bite: 9dc68281-2e40-53d6-8ee9-d4bd4b80e892 -->

Every request goes through here. So whatever you put in here is in everybody's way.

1. **Rules of the business.** "No orders after 22:00" belongs in the app. There, a test sees it.
2. **Reading the body.** Paystack signs every single byte. If the gateway reads the JSON and writes it again, one space changes, and the signature is wrong.
3. **Putting answers together.** "The menu and Bayo's wishes in one answer" is a job for a program of its own.
4. **The only lock.** See step 7.

Should you build one at all? We've written about 250 lines, because Spring does the hard part. Many companies take a finished one, like Caddy, Kong, or the one of their cloud. Then the routes look different, but the questions are the same.

## Step 9: the tests
<!-- bite: 3a23149c-bfcd-59a2-a7f2-7618bcea6f33 -->

Two small servers play the app and `notifications`, and write down what reaches them. Then we try to be somebody else:

```java
    @Test
    void nobodyCanPlayTheGateway() throws Exception {
        HttpResponse<String> answer = send("GET", "/menu", "", "X-Forwarded-For", "1.2.3.4", "X-Forwarded-Proto", "https",
                "X-Forwarded-Host", "evil.example", "Forwarded", "for=1.2.3.4", "X-Real-Ip", "1.2.3.4",
                "X-Mama-Put-Service", "notifications", "x-request-id", "mine", "X-Kept", "yes");
        Seen seen = SEEN.poll(5, TimeUnit.SECONDS);
        assertEquals("127.0.0.1", seen.header("X-Forwarded-For"));
        assertEquals("http", seen.header("X-Forwarded-Proto"));
        for (String gone : List.of("X-Forwarded-Host", "Forwarded", "X-Real-Ip", "X-Mama-Put-Service")) {
            assertNull(seen.header(gone), gone);
        }
        assertEquals("yes", seen.header("X-Kept"));
        assertNotEquals("mine", seen.header("X-Request-Id"));
        assertEquals(List.of(seen.header("X-Request-Id")), answer.headers().allValues("X-Request-Id"));
        assertEquals(List.of("nosniff"), answer.headers().allValues("X-Content-Type-Options"));
    }
```

And we try to get into the office with tricks in the path:

```java
    /** With tricks in the path, too: nobody gets around the lock. */
    @Test
    void theOfficeIsOnlyForStaff() throws Exception {
        String ada = token("customer", claims());
        for (String path : List.of("/notifications/messages", "/notifications/health", "/notifications/preferences/../messages",
                "/notifications/receipts/../messages", "/notifications//messages", "/notifications/receipts/%2e%2e/messages")) {
            for (String[] who : new String[][] {{}, {"Authorization", ada}}) {
                int status = send("GET", path, "", who).statusCode();
                Seen seen = SEEN.poll();
                assertTrue(status == 401 || status == 403 || status == 404 || seen.path().startsWith("/receipts/"), path + " gave " + status + " and " + seen);
            }
        }
    }
```

## Trying it
<!-- bite: 5d2f99cf-982a-5880-9864-eca1b57127ad -->

Make the keys again, because there's a new one: `./scripts/make-keys.sh`. Then start all three, each in its own window:

```bash
java -jar target/mama-put-0.0.1-SNAPSHOT.jar --spring.profiles.active=postgres,behind-gateway
```

```bash
cd notifications && java -jar target/notifications-0.0.1-SNAPSHOT.jar
```

```bash
cd gateway && ../mvnw package && java -jar target/gateway-0.0.1-SNAPSHOT.jar
```

From now on, you only talk to port 8000:

```bash
curl -i localhost:8000/v2/menu
curl -i localhost:8000/notifications/preferences          # 401
curl -i localhost:8000/notifications/preferences -H "Authorization: Bearer $TOKEN"
```

I tried it with the real programs:

| What | Through the door |
|---|---|
| the menu | 200 |
| Ada's own wishes, with her token | 200 |
| the office, with Ada's token | 403 |
| news from Paystack, with its signature | 200, and with one more space 401 |
| the kitchen's screen and the chat | both stay open |
| 200 requests at once, with a limit of 150 | some get 429 |
| `notifications` is switched off | 503 there, and the menu still works |

## Your project so far
<!-- bite: da8739e0-2fc9-5769-b59e-af4df46ad8cf -->

```text
mama-put/
├── gateway/                                        ← new: the front door
│   ├── pom.xml
│   └── src/main/
│       ├── resources/application.yml               ← who goes where
│       └── java/…/gateway/
│           ├── Edge.java                           ← a number, clean headers
│           ├── LimitGatewayFilterFactory.java      ← Limit
│           ├── LoginGatewayFilterFactory.java      ← Login=staff
│           └── Problems.java                       ← our own error answers
├── scripts/make-keys.sh                            ← one more key pair
├── src/main/
│   ├── java/…/auth/AccessTokensConfig.java         ← the key pair, and the old secret
│   ├── java/…/auth/PublicKeysController.java       ← new
│   └── resources/application-behind-gateway.properties   ← new
└── notifications/src/main/java/…/office/
    ├── Login.java · LoginConfig.java               ← new: its own lock
    └── PreferencesController.java                  ← new: for customers
```

## Common pitfalls
<!-- bite: 96542204-41e4-5443-9159-4f4713fc68d3 -->

1. **The programs behind can still be reached from outside.** Then the door is only a decoration. Ours listen on `127.0.0.1`.
2. **Everybody has the same address.** The app sees only the gateway, and one busy customer locks out all others. Look at `X-Forwarded-For`.
3. **CORS in two places.** The browser gets the header twice and refuses the answer.
4. **A gateway that thinks.** Each "only this one small rule" makes it slower, and nobody finds the rule again.
5. **One gateway only.** If it stops, everything stops. Ours keeps nothing in memory, so you can start two of them.

## Check your understanding
<!-- bite: 086451a1-99c4-594b-84bf-12d1cc6129f1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cde6a992" -->
   Which path does `notifications` see when a phone asks for `/notifications/preferences`?

   - [ ] `/notifications/preferences`
   - [x] `/preferences`
   - [ ] `/`
   - [ ] `/notifications`

   <details><summary>Answer</summary>

   `StripPrefix=1` takes the first part away.

   </details>

2. <!-- q: mcq id="e8b1ca49" -->
   The gateway wants to check tokens. What must we give it?

   - [ ] `JWT_SECRET`
   - [ ] The private key
   - [x] The public key
   - [ ] A password for the database

   <details><summary>Answer</summary>

   With the public key, it can check a signature, but not make one.

   </details>

3. <!-- q: open id="f0da4571" -->
   Why does the gateway delete `X-Forwarded-For` before it writes its own?

   <details><summary>Answer</summary>

   Anybody can send this header. With a new made-up address each time, they'd get around every limit that counts by address.

   </details>

4. <!-- q: open id="5347ef0f" -->
   Somebody says: "The gateway has checked the token. So let it send `X-User-Id: 7`, and nobody else needs to check." What do you answer?

   <details><summary>Answer</summary>

   Whoever reaches a program without the gateway could write this header and be anybody. And one mistake in the gateway would open all programs. If the token goes on as it is, each program can check it.

   </details>

5. <!-- q: exact id="1229d9a1" answer="12:15" -->
   A token lives for 15 minutes. We begin to sign with the new key at 12:00. From what time on can we take the old secret away? Write it like 09:30.

   <details><summary>Answer</summary>

   The last old token was made just before 12:00, and it's good until 12:15.

   </details>

## Practice
<!-- bite: 5c2858ee-b50a-5995-b7b1-129d001df3ca -->

1. Start a second gateway with `GATEWAY_PORT=8001`. Send 100 requests to each with a limit of 150. How many go through altogether?
2. Add a header `X-Mama-Put-Vip: yes` to a request, and show that the app never sees it.
3. Take `JWT_SECRET` away from the app. Which tokens stop working, and which don't?

**Done when** your phone needs only port 8000, the office is closed for customers, and a made-up `X-Forwarded-For` never reaches the app.

## Before moving on
<!-- bite: eb0e26b2-55d3-50a9-b098-e03516e0d7b9 -->

Mama Put has one door now, and everything that each request needs is done there once.

Next, Mama wants to deliver. Bayo pays, and we look for a rider. But what if there's no rider? Then the money must go back, the plates must go back, and somebody has to tell Bayo. These are three different systems, and no transaction reaches across all of them.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/073-sagas-1|Sagas 1: Booking a Rider, Step by Step]].

## Related
<!-- bite: 9e862da0-4fec-5965-b988-1a1793e73c4f -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/071-calling-services-safely-3|Previous: Calling Other Services Safely 3]]
- [[backend/12-microservices/08-api-gateways/index|API Gateways]]: the idea, without Spring
- [[backend/frameworks/express/07-more-than-one-service/070-api-gateway|The same lesson in Express]]. There, the gateway is written with a small proxy library

## About this lesson
<!-- bite: 57773133-00d0-49f7-943a-5e7b4e2ba641 -->

- **Run:** 2026-12-31, on Spring Boot 4.2.1, Spring Cloud 2026.0.1, Java 21, PostgreSQL 18 and Valkey. 381 tests in the app, 97 in `notifications` and 12 in the gateway pass, and 943 checks against the running programs. Not tried: more than one copy of the gateway, and real certificates in front of it. Not tried: two gateways at once, TLS in front of it, and a change of the users' key while the programs run.
- **Level:** Advanced. Lesson 72 in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers Spring Cloud Gateway, routes and filters, forwarded headers, a shared limit in Redis, CORS at the door, WebSockets and streams through a proxy, and moving user tokens from a shared secret to a key pair.
