---
id: f54cc127-a0a0-4174-98bf-7256ab2fff5b
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is a connection that stays open and lets both sides talk whenever they want.**

## Before you start
<!-- bite: 9c484d5c-7522-4c3b-9d6e-21de900dd87c -->

You should have the tickets from [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]], the locked order from [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions 2]], and the rule that somebody else's order is "not found" from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]].

After this lesson you will be able to:

1. Open a WebSocket, and decide who may use it before it opens.
2. Keep each message once, in the right order, even if it was sent twice.
3. Notice a phone that's gone without a word.

## What is still missing
<!-- bite: 8817a267-216b-41ea-8427-0e4ffa36f6eb -->

Tunde, the rider, stands in front of two gates with Ada's rice. Mama gave him Ada's number, but Ada doesn't answer calls from strangers.

So they need a chat. Our streams can't do that, because in a stream only the server talks. Ada could send a normal request for each message, and listen to a stream for the answers. That works. But a chat goes back and forth all the time, and there's something made for it: the WebSocket.

It starts as an ordinary `GET` request that says: "Can we change to a WebSocket?" The server answers `101`, which means yes. From then on it's no longer HTTP. It's one open line, and each side sends small messages when it likes.

## Think of it like this
<!-- bite: 4d58d93f-6619-4f57-bee7-d7a126b30739 -->

A normal request is a letter: you write, you get one answer, done. A stream is a radio: it talks, and you listen. A WebSocket is a phone call. Both can speak at any time, also at once.

And on a phone call you sometimes ask: "Hello? Are you still there?" We'll need that, too.

**Where the picture stops working.** On a phone call, what you said is gone when the line breaks. Our messages are in the database first. Whoever calls again gets what they missed.

## Terms used in this lesson
<!-- bite: adbb9b65-5dff-4b2e-86d1-0b0e19ed4c9c -->

1. **Upgrade** (or **handshake**): The first request, in which the phone asks to change from HTTP to a WebSocket.
2. **Ping and pong**: "Are you still there?" and "Yes." These are part of WebSockets. A browser answers a ping by itself, and your page doesn't see it.
3. **Close code**: The number that says why a connection was closed. We use `1001` (going away), `1007` (that makes no sense), `1008` (you may not do this) and `1011` (our mistake).
4. **Origin**: The website that a page came from. The browser puts it into each upgrade, and the page can't change it.
5. **Client id**: A name that the phone gives to each message. If the same message comes again, we recognise it.

## Step 1: riders and chats
<!-- bite: ca1af398-e98a-4994-99cd-c148fb2f0a84 -->

In `pom.xml`:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-websocket</artifactId>
</dependency>
```

`db/migration/V019__riders_and_chat.sql`:

```sql
ALTER TABLE users DROP CONSTRAINT users_role_check;
ALTER TABLE users ADD CONSTRAINT users_role_check CHECK (role IN ('customer', 'staff', 'admin', 'rider'));

ALTER TABLE orders ADD COLUMN rider_id bigint REFERENCES users (id);   -- empty until Mama sends somebody

CREATE TABLE chat_messages (
    order_id  bigint      NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    number    integer     NOT NULL,                       -- 1, 2, 3 … in each chat
    sender_id bigint      NOT NULL REFERENCES users (id),
    rider_id  bigint      REFERENCES users (id),          -- who was bringing the order then
    client_id text        NOT NULL,                       -- the phone's own name for this message
    text      text        NOT NULL CHECK (length(text) BETWEEN 1 AND 1000),
    sent_at   timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (order_id, number),
    UNIQUE (order_id, sender_id, client_id)               -- so nothing is kept twice
);
```

A chat has no table of its own. It belongs to an order, so the number of the order is the number of the chat.

Now the changes in Java:

1. `auth/Role.java`: a fourth role, `RIDER("rider")`.
2. `admin/RoleChange.java`: the pattern is `customer|staff|admin|rider`, and the message is "role must be customer, staff, admin or rider".
3. `orders/Order.java` gets one more field at the end:

```java
package com.mamaput.mamaput.orders;

import java.time.OffsetDateTime;

public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt, Long customerId, OffsetDateTime paidAt, Long riderId) {
}
```

Wherever we make an `Order` from an old one, the last value is `order.riderId()`. A new order gets `null`. The compiler shows you each place. In `PgOrdersRepository.java`, `COLUMNS` ends with `paid_at, rider_id`, and `toOrder` reads one more: `rs.getObject("rider_id", Long.class)`.

What may a rider do? The same as a customer. In `Policy` everybody who isn't staff or admin is one already, so nothing changes there. A rider can be hungry, too.

## Step 1: Mama sends a rider
<!-- bite: ffeeb347-0382-4c35-9a55-57113cffcb0e -->

`OrdersRepository` gets a method `Optional<Order> assignRider(long orderId, long riderId)`. In `PgOrdersRepository.java`:

```java
    @Override
    public Optional<Order> assignRider(long orderId, long riderId) {
        List<Order> rows = jdbc.query(
                "UPDATE orders SET rider_id = :riderId WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", orderId, "riderId", riderId),
                (rs, rowNum) -> toOrder(rs));
        return rows.stream().findFirst();
    }
```

And in `InMemoryOrdersRepository.java`:

```java
    @Override
    public synchronized Optional<Order> assignRider(long orderId, long riderId) {
        for (int i = 0; i < orders.size(); i++) {
            Order old = orders.get(i);
            if (old.id() == orderId) {
                orders.set(i, new Order(orderId, old.dishId(), old.quantity(), old.totalNaira(), old.status(),
                        old.createdAt(), old.customerId(), old.paidAt(), riderId));
                return Optional.of(orders.get(i));
            }
        }
        return Optional.empty();
    }
```

`orders/NewRider.java`:

```java
package com.mamaput.mamaput.orders;

import jakarta.validation.constraints.NotNull;

/** Who brings this order? */
public record NewRider(@NotNull(message = "riderId is required") Long riderId) {
}
```

`orders/NotARiderException.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class NotARiderException extends ApiException {

    public NotARiderException(long userId) {
        super(ErrorKind.RULE_BROKEN, "not-a-rider", "User " + userId + " is not one of our riders.");
    }
}
```

`orders/RidersService.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.UsersRepository;
import org.springframework.stereotype.Service;

@Service
public class RidersService {

    private final OrdersRepository orders;
    private final UsersRepository users;
    private final Policy policy;

    public RidersService(OrdersRepository orders, UsersRepository users, Policy policy) {
        this.orders = orders;
        this.users = users;
        this.policy = policy;
    }

    public Order assign(AuthUser actor, long orderId, long riderId) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        users.findById(riderId)
                .filter(user -> user.role() == Role.RIDER)
                .orElseThrow(() -> new NotARiderException(riderId));
        return orders.assignRider(orderId, riderId).orElseThrow(() -> new OrderNotFoundException(orderId));
    }
}
```

`orders/RidersController.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Orders")
@RestController
public class RidersController {

    private final RidersService riders;

    public RidersController(RidersService riders) {
        this.riders = riders;
    }

    @Operation(summary = "Send a rider with this order, or another one than before")
    @PostMapping("/orders/{orderId}/rider")
    @RequiresPermission(Action.ORDER_UPDATE_STATUS)
    public Envelope<Order> assign(AuthUser currentUser, @PathVariable long orderId,
                                  @Valid @RequestBody NewRider input) {
        return new Envelope<>(riders.assign(currentUser, orderId, input.riderId()), null);
    }
}
```

## Step 2: keep each message once
<!-- bite: b7ebb4ff-b91e-4146-a1a4-6adf97174641 -->

Ada's phone sends "Blue gate". Our server keeps it. Then her connection breaks before she sees that it arrived. What should her phone do? It has to send it again, because maybe it never arrived. So the same message can come twice, and we should keep it once.

That's what the client id is for. The phone makes one up for each message, and uses the same one when it sends it again. The database has a rule for it: `UNIQUE (order_id, sender_id, client_id)`.

![Ada sends c1, and it becomes message 7. Her connection breaks before she sees it, so her phone sends c1 again. We know c1 from Ada, so nothing happens. Tunde also uses the name c1, but he's somebody else, so his becomes message 8.](../../../images/sb9-resend.svg)

`chat/ChatMessage.java`:

```java
package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;

