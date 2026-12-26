---
id: 64f99176-2157-4b48-92ae-e8d8323f6106
---

# Calling Other Services Safely 3: Who's Calling?

**A service token is a short-lived, signed paper with which one program shows another program who it is.**

## Before you start
<!-- bite: 20e0db0e-1d75-58fe-ba8e-8afb73611e74 -->

You should have the careful calls from [[backend/frameworks/spring-boot/07-more-than-one-service/070-calling-services-safely-2|part 2]].

You should also know what a JWT is, from [[backend/frameworks/spring-boot/04-who-can-do-what/027-authentication-1|the lessons about logging in]].

After this lesson you will be able to:

1. Let a program show who it is, without a shared password.
2. Decide for each gRPC method who may call it.
3. Encrypt the calls between two programs with TLS.
4. Break things on purpose, and look at what happens.

## What a service token is
<!-- bite: fe2bb907-f3e8-5874-b645-e55d7153a3e7 -->

Our app has a gRPC port. `notifications` calls it and gets Bayo's email address and phone number. And who else? Everybody who reaches this port! Until now, we said: "It's only open inside of our own network." But one program with a hole in this network is enough, and somebody reads all our customers.

So the app must ask two questions, always in this order:

1. **Who are you?** (authentication)
2. **May you do this?** (authorization)

For people, we have this already. Bayo logs in and gets a token. A program can't type a password. But it can sign a small paper with its own key.

![What happens to a call at the gate. No good token: UNAUTHENTICATED. A good token, but this program may not do it: PERMISSION DENIED. Otherwise it goes on to the method, and we write down who it was](../../../images/sb11-the-gate.svg)

## Think of it like this
<!-- bite: 93bc0e7e-6d29-533e-bc57-81e298b7a0f7 -->

Each morning, a boy comes to the storekeeper and says: "Mama sends me. I need two bags of rice."

Anybody can say this. So Mama gives him a letter with her stamp: "For the storekeeper. Good until 9:05." The storekeeper has a picture of the stamp on his wall. He compares them. And he has a list: Mama's boys may take rice, but not the money box.

**Where the picture stops working.** Somebody who has seen a stamp can cut a copy of it. Here, that doesn't work. With our public key, you can check a signature, but you can't make one.

## Terms used in this lesson
<!-- bite: 30e97a58-4841-523b-8df7-d7ed831488ff -->

1. **Private key**: The stamp. Only its owner has it, and it never leaves that program.
2. **Public key**: The picture of the stamp. Everybody may see it.
3. **Audience** (`aud`): For whom the token is. "For the storekeeper."
4. **Scope**: One thing that somebody may do, like `menu:read`.
5. **TLS**: Encrypts the line between two programs, and shows who's at the other end.
6. **mTLS**: TLS in which both sides show a certificate. The "m" means "mutual".

## Step 1: make the keys
<!-- bite: 0a67f588-3cb1-5ecf-a367-42c5961cfea9 -->

We could also use one shared password for both programs. But then the app knows it, too. Whoever breaks into the app could play `notifications` everywhere. With two keys, the app has nothing worth stealing.

```sh
#!/bin/sh
# Makes the keys that our programs use between each other, in keys/. Never put them into git.
set -eu
umask 077   # only we may read them
mkdir -p keys/callers keys/tls

# Who is calling? The private key stays with notifications. The app only gets the public one.
openssl genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out keys/notifications-private.pem
openssl pkey -in keys/notifications-private.pem -pubout -out keys/callers/notifications.pem

# TLS: a small office of our own, which signs a certificate for each program.
cd keys/tls
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 365 \
  -subj "/CN=Mama Put office" -keyout office.key -out office.crt
for name in app notifications; do
  openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -subj "/CN=$name" -keyout $name.key -out $name.csr
  printf 'subjectAltName=DNS:localhost,DNS:%s,IP:127.0.0.1\n' $name > names.txt
  openssl x509 -req -in $name.csr -CA office.crt -CAkey office.key -CAcreateserial -days 90 -extfile names.txt -out $name.crt
done
rm -f ./*.csr names.txt
```

`umask 077` means that only you can read the files. And `keys/` is in `.gitignore`. A private key in git is a lost key, even if you delete it later, because git remembers everything.

## Step 2: notifications signs
<!-- bite: 5a6da94d-b669-551b-a893-a777b80a71d3 -->

