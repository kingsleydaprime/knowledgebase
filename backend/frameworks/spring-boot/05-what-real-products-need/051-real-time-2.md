---
id: c42edd4b-abb8-41cf-b135-8a25b9f2f7ae
---

# Real-time Updates 2: Logins, Many Servers and Customers

**When an app runs several times, the news has to reach every copy, because each copy knows only its own screens.**

## Before you start
<!-- bite: f97bf861-002a-4637-b670-18c8ae60f385 -->

You should have the kitchen stream from [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|Real-time Updates 1]], and the second Redis (the one on port 6381 that never throws a key away) from [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Open a stream from a browser, without putting a token into an address.
2. Pass news on from one copy of the app to all the others.
3. Let Ada follow her own order, and nobody else's.

## What is still missing
<!-- bite: 8c1055f7-1a2f-4e20-8a33-9634485410e5 -->

Our stream works with `curl`. In real life there are three problems:

1. **The browser can't log in.** A page opens a stream with `new EventSource(address)`. You can give it an address and nothing else. There's no place for our `Authorization` header.
2. **The app may run twice.** The screen is connected to copy A. Paystack's message about Ada's payment reaches copy B. B has no kitchen screen, and A has heard nothing.
3. **Ada has no stream.**

## Think of it like this
<!-- bite: a6bdad56-4616-4aa6-b2b1-4bd702506c87 -->

Mama now has two shops. Each has its own waiters, and a waiter only hears what's shouted in his shop. So Mama makes a WhatsApp group for the shops. Whoever hears some news writes it there, and then somebody in each shop shouts it out loud.

And the ticket? At a party you show your ID once, at the door, and get a paper ticket. It gets you into the hall. Then it's torn, and if somebody finds it on the floor, it's worth nothing.

**Where the picture stops working.** WhatsApp keeps old messages. If your phone was off, you read them later. Redis keeps nothing here. Whoever isn't listening at that moment will never hear it.

## Terms used in this lesson
<!-- bite: 7963fde4-5b84-424a-9d8a-423dee23dbcb -->

1. **`EventSource`**: The part of every browser that opens a stream, reads the messages, and comes back when the connection drops.
2. **Ticket**: A secret that opens one stream, once, within 30 seconds.
3. **Publish and subscribe (pub/sub)**: Somebody sends a message to a **channel**, and everybody who listens to that channel gets it. The sender doesn't know who listens.
4. **`GETDEL`**: A Redis command that reads a key and deletes it in one step.

## Step 1: a ticket for the browser
<!-- bite: b4de57ed-cc81-42b9-ba42-0e39e48ea732 -->

Why don't we just put the access token into the address, like `…/stream?token=eyJ…`? Because addresses get written down everywhere: in the logs of servers, and in the history of the browser. Whoever reads such a log could be Ada for 15 minutes.

So the page does it in two steps:

1. It sends a normal `POST` request, with the token in the header as always, and gets a ticket.
2. It opens the stream with `?ticket=…`.

The ticket may be in a log, too. But by then somebody has used it, so it's worth nothing. `auth/StreamTickets.java`:

```java
package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.util.Optional;

/** A ticket opens one stream, once, and only for a short time. That's why it may be in an address. */
public interface StreamTickets {

    Duration GOOD_FOR = Duration.ofSeconds(30);

    String give(long userId, String path);

    /** Whose ticket this is. Empty if we don't know it, or if it's for another path. Either way it's used up now. */
    Optional<Long> take(String ticket, String path);
}
```

![The page sends a POST with its normal token and gets a ticket for one stream. It opens the stream with the ticket in the address. Redis reads the ticket and deletes it in one step. If somebody uses the same ticket again, or after 30 seconds, or for another stream, the answer is 401.](../../../images/sb9-ticket.svg)

## Step 1: where the tickets are
<!-- bite: be48fb81-1a3c-4168-befa-4970bb040bdc -->

Copy A may give the ticket, and copy B may get it back. So they belong in a Redis. But in which one? The first one throws keys away when it's full, and then a screen would be refused for no reason. So we take the second one, where the wrong passwords are counted.

So far, `RedisBuckets` had that connection for itself. We move it into its own class, `shared/SafeRedis.java`:

```java
package com.mamaput.mamaput.shared;

import io.lettuce.core.resource.ClientResources;
import io.lettuce.core.resource.Delay;
import java.time.Duration;
import org.springframework.beans.factory.DisposableBean;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Profile;
import org.springframework.data.redis.connection.lettuce.LettuceClientConfiguration;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

/** The Redis that never throws a key away. The other one, for copies, belongs to RedisCache. */
@Component
@Profile("postgres")
public class SafeRedis implements DisposableBean {

    // When Redis is away, look for it every second. By itself, the client waits longer each time, up to 30 seconds.
    private final ClientResources resources =
            ClientResources.builder().reconnectDelay(Delay.constant(Duration.ofSeconds(1))).build();
    private final LettuceConnectionFactory connection;
    private final StringRedisTemplate commands;

    public SafeRedis(@Value("${mama.put.limits-redis-url}") String url) {
        connection = new LettuceConnectionFactory(LettuceConnectionFactory.createRedisConfiguration(url),
                LettuceClientConfiguration.builder().clientResources(resources)
                        .commandTimeout(Duration.ofMillis(200)).build());
        connection.afterPropertiesSet();
        connection.start();
        commands = new StringRedisTemplate(connection);
    }

    public LettuceConnectionFactory connection() {
        return connection;
    }

    public StringRedisTemplate commands() {
        return commands;
    }

    @Override
    public void destroy() {
        connection.destroy();
        resources.shutdown();
    }
}
```

**Why every second?** Without that line, the Redis client waits longer after each try: 1 second, 2, 4, 8, and in the end 30. Redis was back, and our kitchen still got no tickets for half a minute.

In `shared/RedisBuckets.java`, the connection, its settings and `destroy` go away. This is what's left at the top:

```java
    private final StringRedisTemplate redis;
    private final TokenBuckets own = new TokenBuckets();   // what this copy of the app has allowed

    public RedisBuckets(SafeRedis redis) {
        this.redis = redis.commands();
```

Now the tickets, `auth/RedisStreamTickets.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.SafeRedis;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataAccessException;
import org.springframework.stereotype.Component;

@Component
@Profile("postgres")
public class RedisStreamTickets implements StreamTickets {

    private final SafeRedis redis;
    private final SecureRandom random = new SecureRandom();

    public RedisStreamTickets(SafeRedis redis) {
        this.redis = redis;
    }

    @Override
    public String give(long userId, String path) {
        byte[] bytes = new byte[24];
        random.nextBytes(bytes);
        String ticket = Base64.getUrlEncoder().encodeToString(bytes);
        try {
            redis.commands().opsForValue().set("ticket:" + ticket, userId + " " + path, GOOD_FOR);
        } catch (DataAccessException ex) {
            throw new NoTicketsException();
        }
        return ticket;
    }

    @Override
    public Optional<Long> take(String ticket, String path) {
        String found;
        try {
            found = redis.commands().opsForValue().getAndDelete("ticket:" + ticket);   // one step, so it works once
        } catch (DataAccessException ex) {
            throw new NoTicketsException();
        }
        if (found == null || !found.endsWith(" " + path)) {
            return Optional.empty();
        }
        return Optional.of(Long.valueOf(found.substring(0, found.indexOf(' '))));
    }
}
```

**Why one step?** If we first read the ticket and then deleted it, 20 people could all read it before the first one deletes it. We tried it, and all 20 got in.

**Why is the path in there?** Then a ticket for order 42 doesn't open order 43.

## Step 1: tickets without Redis
<!-- bite: c0cee797-617f-42c8-b27b-15cadd4fce90 -->

`auth/InMemoryStreamTickets.java`, for when you run the app without PostgreSQL:

```java
package com.mamaput.mamaput.auth;

import java.time.Clock;
import java.time.Instant;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

@Component
@Profile("!postgres")
public class InMemoryStreamTickets implements StreamTickets {

    private record Ticket(long userId, String path, Instant end) {
    }

    private final Map<String, Ticket> tickets = new ConcurrentHashMap<>();
    private final Clock clock;

    public InMemoryStreamTickets(Clock clock) {
        this.clock = clock;
    }

    @Override
    public String give(long userId, String path) {
        Instant now = clock.instant();
        tickets.values().removeIf(ticket -> !now.isBefore(ticket.end()));   // nobody used these in time
        String ticket = UUID.randomUUID().toString();
        tickets.put(ticket, new Ticket(userId, path, now.plus(GOOD_FOR)));
        return ticket;
    }

    @Override
    public Optional<Long> take(String ticket, String path) {
        return Optional.ofNullable(tickets.remove(ticket))
                .filter(found -> clock.instant().isBefore(found.end()) && found.path().equals(path))
                .map(Ticket::userId);
    }
}
```

And two errors, `auth/BadTicketException.java` and `auth/NoTicketsException.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadTicketException extends ApiException {

    public BadTicketException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-ticket", "This ticket is used, too old or for something else. Ask for a new one.");
    }
}
```

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NoTicketsException extends ApiException {

    public NoTicketsException() {
        super(ErrorKind.BUSY, "no-tickets", "We can't open streams right now. Try again in a moment.");
    }
}
```

## Step 1: the route for tickets
<!-- bite: 180a5ce5-2046-4bd3-805a-66a5796b9b79 -->

`auth/TicketRequest.java`. Only our two kinds of streams are allowed:

```java
package com.mamaput.mamaput.auth;

import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;

/** Which stream do you want to open? */
public record TicketRequest(
        @NotNull(message = "path is required")
        @Pattern(regexp = "/kitchen/orders/stream|/orders/\\d{1,18}/stream", message = "there's no such stream")
        String path) {
}
```

`auth/TicketView.java`:

```java
package com.mamaput.mamaput.auth;

public record TicketView(String ticket, long expiresIn) {
}
```

`auth/StreamTicketsController.java`:

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Streams")
@RestController
public class StreamTicketsController {

    private final StreamTickets tickets;

    public StreamTicketsController(StreamTickets tickets) {
        this.tickets = tickets;
    }

    @Operation(summary = "A ticket for a browser, which can't send a token when it opens a stream")
    @PostMapping("/stream-tickets")
    @ResponseStatus(HttpStatus.CREATED)
    @RequiresLogin
    public Envelope<TicketView> give(AuthUser currentUser, @Valid @RequestBody TicketRequest input) {
        String ticket = tickets.give(currentUser.id(), input.path());
        return new Envelope<>(new TicketView(ticket, StreamTickets.GOOD_FOR.toSeconds()), null);
    }
}
```

We don't ask here whether this person may see that stream. Why not? Because we ask when the stream is opened. The ticket only says who you are.

## Step 2: let the ticket in
<!-- bite: b86aa08d-a793-41b6-be7e-f407fe8a3ea4 -->

The login filter gets a second way in. In `auth/AuthenticateFilter.java`, the constructor takes the `StreamTickets` as well, and then:

```java
    protected void doFilterInternal(HttpServletRequest request,
                                    HttpServletResponse response,
                                    FilterChain chain) throws ServletException, IOException {
        String header = request.getHeader("Authorization");
        if (header != null) {
            authenticate(request, header);
        } else if (request.getMethod().equals("GET") && request.getRequestURI().endsWith("/stream")
                && request.getParameter("ticket") != null) {
            authenticateByTicket(request);
        }
        chain.doFilter(request, response);
```

```java
    private void authenticate(HttpServletRequest request, String header) {
        if (!header.startsWith("Bearer ") || header.length() == "Bearer ".length()) {
            request.setAttribute(AUTH_FAILURE, "bad-authorization-header");
            return;
        }
        try {
            AuthUser claims = accessTokens.verify(header.substring("Bearer ".length()));
            letIn(request, Optional.of(claims.id()), "invalid-token");
        } catch (InvalidTokenException ex) {
            request.setAttribute(AUTH_FAILURE, "invalid-token");
        }
    }
```

```java
    private void authenticateByTicket(HttpServletRequest request) {
        letIn(request, tickets.take(request.getParameter("ticket"), request.getRequestURI()), "bad-ticket");
    }
```

```java
    private void letIn(HttpServletRequest request, Optional<Long> userId, String otherwise) {
        Optional<User> row = userId.flatMap(users::findById);
        if (row.isEmpty()) {
            request.setAttribute(AUTH_FAILURE, otherwise);
            return;
        }
        // The role comes from the freshly read row, not from the token's claim.
        request.setAttribute(CURRENT_USER, new AuthUser(row.get().id(), row.get().role()));
    }
```

After this filter, nobody can see the difference between a ticket and a token any more. The gate checks the permission as always, and so a customer with a real ticket for the kitchen still gets `403`.

In `auth/GateInterceptor.java`, there's one more thing that can go wrong:

```java
            throw switch ((String) failure) {
                case "bad-authorization-header" -> new BadAuthorizationHeaderException();
                case "bad-ticket" -> new BadTicketException();
                default -> new InvalidTokenException();
            };
```

## Step 3: tell all copies
<!-- bite: 02804c3b-5dd8-44bb-a1f4-b75549640a68 -->

`kitchen/RedisNews.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.shared.SafeRedis;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.DisposableBean;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.connection.MessageListener;
import org.springframework.data.redis.connection.SubscriptionListener;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Tells every copy of the app which order changed. Each copy tells its own screens. */
@Component
@Profile("postgres")
public class RedisNews implements MessageListener, SubscriptionListener, DisposableBean {

    private static final Logger LOG = LoggerFactory.getLogger(RedisNews.class);
    private static final String CHANNEL = "orders-changed";

    private final SafeRedis redis;
    private final Screens screens;
    private final RedisMessageListenerContainer container = new RedisMessageListenerContainer();
    private volatile boolean stopped;

    public RedisNews(SafeRedis redis, Screens screens) {
        this.redis = redis;
        this.screens = screens;
        container.setConnectionFactory(redis.connection());
        container.addMessageListener(this, ChannelTopic.of(CHANNEL));   // one line to Redis, however many screens
        container.afterPropertiesSet();
    }

    @EventListener(ApplicationReadyEvent.class)
    public void listen() {
        Thread.startVirtualThread(() -> {   // the app starts without Redis, too
            while (!stopped) {
                try {
                    container.start();
                    return;   // from now on, the container comes back by itself
                } catch (RuntimeException ex) {
                    LOG.warn("Redis doesn't answer, so we only hear our own news. We try again in 5 seconds.");
                    container.stop();   // without this, the next start does nothing, and says nothing
                    pause();
                }
            }
        });
    }

    private static void pause() {
        try {
            Thread.sleep(5000);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        }
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        try {
            redis.commands().convertAndSend(CHANNEL, String.valueOf(change.orderId()));
        } catch (DataAccessException ex) {
            LOG.warn("Redis can't pass on that order {} changed: {}", change.orderId(), ex.getClass().getSimpleName());
            screens.orderChanged(change.orderId());   // at least the screens that are connected to us
        }
    }

    @Override
    public void onMessage(Message message, byte[] pattern) {
        screens.orderChanged(Long.parseLong(new String(message.getBody())));
    }

    /** False as long as Redis hasn't answered. Then the news of the other copies doesn't reach us. */
    public boolean listening() {
        return container.isListening();
    }

    /** Also runs when the connection is back after a break. Redis kept nothing for us, so everybody starts over. */
    @Override
    public void onChannelSubscribed(byte[] channel, long count) {
        LOG.info("listening to {}", CHANNEL);
        screens.startOver();
    }

    @Override
    public void destroy() throws Exception {
        stopped = true;
        container.destroy();
    }
}
```

1. **Only the number of the order goes through Redis.** Each copy looks the order up itself. So there's no name or price in Redis, and nobody can get something old.
2. **One line for each copy of the app**, not for each screen. With 3 copies and 10 screens, Redis sends each message 3 times, and each copy passes it on to its own screens.
3. **When Redis is away**, we tell at least our own screens. The payment itself doesn't fail because of it.
4. **When Redis is back**, we don't know what we've missed. So `onChannelSubscribed` gives everybody the whole list again.
5. **`container.stop()` before the next try.** We found this one the hard way. After a start that failed, `start()` simply did nothing. There was no error, and there was no news either.

The background worker is the same program, so it tells the others, too. Until now, when *it* found a payment that Paystack had forgotten to tell us about, no screen heard of it.

![Paystack's message reaches copy B, which has no kitchen screen. B saves the payment and then sends the number of the order to the channel orders-changed. Redis passes it on to A, B and C, one line each. A tells its 5 screens, B its 3, and C its 2.](../../../images/sb9-pubsub.svg)

## Step 3: what changes around it
<!-- bite: 40cd5499-5dce-45a5-8f41-a5ebf5c4e841 -->

Without PostgreSQL there's only one copy, and no Redis. `kitchen/LocalNews.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.orders.OrderChanged;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Without PostgreSQL the orders are in this one program's memory, so nobody else has screens for them. */
@Component
@Profile("!postgres")
public class LocalNews {

    private final Screens screens;

    public LocalNews(Screens screens) {
        this.screens = screens;
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        screens.orderChanged(change.orderId());
    }
}
```

In `kitchen/Screens.java`, `orderChanged` isn't a listener any more. It just gets the number. And there's a second method:

```java
    public void orderChanged(long orderId) {
        screens.forEach(screen -> screen.tell(orderId));
    }
```

```java
    /** We may have missed something, so every screen gets its whole list again. */
    public void startOver() {
        screens.forEach(Screen::startOver);
    }
```

## Step 4: a stream for Ada
<!-- bite: 6a87c201-70a0-4f68-8e40-0f2238578574 -->

Her phone is a screen, too. It only wants to hear about one order. Three methods in `kitchen/Screens.java` take the place of `open`:

```java
    /** For the wall in the kitchen: all orders to cook. */
    public SseEmitter openKitchen(AuthUser actor) {
        return open(actor, most, orderId -> true, () -> orders.toCook(actor));
    }
```

```java
    /** For the phone of the customer: this one order. A tenth of the places always stays free for the kitchen. */
    public SseEmitter openOrder(AuthUser actor, long orderId) {
        orders.get(actor, orderId);   // 404 if it's somebody else's
        return open(actor, most * 9 / 10, changed -> changed == orderId, () -> List.of(orders.get(actor, orderId)));
    }
```

```java
    private SseEmitter open(AuthUser actor, int places, LongPredicate wanted, Supplier<List<Order>> allOrders) {
        long theirs = screens.stream().filter(screen -> screen.ownerId() == actor.id()).count();
        if (screens.size() >= places || theirs >= MOST_PER_PERSON) {
            throw new TooManyScreensException();   // each one costs memory, and that's not endless
        }
        SseEmitter emitter = new SseEmitter(life.toMillis());
        Screen screen = new Screen(actor.id(), wanted, emitter, ping,
                () -> allOrders.get().stream().map(this::view).toList(),
                orderId -> view(orders.get(actor, orderId)));
        emitter.onTimeout(emitter::complete);
        emitter.onCompletion(screen::close);
        screens.add(screen);   // first we listen, and only then the thread looks into the database
        Thread.startVirtualThread(() -> {
            try {
                screen.run();
            } finally {
                screens.remove(screen);
            }
        });
        return emitter;
    }
```

At the top of the class:

```java
    private static final int MOST_PER_PERSON = 10;
```

1. **`orders.get(actor, orderId)`** is the check that we've had since Authorization 2. If it's somebody else's order, the answer is `404`.
2. **At most 10 for one person.** Otherwise somebody could open 500 streams and take every place.
3. **A tenth is always kept for the kitchen.** On a busy Friday, 450 phones may be connected. The cook must still get in.

In `kitchen/Screen.java`, the constructor takes two more things, and `tell` asks first:

```java
    Screen(long ownerId, LongPredicate wanted, SseEmitter emitter, Duration ping,
           Supplier<Object> allOrders, LongFunction<Object> oneOrder) {
        this.ownerId = ownerId;
        this.wanted = wanted;
        this.emitter = emitter;
        this.ping = ping;
        this.allOrders = allOrders;
        this.oneOrder = oneOrder;
        startOver();
```

```java
    /** Never waits. If this screen is far behind, it gets the whole list again instead. */
    synchronized void tell(long orderId) {
        if (wanted.test(orderId) && !news.offer(orderId)) {
            startOver();
        }
    }
```

It also gets the two fields, `private final long ownerId;` and `private final LongPredicate wanted;`, and a method `ownerId()` that gives the first one back.

`KitchenController` now has a stream for customers in it, so we call it `kitchen/StreamsController.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Tag(name = "Streams")
@RestController
public class StreamsController {

    private final Screens screens;

    public StreamsController(Screens screens) {
        this.screens = screens;
    }

    @Operation(summary = "The orders to cook, and then every change, for as long as you stay connected")
    @GetMapping(path = "/kitchen/orders/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public ResponseEntity<SseEmitter> streamAll(AuthUser currentUser) {
        return stream(screens.openKitchen(currentUser));
    }

    @Operation(summary = "One order, and then every change of it")
    @GetMapping(path = "/orders/{orderId}/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @RequiresLogin
    public ResponseEntity<SseEmitter> streamOne(AuthUser currentUser, @PathVariable long orderId) {
        return stream(screens.openOrder(currentUser, orderId));
    }

    private static ResponseEntity<SseEmitter> stream(SseEmitter emitter) {
        return ResponseEntity.ok()
                .header("X-Accel-Buffering", "no")   // tells nginx to pass each line on at once
                .body(emitter);
    }
}
```

## Step 5: the page
<!-- bite: b298ae2e-f80a-4c60-95d9-425cd7cc87cf -->

Spring Boot shows every file in `src/main/resources/static/` to the browser. So this page is our kitchen screen, `static/kitchen.html`:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Mama Put: the kitchen</title>
<style>
  body { font: 1.3rem system-ui; max-width: 34rem; margin: 2rem auto; padding: 0 1rem; }
  li { display: flex; justify-content: space-between; padding: .7rem 0; border-top: 1px solid #ccc; }
  ul { padding: 0; } input, button { font: inherit; }
</style>

<h1>To cook</h1>
<p id="state">Please log in.</p>
<form id="login">
  <input name="email" type="email" placeholder="Email" required>
  <input name="password" type="password" placeholder="Password" required>
  <button>Log in</button>
</form>
<ul id="list"></ul>

<script>
  const PATH = '/kitchen/orders/stream';
  const byId = (id) => document.getElementById(id);
  const orders = new Map();
  let tokens, stream, lastSign;

  async function post(path, body, headers = {}, method = 'POST') {
    const answer = await fetch(path, { method, body: JSON.stringify(body),
      headers: { 'Content-Type': 'application/json', ...headers } });
    if (!answer.ok) throw new Error(`${path} says ${answer.status}`);
    return (await answer.json()).data;
  }

  async function withLogin(path, body, method) {
    if (Date.now() > tokens.until) keep(await post('/auth/refresh', { refreshToken: tokens.refreshToken }));
    return post(path, body, { Authorization: `Bearer ${tokens.accessToken}` }, method);
  }

  function keep(answer) {   // a new token a minute before the old one ends
    tokens = { ...answer, until: Date.now() + (answer.expiresIn - 60) * 1000 };
  }

  async function connect() {
    try {
      const { ticket } = await withLogin('/stream-tickets', { path: PATH });   // a new one each time
      stream = new EventSource(`${PATH}?ticket=${ticket}`);
    } catch (error) {
      return comeBack();
    }
    lastSign = Date.now();
    stream.addEventListener('ping', () => { lastSign = Date.now(); });
    stream.addEventListener('all-orders', (event) => {
      orders.clear();   // what we knew before may be wrong by now
      JSON.parse(event.data).forEach(put);
      show('Connected');
    });
    stream.addEventListener('order', (event) => { put(JSON.parse(event.data)); show('Connected'); });
    stream.onerror = comeBack;
  }

  function comeBack() {
    stream?.close();   // or the browser tries again with the old ticket
    stream = null;
    show('Not connected. Trying again…');
    setTimeout(connect, 3000);
  }

  setInterval(() => {   // two pings are missing, so there's nobody at the other end
    if (stream && Date.now() - lastSign > 60_000) comeBack();
  }, 5000);

  function put(order) {
    if (order.status === 'pending') orders.set(order.id, order);
    else orders.delete(order.id);
  }

  function show(state) {
    byId('state').textContent = state;
    byId('list').replaceChildren(...[...orders.values()].map((order) => {
      const line = document.createElement('li');
      line.append(`${order.id}: ${order.quantity} × ${order.dish}`);   // text, never HTML
      const ready = document.createElement('button');
      ready.textContent = 'Ready';
      ready.onclick = () => withLogin(`/orders/${order.id}/status`, { status: 'ready' }, 'PATCH')
        .catch((error) => show(error.message));
      line.append(ready);
      return line;
    }));
  }

  byId('login').onsubmit = async (event) => {
    event.preventDefault();
    try {
      keep(await post('/auth/login', Object.fromEntries(new FormData(event.target))));
      event.target.hidden = true;
      connect();
    } catch (error) {
      show(error.message);
    }
  };
</script>
```

1. **A new ticket each time.** By itself, `EventSource` would come back to the same address. But that ticket is used. So on an error we close it, wait for 3 seconds, and start again with a new one.
2. **`orders.clear()`** when the whole list comes. We trust it more than what we knew before.
3. **We watch the pings.** If the Wi-Fi dies, the browser may not notice it for many minutes, because it's only waiting. When there was no sign for a minute, we connect again.
4. **`line.append(text)`** and never `innerHTML`. If somebody calls a dish `<script>`, the page shows just that word.

![The kitchen page in Firefox. It says "To cook" and "Connected", and shows two orders: 1, two plates of jollof rice, and 2, one plate of beans and plantain. Each one has a button that says "Ready".](../../../images/sb9-kitchen-page.png)

## Step 6: the tests
<!-- bite: 67cb5a67-7e61-45a9-bbc0-c6f3f7f3d3e5 -->

`auth/StreamTicketsTest.java` runs against the real second Redis:

```java
package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.SafeRedis;
import java.time.Duration;
import java.util.Optional;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class StreamTicketsTest {

    private static final String KITCHEN = "/kitchen/orders/stream";

    private final SafeRedis redis = new SafeRedis(
            System.getenv().getOrDefault("TEST_LIMITS_REDIS_URL", "redis://localhost:6381"));
    private final FakeClock clock = new FakeClock();

    @AfterEach
    void cleanUp() {
        redis.destroy();
    }

    private StreamTickets tickets(String kind) {
        return kind.equals("redis") ? new RedisStreamTickets(redis) : new InMemoryStreamTickets(clock);
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void aTicketWorksOnce(String kind) {
        StreamTickets tickets = tickets(kind);
        String ticket = tickets.give(7, KITCHEN);
        assertEquals(Optional.of(7L), tickets.take(ticket, KITCHEN));
        assertEquals(Optional.empty(), tickets.take(ticket, KITCHEN));
        assertEquals(Optional.empty(), tickets.take("made-up", KITCHEN));
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void aTicketForOneOrderOpensNoOther(String kind) {
        StreamTickets tickets = tickets(kind);
        String ticket = tickets.give(7, "/orders/42/stream");
        assertEquals(Optional.empty(), tickets.take(ticket, "/orders/43/stream"));
        assertEquals(Optional.empty(), tickets.take(tickets.give(7, "/orders/42/stream"), KITCHEN));
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void twentyAtOnceAndOneGetsIn(String kind) {
        StreamTickets tickets = tickets(kind);
        String ticket = tickets.give(7, KITCHEN);
        AtomicInteger in = new AtomicInteger();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                threads.submit(() -> tickets.take(ticket, KITCHEN).ifPresent(user -> in.incrementAndGet()));
            }
        }
        assertEquals(1, in.get());
    }

    @Test
    void afterThirtySecondsItIsWorthNothing() {
        StreamTickets memory = tickets("memory");
        String ticket = memory.give(7, KITCHEN);
        clock.forward(Duration.ofSeconds(30));
        assertEquals(Optional.empty(), memory.take(ticket, KITCHEN));

        String inRedis = tickets("redis").give(7, KITCHEN);
        long seconds = redis.commands().getExpire("ticket:" + inRedis);
        assertTrue(seconds > 25 && seconds <= 30, seconds + " seconds");
    }

    @Test
    void withoutRedisWeSaySo() {
        SafeRedis nobody = new SafeRedis("redis://localhost:1");
        try {
            assertThrows(NoTicketsException.class, () -> new RedisStreamTickets(nobody).give(7, KITCHEN));
        } finally {
            nobody.destroy();
        }
    }
}
```

## Step 6: the tests for Ada's stream
<!-- bite: 88c5c31e-3ebf-4c4c-af82-9b56ac41f9bb -->

`kitchen/OrderStreamTest.java`:

```java
package com.mamaput.mamaput.kitchen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.StreamTickets;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.Transactions;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** Ada follows her own order, with a ticket and with a real Redis. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = {
        "mama.put.screen-ping=100ms", "mama.put.most-screens=20",
        "mama.put.limits-redis-url=${TEST_LIMITS_REDIS_URL:redis://localhost:6381}"})
@ActiveProfiles("postgres")
class OrderStreamTest {

    @LocalServerPort
    int port;

    @Autowired
    OrdersService orders;

    @Autowired
    StreamTickets tickets;

    @Autowired
    Screens screens;

    @Autowired
    RedisNews news;

    @Autowired
    Transactions transactions;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    AuthUser bayo;
    AuthUser cook;
    long dishId;
    Order adas;
    Order bayos;

    @BeforeEach
    void bothOrder() throws InterruptedException {
        for (int i = 0; i < 200 && !news.listening(); i++) {
            Thread.sleep(50);   // on a busy computer, the first try can fail, and the next one comes 5 seconds later
        }
        ada = testUsers.add(Role.CUSTOMER);
        bayo = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Order stream rice', 1000, 10) RETURNING id", Long.class);
        adas = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        bayos = orders.place(bayo, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
    }

    @AfterEach
    void cleanUp() throws InterruptedException {
        for (int i = 0; i < 100 && screens.count() > 0; i++) {
            Thread.sleep(50);   // the next test wants all places
        }
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private Listener withTicket(AuthUser user, String path) throws Exception {
        return new Listener(port, path + "?ticket=" + tickets.give(user.id(), path), null);
    }

    private static String path(Order order) {
        return "/orders/" + order.id() + "/stream";
    }

    private void pay(Order order) {
        transactions.inTransaction(() -> orders.markPaid(order.id(), order.totalNaira()));
    }

    @Test
    void adaHearsAboutHerOrderAndNoOther() throws Exception {
        try (Listener phone = withTicket(ada, path(adas))) {
            assertTrue(phone.message().startsWith("all-orders [{\"id\":" + adas.id() + ","));
            pay(bayos);
            String other = phone.message();
            while (other.startsWith("order {\"id\":" + adas.id() + ",")) {
                other = phone.message();   // the news that she ordered can come late, and even twice
            }
            assertEquals("nothing", other);
            pay(adas);
            orders.changeStatus(cook, adas.id(), "ready");
            String last = phone.message();   // two changes this close together may both show the newest state
            if (last.contains("pending")) {
                last = phone.message();
            }
            assertTrue(last.startsWith("order {\"id\":" + adas.id() + ",") && last.contains("\"status\":\"ready\""), last);
        }
    }

    @Test
    void aTicketOpensOnlyWhatItsOwnerMaySee() throws Exception {
        String path = path(adas);
        try (Listener spy = withTicket(bayo, path)) {
            assertEquals(404, spy.response.statusCode());
        }
        try (Listener customer = withTicket(ada, "/kitchen/orders/stream")) {
            assertEquals(403, customer.response.statusCode());
        }
        try (Listener nobody = new Listener(port, path + "?ticket=made-up", null)) {
            assertEquals(401, nobody.response.statusCode());
            assertTrue(nobody.next().contains("bad-ticket"));
        }
        String ticket = tickets.give(ada.id(), path);
        try (Listener first = new Listener(port, path + "?ticket=" + ticket, null);
             Listener second = new Listener(port, path + "?ticket=" + ticket, null)) {
            assertEquals(200, first.response.statusCode());
            assertEquals(401, second.response.statusCode());
        }
    }

    @Test
    void customersCannotTakeEveryPlace() throws Exception {
        List<Listener> open = new ArrayList<>();
        try {
            for (AuthUser user : List.of(ada, bayo)) {   // 20 places: 18 for customers, and 10 for one person
                for (int i = 0; i < 10; i++) {
                    open.add(withTicket(user, path(user == ada ? adas : bayos)));
                }
            }
            assertEquals(18, open.stream().filter(phone -> phone.response.statusCode() == 200).count());
            open.add(withTicket(cook, "/kitchen/orders/stream"));
            assertEquals(200, open.getLast().response.statusCode());
        } finally {
            open.forEach(Listener::close);
        }
    }

    @Test
    void onePersonGetsTenPlaces() throws Exception {
        List<Listener> open = new ArrayList<>();
        try {
            for (int i = 0; i < 11; i++) {
                open.add(withTicket(ada, path(adas)));
            }
            assertEquals(503, open.removeLast().response.statusCode());
            assertTrue(open.stream().allMatch(phone -> phone.response.statusCode() == 200));
        } finally {
            open.forEach(Listener::close);
        }
    }
}
```

Some old tests change a little:

1. `RedisBucketsTest`: one `SafeRedis` takes the place of its own connection, and both `RedisBuckets` get it.
2. `ScreenTest`: `new Screen(1, orderId -> orderId != 13, emitter, …)`. So this screen doesn't want to hear about order 13, and it takes 101 orders to fill the queue.
3. `MenuControllerTest`: a `@MockitoBean StreamTickets`, because the login filter needs it.
4. `RouteAuditTest` and `OpenApiContractTest`: 55 routes. `POST /stream-tickets` and `GET /orders/{orderId}/stream` need a login.
5. `PermissionsTableTest`: two more rows.

`KitchenStreamTest` stays as it is. It runs without Redis, so now it also shows that our own screens hear the news then.

## Trying it
<!-- bite: b8a34f11-6799-4034-a85c-4a0c5ba36df0 -->

Start both Redis servers and the app. Log in as somebody from the staff on `http://localhost:8080/kitchen.html`. Now pay an order. It's on the page.

Then start the app a second time on another port, with the same settings:

```bash
SERVER_PORT=8082 java -jar target/mama-put-0.0.1-SNAPSHOT.jar
```

Open the page of the second one, and pay again through the first. Both pages show it.

This is what we saw when we stopped the second Redis and started it again:

| What we did | The screen |
|---|---|
| Started the app without this Redis | gets the list (with a token, because there are no tickets) |
| "Ready" on the same copy | hears it |
| Started Redis | gets the whole list again after 3 seconds |
| Stopped Redis, and "ready" on the same copy | hears it |
| Started Redis again | gets the whole list again after 1 second |

We also stopped the app while the page was open in Firefox. It said "Not connected. Trying again…", and when the app was back, so was the page. Nobody had to touch it.

## Your project so far
<!-- bite: e1eb90c4-12b6-40e9-a816-09b2c742ab6d -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── auth/
│   │   ├── StreamTickets · RedisStreamTickets · InMemoryStreamTickets        ← NEW
│   │   ├── StreamTicketsController · TicketRequest · TicketView              ← NEW
│   │   ├── BadTicketException · NoTicketsException                           ← NEW
│   │   └── AuthenticateFilter · GateInterceptor      ← a ticket is a login, too
│   ├── kitchen/
│   │   ├── RedisNews · LocalNews                     ← NEW
│   │   ├── StreamsController.java                    ← was KitchenController
│   │   └── Screens · Screen                          ← one order, places for the kitchen
│   └── shared/
│       ├── SafeRedis.java                            ← NEW
│       └── RedisBuckets.java                         ← uses it
├── main/resources/static/kitchen.html                ← NEW
└── test/java/com/mamaput/mamaput/
    └── auth/StreamTicketsTest · kitchen/OrderStreamTest                      ← NEW
```

## Common pitfalls
<!-- bite: 661bb652-85ea-42de-8109-89f33a3b76c1 -->

1. **A token in an address.** It ends up in logs, and it's good for 15 minutes.
2. **Letting `EventSource` come back alone.** It uses the old ticket again, and gets `401`.
3. **News only in the memory of one copy.** On your laptop all is well. With two copies, half of the orders don't show up.
4. **Believing that pub/sub keeps messages.** After a break, start over with the whole list.
5. **Many tabs.** With the older HTTP/1.1, a browser opens only 6 connections to one address at a time, and each open stream takes one. In the seventh tab, nothing loads any more. HTTP/2 doesn't have this limit.

## Check your understanding
<!-- bite: b96d16bd-3a3e-4f6f-bba9-096842ac55ee -->

Try each one before you open the answer.

1. <!-- q: open id="3de553e7" -->
   The screen is connected to copy A, and Paystack's message reaches copy B. How does the order get to the screen?

   <details><summary>Answer</summary>

   B saves the payment. After the commit it sends the number of the order to the channel. A listens to it, and puts the number into the queue of each of its screens. The screen's thread looks the order up and sends it.

   </details>

2. <!-- q: mcq id="c9541765" -->
   Why does the browser need a ticket?

   - [x] `EventSource` can't send our `Authorization` header, and a token doesn't belong in an address
   - [ ] Streams don't need a login
   - [ ] The token is too long for an address
   - [ ] The login filter is too slow for streams

   <details><summary>Answer</summary>

   `EventSource` only takes an address. A ticket may be in there, because it's worth nothing after the first use.

   </details>

3. <!-- q: exact id="a0b4c489" answer="4" -->
   The app runs 4 times. 40 screens are connected. An order changes. How many times does Redis send the message?

   <details><summary>Answer</summary>

   **4** times, once to each copy of the app. The copies pass it on to the 40 screens.

   </details>

4. <!-- q: mcq id="54119c6c" -->
   Two tabs open a stream with the same ticket at the same moment. What happens?

   - [x] One gets in, and the other one gets `401`
   - [ ] Both get in
   - [ ] Nobody gets in
   - [ ] The second one waits for 30 seconds

   <details><summary>Answer</summary>

   Redis reads and deletes the ticket in one step. So only one of them can get it.

   </details>

5. <!-- q: mcq id="41c83cd5" -->
   The second Redis is away for five minutes. What happens to a screen that is already connected?

   - [x] It hears what its own copy of the app changes, and gets the whole list when Redis is back
   - [ ] It's disconnected at once
   - [ ] It hears everything, because PostgreSQL passes the news on
   - [ ] It hears nothing, and those orders never show up

   <details><summary>Answer</summary>

   Each copy still tells its own screens. What it missed from the others comes with the whole list, as soon as it can listen again.

   </details>

6. <!-- q: open id="b1f7f27c" -->
   Ada asks for a ticket for `/kitchen/orders/stream`, and she gets one. Is that a mistake? What happens when she uses it?

   <details><summary>Answer</summary>

   It's no mistake. The ticket only says who she is. When she opens the stream, the gate asks for the permission, and the answer is `403`.

   </details>

7. <!-- q: exact id="c5a4e17e" answer="360" -->
   Another shop sets `mama.put.most-screens` to 400. How many customers can be connected to one copy of its app at the same time, if each has one phone?

   <details><summary>Answer</summary>

   A tenth is kept for the kitchen: 400 × 9 ÷ 10 = **360**.

   </details>

## Practice
<!-- bite: 93d6b1c2-a046-4031-a1a5-561d202f4785 -->

1. Make a page for Ada, `static/order.html?id=42`. Start from the kitchen page. It shows one line, and it stops when her order is `collected`.
2. Take `container.stop()` out and start the app without the second Redis. Start Redis after ten seconds. What does the page show when you pay through the other copy? Put it back.
3. Put `<b>rice</b>` into the name of a dish and look at the kitchen page. Why is it not bold?

**Done when** an order that's paid through one copy of the app shows up on a page of the other one, a used ticket gets `401`, and Ada can't open Bayo's stream.

## Before moving on
<!-- bite: b63e3a58-641a-4170-a1f2-1872649b9e59 -->

The kitchen and the customers hear everything as it happens, no matter which copy of the app they're connected to.

But they only listen. Mama now has riders, and they stand in front of the wrong gate and want to ask: "Is it the blue one?" Ada wants to answer. For that, both sides have to talk.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|WebSockets 1]]. A chat between Ada and her rider.

## Related
<!-- bite: 77021c82-c9a7-4cc5-85fb-a387918ee5bf -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|Previous: Real-time Updates 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]]: the second Redis, and why it never throws a key away
- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]]: why somebody else's order is "not found"

## About this lesson
<!-- bite: 61c29238-8a05-4411-9b71-946c7b17ace0 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey 9.0.9 (a free copy of Redis). All tests pass. Two copies of the app ran at the same time, and the Redis was stopped and started again. The page was opened, clicked and photographed in a real Firefox without a window. We broke it on purpose ten times (a ticket for any path, a ticket that works twice, read and then delete, a ticket without an end, a screen that hears all orders, customers take every place, one person takes every place, somebody else's order, told before the commit, silent without Redis), and the tests noticed each one. Not tried: a phone, Wi-Fi that really dies, three copies of the app, and the limit of 6 connections, which is what browsers are known to do.
- **Level:** Advanced. Lesson 51, part 2 of 2 on real-time updates, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers one-use tickets, Redis pub/sub between copies of the app, starting over after a break, a stream for each customer, and a page with `EventSource`.