public record ChatMessage(long orderId, int number, long senderId, String clientId, String text,
                          OffsetDateTime sentAt) {
}
```

`chat/ChatRepository.java`:

```java
package com.mamaput.mamaput.chat;

import java.util.List;

public interface ChatRepository {

    /**
     * Gives the message the next number of this chat and keeps it. If the phone sent it before, nothing happens.
     * The order must be locked, or two messages could get the same number.
     */
    void save(long orderId, long senderId, Long riderId, String clientId, String text);

    /**
     * The next messages after this number, oldest first. With a riderId, only what this rider may see:
     * not what was written while somebody else was bringing the order. Without one (null), everything.
     */
    List<ChatMessage> after(long orderId, int number, int limit, Long riderId);
}
```

`chat/PgChatRepository.java`:

```java
package com.mamaput.mamaput.chat;

import java.sql.Types;
import java.time.OffsetDateTime;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.MapSqlParameterSource;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgChatRepository implements ChatRepository {

    private final NamedParameterJdbcTemplate jdbc;

    public PgChatRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public void save(long orderId, long senderId, Long riderId, String clientId, String text) {
        jdbc.update("""
                INSERT INTO chat_messages (order_id, number, sender_id, rider_id, client_id, text)
                SELECT :orderId, coalesce(max(number), 0) + 1, :senderId, :riderId, :clientId, :text
                FROM chat_messages WHERE order_id = :orderId
                ON CONFLICT (order_id, sender_id, client_id) DO NOTHING""",
                new MapSqlParameterSource("orderId", orderId).addValue("senderId", senderId)
                        .addValue("riderId", riderId, Types.BIGINT)   // may be null, and Map.of can't have that
                        .addValue("clientId", clientId).addValue("text", text));
    }

    @Override
    public List<ChatMessage> after(long orderId, int number, int limit, Long riderId) {
        return jdbc.query("""
                SELECT order_id, number, sender_id, client_id, text, sent_at FROM chat_messages
                WHERE order_id = :orderId AND number > :number
                AND (:riderId IS NULL OR rider_id IS NULL OR rider_id = :riderId)
                ORDER BY number LIMIT :limit""",
                new MapSqlParameterSource("orderId", orderId).addValue("number", number).addValue("limit", limit)
                        .addValue("riderId", riderId, Types.BIGINT),
                (rs, rowNum) -> new ChatMessage(rs.getLong("order_id"), rs.getInt("number"), rs.getLong("sender_id"),
                        rs.getString("client_id"), rs.getString("text"), rs.getObject("sent_at", OffsetDateTime.class)));
    }
}
```

The number is the highest one so far, plus 1. `DO NOTHING` takes care of a message that we have already.

**What if Ada and Tunde write at the same moment?** Both would read "the highest is 8", and both would want to be 9. That's why the comment says that the order must be locked. The next step does it.

Without PostgreSQL, `chat/InMemoryChatRepository.java`:

```java
package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryChatRepository implements ChatRepository {

    private record Kept(ChatMessage message, Long riderId) {
    }

    private final List<Kept> messages = new ArrayList<>();

    @Override
    public synchronized void save(long orderId, long senderId, Long riderId, String clientId, String text) {
        List<ChatMessage> chat = messages.stream().map(Kept::message)
                .filter(message -> message.orderId() == orderId).toList();
        if (chat.stream().noneMatch(old -> old.senderId() == senderId && old.clientId().equals(clientId))) {
            messages.add(new Kept(new ChatMessage(orderId, chat.size() + 1, senderId, clientId, text,
                    OffsetDateTime.now()), riderId));
        }
    }

    @Override
    public synchronized List<ChatMessage> after(long orderId, int number, int limit, Long riderId) {
        return messages.stream()
                .filter(kept -> riderId == null || kept.riderId() == null || kept.riderId().equals(riderId))
                .map(Kept::message)
                .filter(message -> message.orderId() == orderId && message.number() > number)
                .limit(limit)
                .toList();
    }
}
```

## Step 3: who may write and read
<!-- bite: ab97e6fd-ef6c-41d9-8697-0153b9b7b020 -->

`chat/ChatChanged.java`:

```java
package com.mamaput.mamaput.chat;

/** There's something new in the chat of this order. */
public record ChatChanged(long orderId) {
}
```

`chat/ChatOverException.java`:

```java
package com.mamaput.mamaput.chat;

/** The order is collected, so there's nothing left to talk about. */
public class ChatOverException extends RuntimeException {

    public ChatOverException(long orderId) {
        super("The chat of order " + orderId + " is over.");
    }
}
```

`chat/ChatService.java`:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import java.util.Optional;
import org.springframework.context.ApplicationEventPublisher;
import org.springframework.stereotype.Service;

@Service
public class ChatService {

    static final int PAGE = 50;

    private final ChatRepository messages;
    private final OrdersRepository orders;
    private final Transactions transactions;
    private final ApplicationEventPublisher news;

    public ChatService(ChatRepository messages, OrdersRepository orders, Transactions transactions,
                       ApplicationEventPublisher news) {
        this.messages = messages;
        this.orders = orders;
        this.transactions = transactions;
        this.news = news;
    }

    /** Only the customer and the rider of this order. Not even Mama: what they write is between those two. */
    public void check(AuthUser actor, long orderId) {
        check(actor, orderId, orders.findById(orderId));
    }

    private static Order check(AuthUser actor, long orderId, Optional<Order> order) {
        return order.filter(found -> isIt(actor, found.customerId()) || isIt(actor, found.riderId()))
                .orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    /** One of those two, and the order isn't collected yet. */
    private static Order checkOpen(AuthUser actor, long orderId, Optional<Order> order) {
        Order found = check(actor, orderId, order);
        if (found.status().equals("collected")) {
            throw new ChatOverException(orderId);
        }
        return found;
    }

    private static boolean isIt(AuthUser actor, Long userId) {
        return userId != null && userId == actor.id();
    }

    public void send(AuthUser actor, long orderId, String clientId, String text) {
        transactions.inTransaction(() -> {
            Order order = checkOpen(actor, orderId, orders.findByIdForUpdate(orderId));   // locked: one after the other
            messages.save(orderId, actor.id(), order.riderId(), clientId, text);
            news.publishEvent(new ChatChanged(orderId));   // it's told after the commit
            return null;
        });
    }

    /** At most 50. Whoever gets 50 asks again. */
    public List<ChatMessage> after(AuthUser actor, long orderId, int number) {
        Order order = checkOpen(actor, orderId, orders.findById(orderId));   // each time, because things change
        boolean customer = isIt(actor, order.customerId());
        return messages.after(orderId, number, PAGE, customer ? null : actor.id());
    }
}
```

1. **Only two people get in.** For everybody else there's no such order. That's true for Mama's staff, too. What Ada and Tunde write is between those two.
2. **`findByIdForUpdate` locks the order.** You know it from the transactions. The second message waits until the first one is kept, and then it reads 9 and becomes 10.
3. **The chat ends when the order is collected.** Then there's nothing left to talk about, and Tunde can't write to Ada a month later.
4. **`ChatChanged` says only "there's something new".** It doesn't carry the message.