We need one more library in `notifications/pom.xml`: `spring-security-oauth2-jose`. The app has it already.

```java
/** Puts a token on each call to the app. It says who we are, and it's only good for one minute. */
@Configuration
public class WhoWeAre {

    static final int SECONDS = 60;

    @Bean
    @GlobalClientInterceptor
    ClientInterceptor ourToken(@Value("${notifications.private-key-file}") Path file, Clock clock) throws IOException, JOSEException {
        ECDSASigner signer = new ECDSASigner((ECPrivateKey) PemContent.of(Files.readString(file)).getPrivateKey());
        Supplier<String> token = () -> sign(signer, clock.instant());
        return new BearerTokenAuthenticationInterceptor(token);   // it asks for a new one each time
    }

    static String sign(ECDSASigner signer, Instant now) {
        SignedJWT token = new SignedJWT(new JWSHeader(JWSAlgorithm.ES256), new JWTClaimsSet.Builder()
                .issuer("notifications").audience("mama-put-api")
                .issueTime(Date.from(now)).expirationTime(Date.from(now.plusSeconds(SECONDS))).build());
        try {
            token.sign(signer);
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
        return token.serialize();
    }
```

1. **`@GlobalClientInterceptor`** puts this in front of every gRPC call. So nobody can forget it.
2. **One minute.** If somebody steals the token, it's worthless soon after.
3. **A new one for each call.** Signing takes less than a millisecond, so we don't need to keep them.
4. **If the file with the key isn't there, the program doesn't start.** That's good! Otherwise you'd only notice with the first message.

## Step 3: the app checks
<!-- bite: 1b735e6d-7a36-5b7c-90a5-91d37f556e8a -->

The app has a folder with public keys. The name of the file is the name of the program: `notifications.pem`. This is the most important part of `Callers`:

```java
    /** The name of the caller, or nothing if the token is no good. */
    public Optional<String> whoSent(String token) {
        try {
            String name = JWTParser.parse(token).getJWTClaimsSet().getIssuer();   // only a claim until now
            NimbusJwtDecoder decoder = decoders.get(name);
            if (decoder == null) {
                return Optional.empty();
            }
            decoder.decode(token);   // and here, the key of that program must fit
            return Optional.of(name);
        } catch (ParseException | JwtException ex) {
            LOG.warn("a gRPC call with a bad token: {}", ex.getMessage());
            return Optional.empty();
        }
    }

    private static NimbusJwtDecoder decoderFor(List<JWK> keys) {
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSource(new ImmutableJWKSet<>(new JWKSet(keys)))
                .jwsAlgorithm(SignatureAlgorithm.ES256).build();
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
                new JwtTimestampValidator(),
                new JwtClaimValidator<Instant>("exp", end -> end != null && end.isBefore(Instant.now().plus(LONGEST))),
                new JwtClaimValidator<List<String>>("aud", names -> names != null && names.contains(US))));
        return decoder;
    }
```

Step by step:

1. The token says "I'm `notifications`". We don't believe it. We only use the name to find the right key.
2. The signature must fit this key. So `kitchen-tv` can't say that it's `notifications`.
3. **`ES256` is fixed.** The token also says how it was signed. If we believed that, somebody would write "not signed at all" into it. This has really happened to many programs.
4. **It must be for us.** Say that `notifications` sends a token to some other program. That program must not be able to use it here.
5. **It must end, and soon.** A token that's good for a year is a password.

Why can there be a `notifications.2.pem`? Because keys change. First you put the new public key next to the old one. Then `notifications` gets the new private key. Then you delete the old one. Nobody has to stop.

## Step 4: who may do what?
<!-- bite: 95479ec5-930c-5195-912a-80bd0db5211b -->

Now the second question. It's in front of all methods, in one class:

```java
    /** In a method: who is calling us? */
    public static final Context.Key<String> CALLER = Context.key("caller");

    static final String READ_MENU = "menu:read";
    static final String READ_CONTACT = "customers:read-contact";

    /** What each method needs. A method that isn't here is closed for everybody. */
    static final Map<String, String> NEEDS = Map.of(
            MenuLookupGrpc.getGetDishMethod().getFullMethodName(), READ_MENU,
            MenuLookupGrpc.getGetDishesMethod().getFullMethodName(), READ_MENU,
            MenuLookupGrpc.getWatchPortionsMethod().getFullMethodName(), READ_MENU,
            CustomerLookupGrpc.getGetContactMethod().getFullMethodName(), READ_CONTACT);

    /** What each program may do. We decide this here. A program can't give itself more. */
    private static final Map<String, Set<String>> MAY = Map.of(
            "notifications", Set.of(READ_MENU, READ_CONTACT),
            "kitchen-tv", Set.of(READ_MENU));

    private static final Metadata.Key<String> AUTHORIZATION = Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER);

    private final Callers callers;

    public ServiceGate(Callers callers) {
        this.callers = callers;
    }

    @Override
    public <Q, A> ServerCall.Listener<Q> interceptCall(ServerCall<Q, A> call, Metadata headers, ServerCallHandler<Q, A> next) {
        String header = headers.get(AUTHORIZATION);
        Optional<String> caller = header == null || !header.startsWith("Bearer ")
                ? Optional.empty() : callers.whoSent(header.substring(7));
        if (caller.isEmpty()) {
            return refuse(call, Status.UNAUTHENTICATED.withDescription("we need a good token of a program that we know"));
        }
        String needed = NEEDS.get(call.getMethodDescriptor().getFullMethodName());
        if (needed == null || !MAY.getOrDefault(caller.get(), Set.of()).contains(needed)) {
            return refuse(call, Status.PERMISSION_DENIED.withDescription(caller.get() + " may not do this"));
        }
        return Contexts.interceptCall(Context.current().withValue(CALLER, caller.get()), call, headers, next);
    }
```

1. **The list is here, in the app.** Often, you see that the scopes are written into the token. For people who get their token from a third party, that's fine. But `notifications` signs its token itself! If it could write its own rights into it, it could write anything.
2. **What isn't in the list is closed.** Write a new method and forget the line, and nobody can call it. You notice this at once. The other way round, you'd notice it when it's too late.
3. **`Context`** carries the name of the caller into the method, like a request attribute. So we can write down who looked at whom:

```text
notifications read the contact of customer 7
```

We write the number, and never the address. If something goes wrong one day, you can say exactly what somebody has seen.

## Step 5: encrypt the line
<!-- bite: f194ee7b-b84e-5e7e-b3ca-e3cf8832ff22 -->

The token shows who's calling. But the answer still goes over the network as plain text. Somebody who listens there reads addresses, and tokens, too.

Boot can do TLS with a few settings. In the app, in a new file `application-tls.properties`:

```properties
# Our own certificate, and the only ones that may connect: those that our own office has signed.
spring.ssl.bundle.pem.grpc.keystore.certificate=file:${TLS_FOLDER:keys/tls}/app.crt
spring.ssl.bundle.pem.grpc.keystore.private-key=file:${TLS_FOLDER:keys/tls}/app.key
spring.ssl.bundle.pem.grpc.truststore.certificate=file:${TLS_FOLDER:keys/tls}/office.crt
spring.grpc.server.ssl.bundle=grpc
spring.grpc.server.ssl.client-auth=require
```

And in `notifications`:

```properties
spring.ssl.bundle.pem.app.keystore.certificate=file:${TLS_FOLDER:../keys/tls}/notifications.crt
spring.ssl.bundle.pem.app.keystore.private-key=file:${TLS_FOLDER:../keys/tls}/notifications.key
spring.ssl.bundle.pem.app.truststore.certificate=file:${TLS_FOLDER:../keys/tls}/office.crt
spring.grpc.client.channel.app.ssl.bundle=app
```

A **bundle** is a certificate, its key, and the list of whom we trust. Our script made a small office of our own, and we trust only what this office has signed. `client-auth=require` makes it mTLS: without a certificate, you don't even get in.

It's a profile, so your laptop stays simple. In the cloud, something else often does it for you, like a service mesh. Then you leave the profile off.

Do we still need the token, if both have a certificate? Yes. TLS ends at the first machine, which may be a proxy. And our list needs to know which program it is.

## Step 6: break it on purpose
<!-- bite: 4b2a6714-f6f7-5623-b192-7f7313ddd6d4 -->

In three lessons, we've built a lot for bad days. Does it work? You only know if you've had a bad day. So make one, at a time when you're awake:

| What you break | How | What should happen |
|---|---|---|
| The app hangs | `kill -STOP` | half a second for each call, and after five, silence |
| The app is gone | `kill` | the same, and all messages come later |
| Paystack is slow | our own fake Paystack | "try again later", at once |
| The broker is away | stop it | the events wait in the outbox |
| A wrong key | another `.pem` | `UNAUTHENTICATED`, and nobody loses a message |
| A certificate is too old | `-days 0` in the script | no connection, and only `ssl exception` in the log |

Write down what you expect **before** you do it. If something else happens, you've learned something, and nobody was hungry. Big companies do this on their real systems, and they call it **chaos engineering**. Start on your laptop.

## Step 7: the tests
<!-- bite: 887bc036-32ab-517e-9237-0e6a99ae304f -->

The most important tests are the ones where somebody must not come in. So we collect everything that a thief could try:

```java
    /** A missing customer would be NOT_FOUND, so this also shows that nobody looks before the gate. */
    @Test
    void whoDoesNotSayWhoTheyAreGetsNothing() {
        Instant now = Instant.now();
        JWTClaimsSet good = new JWTClaimsSet.Builder().issuer("notifications").audience(Callers.US)
                .expirationTime(Date.from(now.plusSeconds(60))).build();
        assertEquals(Status.Code.UNAUTHENTICATED, contact(999_999));
        assertEquals(Status.Code.UNAUTHENTICATED, dish());
        for (String header : List.of("", "Bearer ", "Bearer x.y.z", TestCaller.token("notifications", "notifications", claims -> { }),
                "Bearer " + new PlainJWT(good).serialize(),   // no signature at all
                "Bearer " + TestCaller.token("notifications", "kitchen-tv", claims -> { }),   // signed by somebody else
                "Bearer " + TestCaller.token("nobody", "notifications", claims -> { }),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.issuer(null)),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.audience("some-other-program")),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.audience((String) null)),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.expirationTime(null)),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.expirationTime(Date.from(now.minusSeconds(120)))),
                "Bearer " + TestCaller.token("notifications", "notifications", claims -> claims.expirationTime(Date.from(now.plusSeconds(3_600)))))) {
            assertEquals(Status.Code.UNAUTHENTICATED, contact(999_999, TestCaller.with(header)), header);
        }
    }
```

And this test looks at all methods of all our gRPC services. If you forget the rule for a new one, it tells you:

```java
    /** A new method without a line in NEEDS is closed, and this test says so before anybody wonders why. */
    @Test
    void eachMethodHasItsRule() {
        assertEquals(ServiceGate.NEEDS.keySet(), services.stream().map(service -> service.bindService())
                .filter(service -> service.getServiceDescriptor().getName().startsWith("mamaput."))
                .flatMap(service -> service.getMethods().stream())
                .map(method -> method.getMethodDescriptor().getFullMethodName()).collect(Collectors.toSet()));
    }
```

I broke 12 rules on purpose, and 11 were noticed. The last one is "a token without an end is fine". Spring's own check also refuses it, so nothing bad could happen.

## Trying it
<!-- bite: c19e5f2d-6afc-5ff2-b0f1-8cfcce311ad3 -->

Make the keys, and start both programs:

```bash
./scripts/make-keys.sh
java -jar target/mama-put-0.0.1-SNAPSHOT.jar --spring.profiles.active=postgres,tls
```

```bash
cd notifications
APP_GRPC=static://localhost:50051 java -jar target/notifications-0.0.1-SNAPSHOT.jar --spring.profiles.active=tls
```

The app says who may call: `these programs may call us over gRPC, if their token is good: [notifications]`.

I tried these with the real programs and TLS:

| What was wrong | What `notifications` heard |
|---|---|
| nothing | the receipt went out |
| the key of somebody else | `UNAUTHENTICATED` |
| no TLS on our side | `UNAVAILABLE: Network closed for unknown reason` |
| our certificate was too old | `UNAVAILABLE: ssl exception` |

In the end I put everything right again, and the three waiting receipts went out, too.

Look at the last two lines. They don't say what's wrong! If you see `UNAVAILABLE` and the other program is running, look at your certificates first.

## Your project so far
<!-- bite: 27379c9b-3d21-578f-9428-fab1860fd0f1 -->