### How a replaced rider can read on

Our first version of this chat had this mistake. It checked the rider once, when he connected:

| Time | What happens |
|---|---|
| 12:00 | Tunde connects. Is he the rider of order 42? Yes. His phone goes on the list for this chat |
| 12:05 | His tyre is flat. Mama sends Bola. The order now says "rider: Bola" |
| 12:06 | Ada writes "My flat is number 7". It goes to every phone on the list, and Tunde's is still there |

Nobody took his phone off the list, because nobody asked again. He can read everything until he closes the page.

The fix has two parts:

1. **Ask each time.** `after` and `send` look at the order again, every time. At 12:06 the answer for Tunde is no, and his line is closed before he gets a single word more.
2. **Remember who it was for.** Each message keeps the `rider_id` of the rider at that moment. Bola gets only what was written since he took over, and what Ada wrote before there was any rider. What she wrote to Tunde stays between her and Tunde.

The same mistake is waiting wherever a connection stays open for long. "He was allowed when he came in" doesn't mean "he's allowed now".

## Step 4: what a phone may say
<!-- bite: 9e2f043f-8176-43d1-8fdf-0fcb7085bdb7 -->

In HTTP, the address says what you want. In a WebSocket there are no addresses, just texts. So we need our own rules for them. Each text is JSON, and its `type` says what it is:

```json
{"type": "send", "clientId": "3f1c0a52", "text": "Blue gate"}
```

`chat/FromPhone.java`:

```java
package com.mamaput.mamaput.chat;

import com.fasterxml.jackson.annotation.JsonSubTypes;
import com.fasterxml.jackson.annotation.JsonTypeInfo;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/** Everything that a phone may say. "type" says which kind it is. */
@JsonTypeInfo(use = JsonTypeInfo.Id.NAME, property = "type")
@JsonSubTypes(@JsonSubTypes.Type(value = FromPhone.Send.class, name = "send"))
public sealed interface FromPhone {

    record Send(@NotNull @Pattern(regexp = "[A-Za-z0-9-]{1,64}") String clientId,
                @NotBlank @Size(max = 1000) @Pattern(regexp = "[^\\x00]*") String text) implements FromPhone {
    }
}
```

`@JsonTypeInfo` tells Jackson to look at `type` and make the right record. For any other type there's an error. `sealed` means that there are no other kinds, so a `switch` can cover them all.

What the phone gets, `chat/ToPhone.java`:

```java
package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;

/** What a phone gets. "mine" and "clientId" tell it that its own message has arrived. */
public record ToPhone(String type, int number, boolean mine, String clientId, String text, OffsetDateTime sentAt) {

    static ToPhone of(ChatMessage message, long readerId) {
        return new ToPhone("message", message.number(), message.senderId() == readerId, message.clientId(),
                message.text(), message.sentAt());
    }
}
```

There's no extra answer like "message received". Ada's own message comes back to her with a number, and with the client id that her phone gave it. Then her phone knows that it's safe.

## Step 5: one phone, one thread
<!-- bite: 3561939c-66e8-4a17-bba9-2cf36b025fd2 -->

Have you ever seen the answer above the question in a chat? Let's see how that can happen.

### How message 8 overtakes message 7

The obvious way is: whoever gets a message keeps it in the database, and then sends it to the phones. Our first version did that. Ada and Tunde write at nearly the same moment, and each message has its own thread:

| Ada's thread | Tunde's thread | Ada's phone shows |
|---|---|---|
| locks the order | waits | |
| keeps her message as number 7, and lets the lock go | | |
| (the computer lets it rest for a moment) | keeps his message as number 8 | |
| | sends 8 | 8 |
| sends 7 | | 8, 7 |

The database did nothing wrong. The numbers are right. But the lock only covers the keeping, and not the sending. After it, there's a race, and the thread with 7 can lose.

You can see it yourself. Put this into `Overtake.java`, anywhere, and run it with `java Overtake.java`:

```java
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.concurrent.Executors;

public class Overtake {

    static final Object ORDER = new Object();   // stands for the locked order
    static int number;

    public static void main(String[] args) {
        List<Integer> phone = Collections.synchronizedList(new ArrayList<>());   // what the phone gets
        try (var threads = Executors.newFixedThreadPool(2)) {
            for (int i = 0; i < 10_000; i++) {
                threads.submit(() -> {
                    int mine;
                    synchronized (ORDER) {
                        mine = ++number;   // keep the message. The numbers are right
                    }
                    phone.add(mine);       // send it. The lock is gone, so another thread can be faster
                });
            }
        }
        int overtaken = 0;
        for (int i = 1; i < phone.size(); i++) {
            if (phone.get(i) < phone.get(i - 1)) {
                overtaken++;
            }
        }
        System.out.println(overtaken + " of 10000 messages came after a later one");
    }
}
```

We ran it five times, and it said 15, 18, 21, 25 and 19. So about one message in 500. On your laptop you'd test the chat, and all would be well. With many people it happens every day.

**Can't we send while we hold the lock?** Then the order would be right. But if Tunde's phone is frozen, sending can take 20 seconds, and all that time Ada can't write.

**Can't the phone sort them by number?** It can, and many apps do. But then 7 jumps in above 8 while Ada is reading. And if 7 never comes, the phone doesn't know what's missing.

### The fix: one thread for each phone

Each phone gets its own thread, and nobody else sends to it. Whoever keeps a message only wakes that thread up. The thread then asks the database: "What comes after the last one I sent?" The database has them in order, so they go out in order. Even if the news of 8 comes before the news of 7, the thread gets both, 7 first.

Here's the little program again, with the fix:

```java
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.Executors;

public class Fixed {

    static final List<Integer> KEPT = new ArrayList<>();   // stands for the database

    public static void main(String[] args) throws InterruptedException {
        List<Integer> phone = new ArrayList<>();
        Thread sender = new Thread(() -> {   // the only one that sends to this phone
            while (phone.size() < 10_000) {
                synchronized (KEPT) {
                    phone.addAll(KEPT.subList(phone.size(), KEPT.size()));   // what comes after the last one?
                }
            }
        });
        sender.start();
        try (var threads = Executors.newFixedThreadPool(2)) {
            for (int i = 0; i < 10_000; i++) {
                threads.submit(() -> {
                    synchronized (KEPT) {
                        KEPT.add(KEPT.size() + 1);   // keep it, and don't send it
                    }
                });
            }
        }
        sender.join();
        int overtaken = 0;
        for (int i = 1; i < phone.size(); i++) {
            if (phone.get(i) < phone.get(i - 1)) {
                overtaken++;
            }
        }
        System.out.println(overtaken + " of 10000 messages came after a later one");
    }
}
```

It says `0`, every time.

There's one more reason: two threads must never send to the same phone at the same moment. Spring throws an error then. `chat/Phone.java`:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import java.io.IOException;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.PingMessage;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import tools.jackson.databind.ObjectMapper;

/** One phone in a chat. Its own thread does all the sending, so everything goes out one after the other. */
class Phone {

    private static final Logger LOG = LoggerFactory.getLogger(Phone.class);

    private static final TextMessage PING = new TextMessage("{\"type\":\"ping\"}");

    final AuthUser user;
    final long orderId;
    private final WebSocketSession session;
    private final ChatService chat;
    private final ObjectMapper json;
    private final long pingNanos;
    private final Semaphore news = new Semaphore(1);   // 1, so the thread looks for messages at once
    private int sent;   // the number of the last message that this phone got
    private volatile boolean heard = true;
    private volatile boolean open = true;

    Phone(WebSocketSession session, AuthUser user, long orderId, int after, ChatService chat, ObjectMapper json,
          Duration ping) {
        this.session = session;
        this.user = user;
        this.orderId = orderId;
        this.sent = after;
        this.chat = chat;
        this.json = json;
        this.pingNanos = ping.toNanos();
    }

    /** There may be something new. Never waits. */
    void tell() {
        news.release();
    }

    /** The phone said something, or it answered a ping. So it's alive. */
    void heard() {
        heard = true;
    }

    void close() {
        open = false;
        tell();   // wakes the thread up, so that it can stop
    }

    /** Runs as long as the phone is there. */
    void run() {
        CloseStatus why = CloseStatus.GOING_AWAY;
        try {
            long nextPing = System.nanoTime() + pingNanos;
            while (open) {
                boolean something = news.tryAcquire(nextPing - System.nanoTime(), TimeUnit.NANOSECONDS);
                news.drainPermits();   // told five times? We look once
                if (open && something) {
                    sendNew();
                }
                if (open && System.nanoTime() >= nextPing) {
                    if (!heard) {
                        LOG.debug("no answer to our ping, so this phone is gone");
                        return;
                    }
                    heard = false;
                    session.sendMessage(new PingMessage());   // the phone answers this by itself
                    session.sendMessage(PING);   // and this one is for our page, which can't see the other
                    nextPing = System.nanoTime() + pingNanos;
                }
            }
        } catch (OrderNotFoundException | ChatOverException ex) {
            why = CloseStatus.POLICY_VIOLATION;   // another rider has the order, or it's collected
        } catch (IOException | IllegalStateException ex) {
            LOG.debug("a phone is gone: {}", ex.getMessage());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        } catch (RuntimeException ex) {
            LOG.warn("this phone has to come back", ex);
            why = CloseStatus.SERVER_ERROR;
        } finally {
            hangUp(why);
        }
    }

    private void sendNew() throws IOException {
        List<ChatMessage> next;
        do {
            next = chat.after(user, orderId, sent);
            for (ChatMessage message : next) {
                session.sendMessage(new TextMessage(json.writeValueAsString(ToPhone.of(message, user.id()))));
                sent = message.number();
            }
        } while (next.size() == ChatService.PAGE);
    }

    private void hangUp(CloseStatus why) {
        try {
            session.close(why);
        } catch (IOException | IllegalStateException ex) {
            LOG.debug("it was closed already: {}", ex.getMessage());
        }
    }
}
```

1. **`tell()`** adds a permit to the `Semaphore`. The thread waits for one. When it wakes up, it takes all of them, so five calls make it look once.
2. **It reads from the database** what comes after `sent`, the last number that this phone got. So it always sends in the right order and leaves nothing out.
3. **Every 30 seconds it sends a ping.** If the phone has said nothing by the next one, not even a pong, it's gone. Why do we need this? When Tunde drives into a tunnel, his phone can't say goodbye, and we would keep the line open for a ghost.
4. **The second ping is a normal text.** A page in a browser never sees the real one. But it also wants to know if the server is still there.

It's a virtual thread, so 500 waiting phones cost next to nothing.

## Step 5: the handler
<!-- bite: 5054e98f-b0a6-4df9-8480-7403d8b7f2c5 -->

Spring calls these methods when something happens on a line. `chat/ChatHandler.java`:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import jakarta.validation.Validator;
import java.io.IOException;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.PongMessage;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

/** Spring calls this when a phone connects, says something or goes away. */
@Component
public class ChatHandler extends TextWebSocketHandler {

    private final Map<String, Phone> phones = new ConcurrentHashMap<>();
    private final ChatService chat;
    private final ObjectMapper json;
    private final Validator validator;
    private final Duration ping;

    public ChatHandler(ChatService chat, ObjectMapper json, Validator validator,
                       @Value("${mama.put.chat-ping}") Duration ping) {
        this.chat = chat;
        this.json = json;
        this.validator = validator;
        this.ping = ping;
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) {
        Map<String, Object> known = session.getAttributes();   // from ChatDoor
        Phone phone = new Phone(session, (AuthUser) known.get("user"), (Long) known.get("orderId"),
                (Integer) known.get("after"), chat, json, ping);
        phones.put(session.getId(), phone);
        Thread.startVirtualThread(() -> {
            try {
                phone.run();
            } finally {
                phones.remove(session.getId());
            }
        });
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws IOException {
        Phone phone = phones.get(session.getId());
        if (phone == null) {
            return;   // we've just hung up
        }
        phone.heard();
        try {
            FromPhone said = json.readValue(message.getPayload(), FromPhone.class);
            if (said == null || !validator.validate(said).isEmpty()) {
                session.close(CloseStatus.BAD_DATA);
                return;
            }
            switch (said) {
                case FromPhone.Send send -> chat.send(phone.user, phone.orderId, send.clientId(), send.text().strip());
            }
        } catch (JacksonException ex) {
            session.close(CloseStatus.BAD_DATA);
        } catch (OrderNotFoundException | ChatOverException ex) {
            session.close(CloseStatus.POLICY_VIOLATION);
        }
    }

    @Override
    protected void handlePongMessage(WebSocketSession session, PongMessage message) {
        Phone phone = phones.get(session.getId());
        if (phone != null) {
            phone.heard();
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        Phone phone = phones.get(session.getId());
        if (phone != null) {
            phone.close();
        }
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(ChatChanged change) {
        phones.values().stream().filter(phone -> phone.orderId == change.orderId()).forEach(Phone::tell);
    }

    /** When the order is collected, the chat is over. */
    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        tell(new ChatChanged(change.orderId()));
    }

    public int count() {
        return phones.size();
    }
}
```

1. **`BAD_DATA` is 1007.** Whoever sends nonsense isn't our page. We hang up and keep nothing.
2. **`POLICY_VIOLATION` is 1008.** Somebody else brings the order now, or it's collected.
3. **`tell` runs after the commit.** You know that from the kitchen screens. If it ran earlier, the phone's thread would look too soon and find nothing.
4. **`tell(OrderChanged)`** wakes the phones when the order changes. If it's collected now, their threads notice it and hang up.

A very long text never gets here. Tomcat takes at most 8,192 bytes in one message, and closes the line with `1009`.

## Step 6: the door
<!-- bite: f1936b81-9729-4aae-89ca-380a2eb6079c -->

The gate from the lessons on logins doesn't look at WebSockets, because it's made for the methods of our controllers. If we forget this, everybody is in. So we check it ourselves, while it's still an ordinary request. `chat/ChatDoor.java`:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import jakarta.servlet.http.HttpServletRequest;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.http.HttpStatus;
import org.springframework.http.server.ServerHttpRequest;
import org.springframework.http.server.ServerHttpResponse;
import org.springframework.http.server.ServletServerHttpRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.WebSocketHandler;
import org.springframework.web.socket.server.HandshakeInterceptor;

/** Decides who may connect, while it's still an ordinary request. Our gate doesn't look at WebSockets. */
@Component
public class ChatDoor implements HandshakeInterceptor {

    private static final Pattern PATH = Pattern.compile("/orders/(\\d{1,18})/chat");

    private final ChatService chat;

    public ChatDoor(ChatService chat) {
        this.chat = chat;
    }

    @Override
    public boolean beforeHandshake(ServerHttpRequest request, ServerHttpResponse response,
                                   WebSocketHandler handler, Map<String, Object> attributes) {
        HttpServletRequest http = ((ServletServerHttpRequest) request).getServletRequest();
        Object user = http.getAttribute(AuthenticateFilter.CURRENT_USER);   // our login filter put it there
        if (user == null) {
            return refuse(response, HttpStatus.UNAUTHORIZED);
        }
        Matcher path = PATH.matcher(http.getRequestURI());
        String after = http.getParameter("after");
        if (!path.matches() || (after != null && !after.matches("\\d{1,9}"))) {
            return refuse(response, HttpStatus.BAD_REQUEST);
        }
        long orderId = Long.parseLong(path.group(1));
        try {
            chat.check((AuthUser) user, orderId);
        } catch (OrderNotFoundException ex) {
            return refuse(response, HttpStatus.NOT_FOUND);
        }
        attributes.put("user", user);
        attributes.put("orderId", orderId);
        attributes.put("after", after == null ? 0 : Integer.parseInt(after));
        return true;
    }