```text
mama-put/
├── keys/                                       ← never in git
├── scripts/make-keys.sh                        ← new
├── src/main/
│   ├── java/…/grpc/Callers.java                ← new: is the token good?
│   ├── java/…/grpc/ServiceGate.java            ← new: who may do what
│   ├── java/…/grpc/CustomersGrpc.java          ← writes down who has asked
│   └── resources/application-tls.properties    ← new
└── notifications/src/main/
    ├── java/…/messages/WhoWeAre.java           ← new: a token for each call
    └── resources/application-tls.properties    ← new
```

## Common pitfalls
<!-- bite: a55ee8a5-cda4-5f1f-9b05-03c773002324 -->

1. **"It's only inside of our network."** Many big thefts began with one small program inside.
2. **The same key for all programs.** Then you can't say who it was, and you can't lock out only one of them.
3. **Nobody checks `aud`.** Then a token for the smallest program opens the biggest one.
4. **`usePlaintext()` stays in, "only for now".** Look at it once more before you go live.
5. **Certificates run out.** Ours are good for 90 days. Write it into your calendar, or let a program renew them. This has already stopped very big companies.

## Check your understanding
<!-- bite: 6ea69f62-1cbd-50b7-a3bd-3f8160bafc45 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5d4376d5" -->
   `kitchen-tv` sends a good token and calls `GetContact`. What does it get?

   - [ ] `UNAUTHENTICATED`
   - [x] `PERMISSION_DENIED`
   - [ ] `NOT_FOUND`
   - [ ] The address

   <details><summary>Answer</summary>

   We know who it is, but it may only read the menu.

   </details>

2. <!-- q: mcq id="43fb1f3d" -->
   Somebody steals the whole folder `keys/callers` from the app. What can they do with it?

   - [ ] Call the app as notifications
   - [ ] Read all tokens
   - [ ] Make new keys for us
   - [x] Nothing

   <details><summary>Answer</summary>

   Only public keys are in there. You can check a signature with them, but not make one.

   </details>

3. <!-- q: open id="bc85dd03" -->
   Why does the token not say what `notifications` may do?

   <details><summary>Answer</summary>

   It signs its token itself. If it's broken into, the thief would simply write more rights into it. So the app has the list.

   </details>

4. <!-- q: exact id="51458c11" answer="120" -->
   A token is good for 60 seconds, and our check allows clocks to be wrong by up to 60 seconds. For how many seconds after it was made can a thief use it at most? Write only the number.

   <details><summary>Answer</summary>

   60 seconds, and 60 more for the clocks: 120.

   </details>

## Practice
<!-- bite: 0a0bdb93-7f1e-5ab9-87b2-d8663db95c3e -->

1. Add a third program, `kitchen-tv`, with a key of its own. It may read the menu. Show that it can't read contacts.
2. Change the key of `notifications` without stopping the app for good. Which files do you change, and in which order? (The app reads the folder only when it starts.)
3. Choose two lines from the table in step 6. Write down what you expect, and then do it. Were you right?

**Done when** a call without a token gets nothing, `notifications` still gets its addresses, and the log says who has read which contact.

## Before moving on
<!-- bite: 87b20feb-7940-54b0-83f2-fda60f08941e -->

Our two programs now know each other. They wait only for a short time, they don't push somebody who's down, and they ask for papers.

But what does Bayo's phone see of all this? It should know only one address, and not which program does what. And each program shouldn't have to check his login, count his requests and add headers all over again.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/072-api-gateway|API Gateway: One Front Door]]. One door for all, and the work at the door is done only once.

## Related
<!-- bite: fb6164f8-b6ae-58ca-9758-5754f621e9bc -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/070-calling-services-safely-2|Previous: Calling Other Services Safely 2]]
- [[backend/frameworks/express/07-more-than-one-service/069-calling-services-safely-3|The same lesson in Express]]. There, the caller writes the scopes into its token. We keep them in the app on purpose

## About this lesson
<!-- bite: 497dd74a-1597-4be8-a875-a314e42a4d58 -->

- **Run:** 2026-12-26, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6, Valkey and OpenSSL. 376 tests in the app and 95 in `notifications` pass, and the checks against the running programs too. Tried: wrong keys, no TLS, and a certificate that is too old. Not tried: new keys while both programs run, and a service mesh.
- **Level:** Advanced. Lesson 71, part 3 of 3 on calling other services safely, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers tokens between programs, rights for each method, mTLS with Boot's bundles, and breaking things on purpose.