    private static boolean refuse(ServerHttpResponse response, HttpStatus status) {
        response.setStatusCode(status);
        return false;
    }

    @Override
    public void afterHandshake(ServerHttpRequest request, ServerHttpResponse response,
                               WebSocketHandler handler, Exception exception) {
        // nothing to do
    }
}
```

Who the user is, we know from our login filter. A page can't send a token here, just like with a stream. So it gets a ticket first. Two small changes allow tickets for a chat:

1. `auth/TicketRequest.java`: the pattern ends with `/orders/\\d{1,18}/(stream|chat)`.
2. `auth/AuthenticateFilter.java`: instead of `endsWith("/stream")` it's now `matches(".*/(stream|chat)")`.

## Step 6: open the chat
<!-- bite: 8a592205-dd81-44f7-83ec-94df3971c5d2 -->

`chat/ChatConfig.java`:

```java
package com.mamaput.mamaput.chat;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.socket.config.annotation.EnableWebSocket;
import org.springframework.web.socket.config.annotation.WebSocketConfigurer;
import org.springframework.web.socket.config.annotation.WebSocketHandlerRegistry;

@Configuration
@EnableWebSocket
public class ChatConfig implements WebSocketConfigurer {

    private final ChatHandler handler;
    private final ChatDoor door;
    private final String[] websites;

    public ChatConfig(ChatHandler handler, ChatDoor door,
                      @Value("${mama.put.allowed-origins}") String[] websites) {
        this.handler = handler;
        this.door = door;
        this.websites = websites;
    }

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        registry.addHandler(handler, "/orders/*/chat").addInterceptors(door).setAllowedOrigins(websites);
    }
}
```

And in `application.properties`:

```properties
mama.put.chat-ping=${CHAT_PING:30s}
```

**Why `setAllowedOrigins`?** Browsers let any website open a WebSocket to any server. There's no rule like the one that stops foreign pages from reading our answers. So the server has to look at the `Origin` itself. Without this line, Spring lets only pages from its own address in. With it, the websites from your `ALLOWED_ORIGINS` may come, too. Our CORS filter sees the same header even earlier and says `403` to a foreign page. The ticket isn't used up by then.

![The phone sends an ordinary GET with a ticket, and asks to change to a WebSocket. A page from a foreign website gets 403. A used ticket gets 401. A stranger to this order gets 404. Whoever passes gets 101, and from then on both sides may talk.](../../../images/sb9-upgrade.svg)

## Step 7: the page
<!-- bite: bf158636-9cee-476c-912d-651e82375552 -->

`src/main/resources/static/chat.html`:

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>Mama Put: the chat</title>
<style>
  body { font: 1.2rem system-ui; max-width: 30rem; margin: 1.5rem auto; padding: 0 1rem; }
  ol { list-style: none; padding: 0; } input, button { font: inherit; }
  li { width: fit-content; max-width: 75%; margin: .4rem 0; padding: .4rem .8rem; border-radius: 1rem; background: #eee; }
  .mine { margin-left: auto; background: #cdeccd; } .waiting { opacity: .5; }
</style>

<h1>Your order <span id="order"></span></h1>
<p id="state">Please log in.</p>
<form id="login">
  <input name="email" type="email" placeholder="Email" required>
  <input name="password" type="password" placeholder="Password" required>
  <button>Log in</button>
</form>
<ol id="list"></ol>
<form id="write" hidden>
  <input name="text" maxlength="1000" placeholder="Write something" autocomplete="off" required>
  <button>Send</button>
</form>

<script>
  const PATH = `/orders/${new URLSearchParams(location.search).get('order')}/chat`;
  const byId = (id) => document.getElementById(id);
  const messages = [];
  const waiting = new Map();   // written, but we haven't seen them come back yet
  let tokens, socket, lastSign;

  async function post(path, body, headers = {}) {
    const answer = await fetch(path, { method: 'POST', body: JSON.stringify(body),
      headers: { 'Content-Type': 'application/json', ...headers } });
    if (!answer.ok) throw new Error(`${path} says ${answer.status}`);
    return (await answer.json()).data;
  }

  function keep(answer) {   // a new token a minute before the old one ends
    tokens = { ...answer, until: Date.now() + (answer.expiresIn - 60) * 1000 };
  }

  async function connect() {
    let ticket;
    try {
      if (Date.now() > tokens.until) keep(await post('/auth/refresh', { refreshToken: tokens.refreshToken }));
      ({ ticket } = await post('/stream-tickets', { path: PATH }, { Authorization: `Bearer ${tokens.accessToken}` }));
    } catch (error) {
      return comeBack();
    }
    const last = messages.at(-1)?.number ?? 0;
    socket = new WebSocket(`${location.origin.replace('http', 'ws')}${PATH}?ticket=${ticket}&after=${last}`);
    lastSign = Date.now();
    socket.onopen = () => { show('Connected'); waiting.forEach(push); };   // maybe the server never got these
    socket.onmessage = (event) => hear(JSON.parse(event.data));
    socket.onclose = (event) => {
      if (event.code === 1008) return show('This chat is over.');
      if (event.code === 1007) waiting.clear();   // the server doesn't want these, so don't send them again
      comeBack();
    };
  }

  function comeBack() {
    if (socket) socket.onopen = socket.onmessage = socket.onclose = null;
    socket?.close();
    socket = null;
    show('Not connected. Trying again…');
    setTimeout(connect, 3000);
  }

  setInterval(() => {   // two pings are missing, so there's nobody at the other end
    if (socket && Date.now() - lastSign > 70_000) comeBack();
  }, 5000);

  function hear(message) {
    lastSign = Date.now();
    if (message.type !== 'message') return;
    if (message.mine) waiting.delete(message.clientId);
    messages.push(message);
    show('Connected');
  }

  function push(text, clientId) {
    if (socket?.readyState === WebSocket.OPEN) socket.send(JSON.stringify({ type: 'send', clientId, text }));
  }

  function show(state) {
    byId('state').textContent = state;
    const line = (text, kind) => {
      const item = document.createElement('li');
      item.className = kind;
      item.textContent = text;   // text, never HTML
      return item;
    };
    byId('list').replaceChildren(...messages.map((message) => line(message.text, message.mine ? 'mine' : '')),
      ...[...waiting.values()].map((text) => line(text, 'mine waiting')));
  }

  byId('order').textContent = new URLSearchParams(location.search).get('order');

  byId('write').onsubmit = (event) => {
    event.preventDefault();
    const text = event.target.text.value.trim();
    if (!text) return;
    const clientId = crypto.randomUUID();
    waiting.set(clientId, text);
    push(text, clientId);
    event.target.reset();
    show(byId('state').textContent);
  };

  byId('login').onsubmit = async (event) => {
    event.preventDefault();
    try {
      keep(await post('/auth/login', Object.fromEntries(new FormData(event.target))));
      event.target.hidden = true;
      byId('write').hidden = false;
      connect();
    } catch (error) {
      show(error.message);
    }
  };
</script>
```

1. **`waiting`** holds what Ada wrote and what hasn't come back yet. It's shown in a lighter colour. When the page connects again, it sends all of them again.
2. **`after=${last}`** says which message the page has already. So it gets only the new ones.
3. **`textContent`** shows a message as text. With `innerHTML`, Tunde could write a piece of a program, and Ada's browser would run it.

`crypto.randomUUID()` only works on `https://` pages and on `localhost`.

## Step 8: a phone for the tests
<!-- bite: a6ed3bd6-bd75-4fe5-a737-bf625162fbb8 -->

Java can open WebSockets, too. `chat/TestPhone.java`:

```java
package com.mamaput.mamaput.chat;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.WebSocket;
import java.net.http.WebSocketHandshakeException;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CompletionException;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** A phone for tests: it connects, writes, and collects what comes in. */
class TestPhone implements AutoCloseable {

    private static final JsonMapper JSON = new JsonMapper();

    private final BlockingQueue<String> heard = new LinkedBlockingQueue<>();
    private final HttpClient client = HttpClient.newHttpClient();
    private final boolean frozen;
    private WebSocket socket;
    int refused;   // the status, if we didn't get in

    TestPhone(int port, String path, String header, String value) {
        this(port, path, header, value, false);
    }

    /** A frozen phone is connected, but it never reads anything. So it never answers a ping either. */
    TestPhone(int port, String path, String header, String value, boolean frozen) {
        this.frozen = frozen;
        try {
            socket = client.newWebSocketBuilder().header(header, value)
                    .buildAsync(URI.create("ws://localhost:" + port + path), new Ear()).join();
        } catch (CompletionException ex) {
            refused = ((WebSocketHandshakeException) ex.getCause()).getResponse().statusCode();
        }
    }

    private class Ear implements WebSocket.Listener {

        private final StringBuilder soFar = new StringBuilder();

        @Override
        public void onOpen(WebSocket webSocket) {
            if (!frozen) {
                webSocket.request(Long.MAX_VALUE);
            }
        }

        @Override
        public CompletionStage<?> onText(WebSocket webSocket, CharSequence data, boolean last) {
            soFar.append(data);
            if (last) {
                heard.add(soFar.toString());
                soFar.setLength(0);
            }
            return null;
        }

        @Override
        public CompletionStage<?> onClose(WebSocket webSocket, int code, String reason) {
            heard.add("closed " + code);
            return null;
        }

        @Override
        public void onError(WebSocket webSocket, Throwable error) {
            heard.add("cut off");
        }
    }

    void raw(String text) {
        socket.sendText(text, true).join();
    }

    void send(String clientId, String text) {
        raw(JSON.writeValueAsString(Map.of("type", "send", "clientId", clientId, "text", text)));
    }

    /** What came in next, or "nothing" after two seconds. */
    String next() throws InterruptedException {
        long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(2);
        while (true) {
            String text = heard.poll(end - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (text == null) {
                return "nothing";
            }
            if (!text.equals("{\"type\":\"ping\"}")) {
                return text;
            }
        }
    }

    /** The next message in short: its number, who wrote it, and the text. */
    String message() throws InterruptedException {
        String text = next();
        if (!text.startsWith("{")) {
            return text;
        }
        JsonNode message = JSON.readTree(text);
        return message.path("number").asInt() + (message.path("mine").asBoolean() ? " me: " : " other: ")
                + message.path("text").asString();
    }

    @Override
    public void close() {
        client.shutdownNow();
    }
}
```

Some old tests change a little:

1. `PermissionsTableTest`: a row for `POST /orders/{orderId}/rider`. No login gets `401`, a customer `403`, staff and admins get in.
2. `RouteAuditTest`: `ORDER_UPDATE_STATUS` has a second route, and there are 56 routes.
3. `OpenApiContractTest`: 56, too. The chat isn't in there, because it's no ordinary route.
4. `PolicyTest`: a rider may do the same as a customer.

## Step 8: the tests
<!-- bite: d8794ecc-a71f-4169-9b0d-2b0c9125a283 -->

`chat/ChatTest.java` uses real connections and the real database:

```java
package com.mamaput.mamaput.chat;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.StreamTickets;
import com.mamaput.mamaput.kitchen.RedisNews;
import com.mamaput.mamaput.orders.NotARiderException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.orders.RidersService;
import com.mamaput.mamaput.shared.Transactions;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** Ada and Tunde talk, over real connections and with a real database. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = {
        "mama.put.chat-ping=300ms",
        "mama.put.limits-redis-url=${TEST_LIMITS_REDIS_URL:redis://localhost:6381}"})
@ActiveProfiles("postgres")
class ChatTest {

    @LocalServerPort
    int port;

    @Autowired
    OrdersService orders;

    @Autowired
    RidersService riders;

    @Autowired
    ChatService chat;

    @Autowired
    ChatHandler handler;

    @Autowired
    Transactions transactions;

    @Autowired
    StreamTickets tickets;

    @Autowired
    RedisNews news;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    AuthUser tunde;
    AuthUser cook;
    long dishId;
    long orderId;
    String path;

    @BeforeEach
    void tundeBringsAdasOrder() throws InterruptedException {
        for (int i = 0; i < 200 && !news.listening(); i++) {
            Thread.sleep(50);   // on a busy computer, the first try can fail, and the next one comes 5 seconds later
        }
        ada = testUsers.add(Role.CUSTOMER);
        tunde = testUsers.add(Role.RIDER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Chat rice', 1000, 10) RETURNING id", Long.class);
        orderId = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString()).id();
        riders.assign(cook, orderId, tunde.id());
        path = "/orders/" + orderId + "/chat";
    }

    @AfterEach
    void cleanUp() throws InterruptedException {
        waitForPhones(0);
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private void waitForPhones(int count) throws InterruptedException {
        for (int i = 0; i < 100 && handler.count() != count; i++) {
            Thread.sleep(50);
        }
        assertEquals(count, handler.count());
    }

    private TestPhone connect(AuthUser user) {
        return connect(user, "");
    }

    private TestPhone connect(AuthUser user, String query) {
        return new TestPhone(port, path + query, "Authorization", testUsers.bearer(user));
    }

    @Test
    void bothHearBoth() throws Exception {
        try (TestPhone adas = connect(ada); TestPhone tundes = connect(tunde)) {
            adas.send("a1", " The gate is on the left ");
            assertEquals("1 me: The gate is on the left", adas.message());
            assertEquals("1 other: The gate is on the left", tundes.message());
            tundes.send("a1", "I'm outside");   // the same name, but it's his
            assertEquals("2 other: I'm outside", adas.message());
            assertEquals("2 me: I'm outside", tundes.message());
        }
    }

    @Test
    void onlyThoseTwoMayConnect() throws Exception {
        AuthUser bayo = testUsers.add(Role.CUSTOMER);
        AuthUser anotherRider = testUsers.add(Role.RIDER);
        for (AuthUser user : List.of(bayo, anotherRider, cook)) {
            try (TestPhone phone = connect(user)) {
                assertEquals(404, phone.refused);
            }
        }
        String mine = "?ticket=" + tickets.give(ada.id(), path);
        try (TestPhone evil = new TestPhone(port, path + mine, "Origin", "https://evil.example");
             TestPhone first = new TestPhone(port, path + mine, "Origin", "https://mamaput.example");
             TestPhone second = new TestPhone(port, path + mine, "Origin", "https://mamaput.example")) {
            assertEquals(List.of(403, 0, 401), List.of(evil.refused, first.refused, second.refused));
        }
        assertThrows(NotARiderException.class, () -> riders.assign(cook, orderId, bayo.id()));
    }

    @Test
    void sentTwiceIsKeptOnce() throws Exception {
        try (TestPhone adas = connect(ada); TestPhone tundes = connect(tunde)) {
            adas.send("a1", "Blue gate");
            adas.send("a1", "Blue gate");
            adas.send("a2", "Hello?");
            assertEquals(List.of("1 other: Blue gate", "2 other: Hello?", "nothing"),
                    List.of(tundes.message(), tundes.message(), tundes.message()));
        }
    }

    @Test
    void everybodyHearsTheSameOrder() throws Exception {
        try (TestPhone adas = connect(ada); TestPhone tundes = connect(tunde)) {
            try (var threads = Executors.newFixedThreadPool(20)) {
                for (int i = 0; i < 60; i++) {
                    AuthUser writer = i % 2 == 0 ? ada : tunde;
                    String id = "m" + i;
                    threads.submit(() -> chat.send(writer, orderId, id, id));
                }
            }
            List<String> right = new ArrayList<>();
            for (int number = 1; number <= 60; number++) {
                right.add(number + ":" + chat.after(ada, orderId, number - 1).getFirst().text());
            }
            for (TestPhone phone : List.of(adas, tundes)) {
                List<String> heard = new ArrayList<>();
                for (int i = 0; i < 60; i++) {
                    heard.add(phone.message().replaceAll(" (me|other): ", ":"));
                }
                assertEquals(right, heard);
            }
        }
    }

    @Test
    void nonsenseEndsTheCall() throws Exception {
        for (String bad : List.of("hello", "null", "{}", "{\"type\":\"pay\"}", "{\"type\":\"send\",\"text\":\"Hi\"}",
                "{\"type\":\"send\",\"clientId\":\"a1\",\"text\":\" \"}",
                "{\"type\":\"send\",\"clientId\":\"a1\",\"text\":\"\\u0000\"}",
                "{\"type\":\"send\",\"clientId\":\"a1\",\"text\":\"" + "a".repeat(1001) + "\"}")) {
            try (TestPhone phone = connect(ada)) {
                phone.raw(bad);
                assertEquals("closed 1007", phone.next(), bad);
            }
        }
        try (TestPhone phone = connect(ada)) {
            phone.raw("a".repeat(9000));
            assertEquals("closed 1009", phone.next());
        }
        assertEquals(List.of(), chat.after(ada, orderId, 0));
    }

    @Test
    void itIsToldAfterTheCommit() throws Exception {
        try (TestPhone phone = connect(ada)) {
            waitForPhones(1);
            transactions.inTransaction(() -> {
                chat.send(tunde, orderId, "t1", "I'm outside");
                pause(300);   // whoever looks now doesn't see it yet
                return null;
            });
            assertEquals("1 other: I'm outside", phone.message());
        }
    }

    private static void pause(long millis) {
        try {
            Thread.sleep(millis);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        }
    }

    @Test
    void whoComesBackGetsWhatHeMissed() throws Exception {
        for (int i = 1; i <= 120; i++) {
            chat.send(ada, orderId, "m" + i, "message " + i);
        }
        try (TestPhone phone = connect(tunde, "?after=9")) {
            for (int i = 10; i <= 120; i++) {
                assertEquals(i + " other: message " + i, phone.message());
            }
            assertEquals("nothing", phone.message());
        }
        try (TestPhone phone = connect(tunde, "?after=nine")) {
            assertEquals(400, phone.refused);
        }
    }

    @Test
    void anotherRiderTakesOver() throws Exception {
        AuthUser bola = testUsers.add(Role.RIDER);
        try (TestPhone tundes = connect(tunde)) {
            chat.send(ada, orderId, "a1", "Blue gate");
            assertEquals("1 other: Blue gate", tundes.message());
            riders.assign(cook, orderId, bola.id());
            chat.send(ada, orderId, "a2", "My flat is number 7");
            assertEquals("closed 1008", tundes.next());
            try (TestPhone bolas = connect(bola)) {
                assertEquals("2 other: My flat is number 7", bolas.message());   // number 1 was for Tunde
            }
        }
        try (TestPhone bolas = connect(bola, "?after=1")) {
            assertEquals("2 other: My flat is number 7", bolas.message());
            riders.assign(cook, orderId, tunde.id());
            bolas.send("b1", "Still here");
            assertEquals("closed 1008", bolas.next());
        }
        assertEquals(2, chat.after(ada, orderId, 0).size());   // that one wasn't kept
    }

    @Test
    void aRiderSeesOnlyWhatWasWrittenForHim() throws Exception {
        AuthUser bola = testUsers.add(Role.RIDER);
        jdbc.update("UPDATE orders SET rider_id = NULL WHERE id = ?", orderId);
        chat.send(ada, orderId, "a1", "Blue gate");   // for whoever comes
        riders.assign(cook, orderId, tunde.id());
        chat.send(tunde, orderId, "t1", "My tyre is flat");
        riders.assign(cook, orderId, bola.id());
        chat.send(ada, orderId, "a2", "Hello Bola");
        try (TestPhone bolas = connect(bola); TestPhone adas = connect(ada)) {
            assertEquals(List.of("1 other: Blue gate", "3 other: Hello Bola", "nothing"),
                    List.of(bolas.message(), bolas.message(), bolas.message()));
            assertEquals(List.of("1 me: Blue gate", "2 other: My tyre is flat", "3 me: Hello Bola"),
                    List.of(adas.message(), adas.message(), adas.message()));
        }
    }

    @Test
    void theChatEndsWhenTheOrderIsCollected() throws Exception {
        jdbc.update("UPDATE orders SET paid_at = now() WHERE id = ?", orderId);
        try (TestPhone adas = connect(ada); TestPhone tundes = connect(tunde)) {
            waitForPhones(2);
            orders.changeStatus(cook, orderId, "ready");
            chat.send(ada, orderId, "a1", "Blue gate");
            assertEquals("1 other: Blue gate", tundes.message());
            assertEquals("1 me: Blue gate", adas.message());
            orders.changeStatus(cook, orderId, "collected");
            assertEquals(List.of("closed 1008", "closed 1008"), List.of(adas.next(), tundes.next()));
        }
        try (TestPhone late = connect(ada)) {
            assertEquals("closed 1008", late.next());   // so the page can say that it's over
        }
        assertThrows(ChatOverException.class, () -> chat.send(tunde, orderId, "t1", "Are you still there?"));
    }

    @Test
    void aPhoneThatDoesNotAnswerIsGone() throws Exception {
        try (TestPhone quiet = connect(ada);
             TestPhone frozen = new TestPhone(port, path, "Authorization", testUsers.bearer(tunde), true)) {
            waitForPhones(2);
            Thread.sleep(1000);   // three pings
            assertEquals(1, handler.count());
            chat.send(ada, orderId, "a1", "Hello?");
            assertEquals("1 me: Hello?", quiet.message());
        }
    }
}
```

`everybodyHearsTheSameOrder` is the hardest one. Twenty threads write 60 messages at the same time. Both phones have to get all of them, with the numbers 1 to 60 in a row.

## Trying it
<!-- bite: a40f7b13-4b55-443a-a106-e0bebfb46ca2 -->

Start PostgreSQL, both Redis servers and the app. You need two accounts, for example Ada's and Tunde's. As an admin, make Tunde a rider with `PATCH /admin/users/{userId}/role`. As a cook, send him with Ada's order:

```bash
curl -X POST localhost:8080/orders/42/rider -H "Authorization: Bearer $COOK" \
  -H 'Content-Type: application/json' -d '{"riderId": 7}'
```

Open `http://localhost:8080/chat.html?order=42` in two windows, one of them private. Log in as Ada in one and as Tunde in the other.

![Ada's page. Tunde wrote: I'm at the gate. Is it the blue one? Ada answered: Yes, the blue one, and then b, on the left, in angle brackets, which the page shows as plain text. Tunde wrote: I see it. Two minutes! Above the messages it says: Writing.](../../../images/sb9-chat-page.png)

The word "Writing…" on top comes in the next lesson.

Here's what we got at the door:

| Who asks | Answer |
|---|---|
| Ada, with a good ticket | `101`, and she's in |
| The same ticket again | `401` |
| A page from `evil.example`, with a good ticket | `403` |
| Bayo, or a cook | `404` |
| Ada, with an ordinary request that isn't an upgrade | `400` |

Then we stopped the app while the page was open, wrote "I'm coming down", and started the app again. The page came back by itself, and Tunde got the message once.

## Your project so far
<!-- bite: 0cc04e12-4046-4c69-acab-c8a313ba3083 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── chat/                                         ← NEW
│   │   ├── ChatConfig · ChatDoor · ChatHandler · Phone
│   │   ├── FromPhone · ToPhone
│   │   ├── ChatService · ChatMessage · ChatChanged · ChatOverException
│   │   └── ChatRepository · PgChatRepository · InMemoryChatRepository
│   ├── orders/
│   │   ├── RidersController · RidersService · NewRider · NotARiderException   ← NEW
│   │   └── Order · OrdersRepository (both kinds)     ← with a rider
│   └── auth/
│       ├── Role.java                                 ← RIDER
│       └── TicketRequest · AuthenticateFilter        ← tickets for a chat
├── main/resources/
│   ├── db/migration/V019__riders_and_chat.sql        ← NEW
│   └── static/chat.html                              ← NEW
└── test/java/com/mamaput/mamaput/
    └── chat/ChatTest · TestPhone                     ← NEW
```

## Common pitfalls
<!-- bite: 51b787af-52b1-4792-94b0-a607687f7e58 -->

1. **Believing that the gate protects a WebSocket.** It doesn't. Check it at the door.
2. **Not looking at the `Origin`.** Then a foreign page can open a chat with whatever login the browser sends along.
3. **Sending from many threads.** You get errors, or message 8 before message 7.
4. **Showing a message before it's kept.** Ada sees it, the database says no, and Tunde never gets it.
5. **No ping.** The dead lines pile up, and nobody notices.
6. **Checking only at the start.** A line can be open for hours. Meanwhile, Mama has sent somebody else.
7. **Believing that right numbers mean the right order.** Keeping and sending are two steps, and between them another message can overtake.

## Check your understanding
<!-- bite: c57d401b-8c1c-4382-ac19-2f228908f6bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f7c1a35" -->
   Why does the chat use a WebSocket, when the kitchen screen uses a stream?

   - [x] In a chat both sides talk all the time, and the kitchen screen only listens
   - [ ] WebSockets are always faster
   - [ ] Streams can't be used by two people
   - [ ] A WebSocket needs no login

   <details><summary>Answer</summary>

   A stream goes in one direction. For the kitchen that's enough, and it's simpler, because it's still HTTP.

   </details>

2. <!-- q: open id="a37117f0" -->
   A page on `evil.example` asks for an upgrade, and it even has a good ticket. What happens?

   <details><summary>Answer</summary>

   The browser adds `Origin: https://evil.example`, and the page can't change that. It isn't on our list, so the answer is `403`. The ticket is still good, because nobody has looked at it yet.

   </details>

3. <!-- q: open id="3a8338f9" -->
   The last message is number 6. Ada sends `c1`, sees nothing, and sends `c1` again. Then Tunde sends his own `c1`. Which numbers are there now?

   <details><summary>Answer</summary>

   Ada's message is 7. The second time, nothing happens. Tunde's is 8, because the rule looks at the sender, too.

   </details>

4. <!-- q: mcq id="c9abd58f" -->
   Ada and Tunde send at the same moment. Why don't both messages get number 9?

   - [x] The order is locked, so the second one waits until the first one is kept
   - [ ] Each phone counts for itself
   - [ ] The client id is the number
   - [ ] Redis gives out the numbers

   <details><summary>Answer</summary>

   `findByIdForUpdate` lets one in at a time. If somebody forgot the lock, the primary key would still say no, and one of the two would get an error.

   </details>

5. <!-- q: mcq id="c03810dd" -->
   We ping every 30 seconds. Tunde's phone answers a ping, and right after that it loses its signal. When do we hang up?

   - [x] After about 60 seconds
   - [ ] At once
   - [ ] After about 30 seconds
   - [ ] Never

   <details><summary>Answer</summary>

   The next ping goes out after 30 seconds, and nobody answers. At the one after that, 60 seconds later, we see that nothing came, and hang up.

   </details>

6. <!-- q: open id="41fbbc57" -->
   A phone comes back with `after=9`. The chat has 75 messages. What does it get, and how many times do we ask the database?

   <details><summary>Answer</summary>

   Messages 10 to 75. We ask twice: 10 to 59 are the first 50, and then 60 to 75. Those are only 16, so that was the end.

   </details>

7. <!-- q: exact id="813c75b7" answer="42" -->
   The last message is number 40. Ada sends `x1`, and sends `x1` again. Tunde sends `x2`. What's the highest number now?

   <details><summary>Answer</summary>

   **42**. Ada's is 41, and Tunde's is 42.

   </details>

8. <!-- q: exact id="d1acb443" answer="8" -->
   A phone connects with `after=2`, and the chat has 10 messages. How many does it get?

   <details><summary>Answer</summary>

   Numbers 3 to 10, so **8**.

   </details>

9. <!-- q: open id="3dcefcd8" -->
   A phone sends a text of 20,000 bytes. What happens to its connection? And what if it connects again and writes a normal message?

   <details><summary>Answer</summary>

   Tomcat takes at most 8,192 bytes and closes the line with `1009`. A new connection knows nothing about that, so the normal message is fine.

   </details>

## Practice
<!-- bite: 7cac802f-c9d8-4228-9136-fd7c35973f77 -->

1. Ada and Tunde quarrel about an order, and Mama wants to help. She may not read their chat, and that should stay so. Plan a second chat for the three of them that Ada or Tunde can open. What does its table need, and who gets in?
2. Take the lock away: use `findById` instead of `findByIdForUpdate` in `send`. Which test fails, and with which error? Put it back.
3. Give `Overtake.java` 20 threads instead of 2. Does it happen more often? Then try to make it happen in `Fixed.java`.

**Done when** two windows can chat, a cook gets `404`, and a message that you write while the app is stopped arrives once after it's back.

## Before moving on
<!-- bite: 4703ee9b-e907-47e0-8ef6-7bc78258312c -->

Ada and Tunde can talk. Each message is kept once and has its number, and whoever comes back gets what's missing.

But only if both are connected to the same copy of the app. Tunde on copy B doesn't wake up Ada's phone on copy A. And what if a phone reads very slowly, or writes a thousand messages a second?

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|WebSockets 2]]. Many copies, slow phones and fast ones.

## Related
<!-- bite: b0dc6140-a5a6-4a63-962d-fe8c8e0e0eb4 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Previous: Real-time Updates 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions 2]]: locking a row
- [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]]: why somebody else's order is "not found"

## About this lesson
<!-- bite: 1f539449-7af9-4d0d-bf19-90cf6766914a -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey 9.0.9 (a free copy of Redis). All tests pass. The page was opened and used in a real Firefox without a window, and the app was stopped and started while it was open. We broke it on purpose fifteen times (no lock, anybody may connect, an old rider reads on, an old rider writes on, a new rider reads what was for the old one, the chat never ends, nobody is told that it ended, kept twice, a dead phone stays, only the first 50 messages, `after` is ignored, nonsense is accepted, no login at the door, anybody can be a rider, told before the commit). The tests missed two of these at first, so we made them stricter, and now they notice each one. Not tried: real phones, a real tunnel, and Safari or Chrome.
- **Level:** Advanced. Lesson 52, part 1 of 2 on WebSockets, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the upgrade, tickets and `Origin`, a message protocol, one thread for each phone, keeping messages once and in order, and pings.
