---
id: f54cc127-a0a0-4174-98bf-7256ab2fff5b
---

# WebSockets 1: A Chat Between Ada and Her Rider

**A WebSocket is one connection that stays open, where either side can send a message at any moment.**

## Before you start
<!-- bite: 9c484d5c-7522-4c3b-9d6e-21de900dd87c -->

You should have the kitchen and customer streams with their one-use tickets from [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]], the actor-first services from [[backend/frameworks/spring-boot/04-who-can-do-what/031-authorization-2|Authorization 2]], and `SELECT ... FOR UPDATE` from [[backend/frameworks/spring-boot/02-the-core-backend/016-transactions-and-isolation-1|Transactions and Isolation 1]].

After this lesson you will be able to:

1. Accept a WebSocket beside Spring MVC, and decide who may connect *before* the upgrade, in a handshake interceptor.
2. Check every message a client sends, with a typed protocol whose records validate themselves.
3. Store each message once, numbered in order, even when a phone sends it twice, and notice dead phones with ping/pong.

## What a WebSocket is
<!-- bite: 90a22b22-b3d5-4f36-8176-74b728dc90e8 -->

Mama now has her own riders. Tunde is outside Ada's estate and can't find the gate. Ada wants to type "the gate is on the left", and see "I'm outside" come back a second later. The kitchen stream only talks one way. What does a conversation need? It starts as an ordinary HTTP request asking to "upgrade"; the server answers `101 Switching Protocols`, and from then on the connection carries small messages, called frames, in both directions, with no more requests and responses. SSE is the server talking and the browser listening. A WebSocket is both talking.

This is part 1 of 2. Here we build the chat on one server: who may connect, the messages, storing them in order, and noticing dead phones. Part 2 spreads it over many servers and handles slow phones and missed messages.

## Where we stopped
<!-- bite: 8817a267-216b-41ea-8427-0e4ffa36f6eb -->

Real-time Updates 1 compared the options and chose SSE for the kitchen, because the kitchen only listens. It said: choose WebSockets when you really need both directions, Ada chatting with her rider, say. That's now.

A chat sends many small messages both ways, each arriving in well under a second. Over SSE, every message from Ada would be a separate `POST` with headers. On a WebSocket it is a few bytes on a connection that is already open.

## Think of it like this
<!-- bite: 4d58d93f-6619-4f57-bee7-d7a126b30739 -->

SSE is the radio in Mama's kitchen. The station talks, everyone listens, and nobody can talk back through the radio. To ask something, you pick up the phone.

A WebSocket is the phone call itself. Once Tunde answers, either of them can speak whenever they like, until one hangs up.

**Where the picture stops working.** On a phone call, you know at once if the line goes dead. A WebSocket can die quietly: Tunde rides under a bridge, his phone loses signal, and our server may not find out for minutes. Step 6 is about noticing.

## Terms used in this lesson
<!-- bite: adbb9b65-5dff-4b2e-86d1-0b0e19ed4c9c -->

1. **Upgrade**: This is the HTTP request that asks to switch the connection to the WebSocket protocol. It carries `Upgrade: websocket` and is answered `101 Switching Protocols` when accepted.
2. **Frame**: This is one WebSocket message on the wire, with a small header saying how long it is and what kind it is — text, ping, pong or close.
3. **Room**: This is the set of connections that should receive the same messages. Here, one room per order: the customer and the rider of that order.
4. **Acknowledgement (ack)**: This is the server's reply "I stored your message, it's number 7", so the phone knows it doesn't need to send it again.
5. **Ping and pong**: These are tiny control frames. The server sends a ping; a live client answers pong automatically at protocol level. No pong means the connection is dead.

## Step 1: riders and chats — migration V019, derived aloud
<!-- bite: ca1af398-e98a-4994-99cd-c148fb2f0a84 -->

The last migration this subject used was `V018__links` (Short Links 1). Lessons 049, 050 and 051 needed none — a local cache, a stream, tickets in Redis — so the next number is **V019**, `src/main/resources/db/migration/V019__riders_and_chat.sql`:

```sql
ALTER TABLE users DROP CONSTRAINT users_role_check;
ALTER TABLE users ADD CONSTRAINT users_role_check
  CHECK (role IN ('customer', 'staff', 'admin', 'rider'));

ALTER TABLE orders ADD COLUMN rider_id bigint REFERENCES users (id);

CREATE TABLE chats (
  order_id bigint  PRIMARY KEY REFERENCES orders (id),
  last_seq integer NOT NULL DEFAULT 0            -- locking this row puts the chat's messages in order
);

CREATE TABLE chat_messages (
  order_id  bigint  NOT NULL REFERENCES chats (order_id),
  seq       integer NOT NULL,
  sender_id bigint  NOT NULL REFERENCES users (id),
  client_id text    NOT NULL CHECK (length(client_id) BETWEEN 1 AND 64),
  body      text    NOT NULL CHECK (length(body) BETWEEN 1 AND 1000),
  sent_at   timestamptz NOT NULL DEFAULT now(),
  PRIMARY KEY (order_id, seq),
  UNIQUE (order_id, sender_id, client_id)        -- a resend is recognised, never stored twice
);
```

Three shapes in the schema carry the lesson. The `chats` row is a lockable counter: `SELECT ... FOR UPDATE` on it serializes numbering *per chat* without serializing the whole app. The unique `(order_id, sender_id, client_id)` is Idempotency 1's key again, minted by the phone per message. And `orders.rider_id` is nullable: most orders have no rider yet, and "no rider" must be a state, not an error.

The Java mirrors it. `Role` gains its fourth constant (the enum and the constraint are one fact in two languages; drift between them is a runtime `Role.of` refusal, named in testing):

```java
    RIDER("rider");
```

`Order` gains the nullable owner-of-the-moment as its last component, both row mappers reading it (existing constructions grow the component in the same change, the interface growing breaks fakes loudly as usual):

```java
public record Order(long id, long dishId, int quantity, int totalNaira, String status,
                    OffsetDateTime createdAt, Long customerId, OffsetDateTime paidAt,
                    Long riderId) {
```

Staff assign a rider. The route reuses `ORDER_UPDATE_STATUS` — argued aloud against a new `RIDER_ASSIGN` action: assigning who fulfils an order is part of updating its fulfilment, by the same reasoning that put status changes under one staff action; if riders ever get their own dispatch desk with different people, that is the day the action splits, and the exhaustive switch will force the policy conversation then. The service checks the rider is a rider (a customer id in the rider slot is a shape error worth a refusal, not a silent assignment):

```java
    public Order assignRider(AuthUser actor, long orderId, long riderId) {
        if (!policy.can(actor, Action.ORDER_UPDATE_STATUS)) {
            throw new NotAllowedException();
        }
        User rider = users.findById(riderId)
                .orElseThrow(() -> new BadRiderException(riderId));
        if (rider.role() != Role.RIDER) {
            throw new BadRiderException(riderId);
        }
        Order assigned = ordersRepository.assignRider(orderId, riderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        return assigned;
    }
```

(`BadRiderException`: kind `INVALID`, code `bad-rider`, "User <id> is not a rider Mama Put knows." — `OrdersService` gains `UsersRepository` appended for the check; hand constructions update. And the chat rule lives in the service, not a new action — the second divergence pinned in this step: Express added a `chat:join` policy entry; this subject's Authorization 2 already teaches that ownership rules needing the loaded row live in the service, so `getForChat` asks the row directly and collapses "not yours" into `404`, exactly as `get` does for orders. No new `Action`, no new policy cells — the pin arithmetic below counts only routes.)

```java
    public Order getForChat(AuthUser actor, long orderId) {
        Order order = ordersRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        boolean theirs = order.customerId() != null
                && order.customerId().longValue() == actor.id();
        boolean riding = order.riderId() != null && order.riderId().longValue() == actor.id();
        if (!theirs && !riding) {
            throw new OrderNotFoundException(orderId);
        }
        return order;
    }
```

Staff aren't in the chat. It is between Ada and Tunde; that's a privacy choice Mama made, and it is written in this method where anyone can see it. The repository's assignment writes the order and creates its chat row together (a crash between the two statements leaves a rider with no chat row — the retry of the same assignment call inserts it, since chat creation is `ON CONFLICT DO NOTHING`; stated, and the same family of gap Background Jobs 2's sweeper-thinking exists for):

```java
    @Override
    public Optional<Order> assignRider(long orderId, long riderId) {
        List<Order> updated = jdbc.query(
                "UPDATE orders SET rider_id = :riderId WHERE id = :orderId RETURNING *",
                Map.of("riderId", riderId, "orderId", orderId), ROW_MAPPER);
        if (updated.isEmpty()) {
            return Optional.empty();
        }
        jdbc.update("INSERT INTO chats (order_id) VALUES (:orderId) ON CONFLICT DO NOTHING",
                Map.of("orderId", orderId));
        return Optional.of(updated.get(0));
    }
```

(in `PgOrdersRepository`; the in-memory twin sets the field on its copy and creates the chat's empty list in the same synchronized method.) The route, in `OrdersController`:

```java
    public record AssignRider(@jakarta.validation.constraints.Positive long riderId) {
    }

    @PostMapping("/{orderId}/rider")
    @RequiresPermission(Action.ORDER_UPDATE_STATUS)
    public Envelope<Order> assignRider(AuthUser currentUser, @PathVariable long orderId,
                                       @Valid @RequestBody AssignRider body) {
        return new Envelope<>(ordersService.assignRider(currentUser, orderId, body.riderId()), null);
    }
```

## Step 2: logging in before the upgrade — the handshake interceptor
<!-- bite: f1936b81-9729-4aae-89ca-380a2eb6079c -->

A browser's `WebSocket` can't send an `Authorization` header, just like `EventSource`. So the chat reuses Real-time Updates 2's answer — an order-carrying one-use ticket — minted after the chat rule:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.kitchen.StreamTickets;
import com.mamaput.mamaput.orders.OrdersService;
import org.springframework.stereotype.Service;

@Service
public class ChatService {

    private final OrdersService orders;
    private final StreamTickets tickets;

    public ChatService(OrdersService orders, StreamTickets tickets) {
        this.orders = orders;
        this.tickets = tickets;
    }

    /** Returns a one-use ticket for this order's chat, or throws the 404 collapse. */
    public String issueTicket(AuthUser actor, long orderId) {
        orders.getForChat(actor, orderId);
        return tickets.issue(actor, orderId);
    }
}
```

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.kitchen.KitchenController;
import com.mamaput.mamaput.shared.Envelope;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ChatController {

    private final ChatService chatService;

    public ChatController(ChatService chatService) {
        this.chatService = chatService;
    }

    public record ChatTicketRequest(@jakarta.validation.constraints.Positive long orderId) {
    }

    @PostMapping("/chat-tickets")
    @RequiresLogin
    public ResponseEntity<Envelope<KitchenController.TicketView>> ticket(
            AuthUser currentUser, @Valid @RequestBody ChatTicketRequest body) {
        String ticket = chatService.issueTicket(currentUser, body.orderId());
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(new Envelope<>(new KitchenController.TicketView(ticket, 30), null));
    }
}
```

Now the Spring divergence this lesson exists to pin. Express received the upgrade on Node's raw HTTP server, where *no* middleware runs — helmet, rate limits, request ids all absent — and hand-wrote the checks on the bare socket. Spring Boot's WebSocket support is a servlet-container endpoint registered through `WebSocketConfigurer`; the handshake arrives as an ordinary HTTP request (servlet *filters* do run: security headers, rate limiting), and the framework offers a named hook exactly where the checks belong: **`HandshakeInterceptor.beforeHandshake`**, which may refuse by returning `false` with a status set on the response, or admit by stashing attributes the handler later reads from the session. The gate interceptor still does not run — handshake handlers are not MVC handler methods — so the checks below are written here by hand, in the hook the framework provides, instead of on a raw socket. That is the honest residue of the Express lesson, kept:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.kitchen.StreamTickets;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.server.ServerHttpRequest;
import org.springframework.http.server.ServerHttpResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.WebSocketHandler;
import org.springframework.web.socket.server.HandshakeInterceptor;
import org.springframework.web.util.UriComponentsBuilder;

@Component
public class ChatHandshakeInterceptor implements HandshakeInterceptor {

    private final StreamTickets tickets;
    private final List<String> allowedOrigins;

    public ChatHandshakeInterceptor(
            StreamTickets tickets,
            @Value("${mama.put.chat-allowed-origins:https://mamaput.example}") List<String> allowedOrigins) {
        this.tickets = tickets;
        this.allowedOrigins = allowedOrigins;
    }

    @Override
    public boolean beforeHandshake(ServerHttpRequest request, ServerHttpResponse response,
                                   WebSocketHandler wsHandler, Map<String, Object> attributes) {
        String origin = request.getHeaders().getOrigin();
        if (origin != null && !allowedOrigins.contains(origin)) {
            response.setStatusCode(HttpStatus.FORBIDDEN);
            return false;
        }
        String ticket = UriComponentsBuilder.fromUri(request.getURI()).build()
                .getQueryParams().getFirst("ticket");
        var stored = tickets.consume(ticket);
        if (stored.isEmpty() || stored.get().orderId() == null) {
            // Missing, spent, expired — or a kitchen-stream ticket carrying no order.
            response.setStatusCode(HttpStatus.UNAUTHORIZED);
            return false;
        }
        attributes.put("userId", stored.get().user().id());
        attributes.put("orderId", stored.get().orderId());
        return true;
    }

    @Override
    public void afterHandshake(ServerHttpRequest request, ServerHttpResponse response,
                               WebSocketHandler wsHandler, Exception exception) {
        // Nothing to do: refusal already happened, admission needs no ceremony.
    }
}
```

Three checks, in order, all before `101`:

1. **The Origin.** A browser always sends the page's origin with a WebSocket request, and — unlike `fetch` — the WebSocket protocol has no CORS: any website can *try* to open a socket to our server from Ada's browser. Refusing unknown origins stops that. A phone app sends no `Origin`, which is why a missing one is allowed; apps are held to the ticket instead. (The registry's own `setAllowedOrigins` is deliberately *not* also set: one check site, reading one property, beats two origin policies drifting apart.)
2. **The ticket.** Consumed here, once, 30 seconds — the same GETDEL door as the streams. A kitchen ticket (no order id) is refused: tickets are minted for one door and spent at that door.
3. **Registration.** Only `/chat` is registered (Step 3), so no other path upgrades at all; the dispatcher answers anything else without a handshake.

Registration is the whole configuration:

```java
package com.mamaput.mamaput.chat;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.socket.config.annotation.EnableWebSocket;
import org.springframework.web.socket.config.annotation.WebSocketConfigurer;
import org.springframework.web.socket.config.annotation.WebSocketHandlerRegistry;

@Configuration
@EnableWebSocket
public class ChatSocketConfig implements WebSocketConfigurer {

    private final ChatHandler handler;
    private final ChatHandshakeInterceptor handshake;

    public ChatSocketConfig(ChatHandler handler, ChatHandshakeInterceptor handshake) {
        this.handler = handler;
        this.handshake = handshake;
    }

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        registry.addHandler(handler, "/chat").addInterceptors(handshake);
    }
}
```

The dependency behind it is one line in `pom.xml` — argued aloud against the sibling shape: Express added the `ws` *package beside* Express, a second socket library living next to the framework; Boot's `spring-boot-starter-websocket` brings the container's WebSocket support (Tomcat's, already in the process) under Spring's handler model, so there is no second server to lifecycle-manage:

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-websocket</artifactId>
</dependency>
```

## Worked example 1: five upgrade attempts, five answers
<!-- bite: ffeeb347-0382-4c35-9a55-57113cffcb0e -->

| Attempt | Origin | Ticket | Answer | Why |
|---|---|---|---|---|
| Ada's app reconnects | mamaput.example | fresh, order 42 | **101** | all checks pass; attributes stash user + order |
| A stranger's website in Ada's browser | evil.example | Ada's fresh ticket | **403** | origin refused before the ticket is even consumed |
| Second tab reuses the copied URL | mamaput.example | the same ticket | **401** | GETDEL already spent it at the first open |
| Kitchen screen's ticket presented to chat | mamaput.example | valid, but order-less | **401** | a stream ticket is not a chat ticket |
| GET /menu with `Upgrade: websocket` | — | — | no handshake | only `/chat` is registered; nothing upgrades |

The 403 row is the order of checks earning its keep: a hostile page never gets to spend (or probe) Ada's ticket, because refusal happens first and consumes nothing.

## Seeing the upgrade
<!-- bite: 8a592205-dd81-44f7-83ec-94df3971c5d2 -->

What happens between "connect" and the first message.

![Checks before the upgrade: the phone asks for the chat endpoint with an order-carrying ticket; a bad Origin is refused 403 and a spent or order-less ticket 401 by the handshake interceptor setting a status and returning false; only then comes 101 Switching Protocols, after which MVC interceptors no longer run on frames.](../../../images/sb9-upgrade.svg)

## Step 3: a protocol, checked — records that refuse themselves
<!-- bite: 9e2f043f-8176-43d1-8fdf-0fcb7085bdb7 -->

Once connected, the phone can send anything: garbage bytes, a 4 MB frame, a JSON object saying `{"type":"transfer-money"}`. Every message is input, so it gets a schema — but the Java spelling diverges from zod and is pinned aloud: **no annotation processor, no schema object; each message kind is a record whose compact constructor refuses invalid values**. Jackson binds the frame to the record; the record's own rules (trimmed body, 1–1000 characters, client id present) run *inside* construction, so an invalid `Send` cannot exist as a value anywhere in the handler. The sibling subjects' schema-then-class shape becomes this subject's invalid-values-unrepresentable shape:

```java
package com.mamaput.mamaput.chat;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;

public sealed interface ClientMessage permits ClientMessage.Send, ClientMessage.History {

    record Send(String type, String clientId, String body) implements ClientMessage {
        public Send {
            if (clientId == null || clientId.isBlank() || clientId.length() > 64) {
                throw new IllegalArgumentException("clientId must be 1 to 64 characters.");
            }
            body = body == null ? "" : body.trim();
            if (body.isEmpty() || body.length() > 1000) {
                throw new IllegalArgumentException("body must be 1 to 1000 characters.");
            }
        }
    }

    record History(String type, int after) implements ClientMessage {
        public History {
            if (after < 0) {
                throw new IllegalArgumentException("after must not be negative.");
            }
        }
    }

    static ClientMessage parse(ObjectMapper objectMapper, String text) throws JsonProcessingException {
        JsonNode node = objectMapper.readTree(text);
        String type = node.path("type").asText("");
        return switch (type) {
            case "send" -> objectMapper.treeToValue(node, Send.class);
            case "history" -> objectMapper.treeToValue(node, History.class);
            default -> throw new IllegalArgumentException("unknown message type: " + type);
        };
    }
}
```

`type` is read first and decides the record — the `switch` is this subject's discriminated union. A message that isn't JSON, names an unknown type, or fails a record rule raises `JsonProcessingException` or `IllegalArgumentException`, and the handler answers one `error` frame and keeps the connection: one bad message from a buggy app shouldn't hang up the call. `clientId` is minted by the phone per message (a random id), and it is how a resend is recognised in Step 4.

The outbound shapes are records too — Jackson serialises their components by name, so the wire speaks the same JSON the siblings' typed frames did:

```java
package com.mamaput.mamaput.chat;

public sealed interface ServerMessage
        permits ServerMessage.Message, ServerMessage.Ack, ServerMessage.ErrorFrame {

    record Message(String type, long seq, long senderId, String body, String sentAt)
            implements ServerMessage {

        static Message of(ChatMessageView message) {
            return new Message("message", message.seq(), message.senderId(),
                    message.body(), message.sentAt().toString());
        }
    }

    record Ack(String type, String clientId, long seq) implements ServerMessage {
    }

    record ErrorFrame(String type, String code, String message) implements ServerMessage {
    }
}
```

## Step 4: storing in order, once — the lock is the sequence
<!-- bite: b7ebb4ff-b91e-4146-a1a4-6adf97174641 -->

Every message is stored before anyone sees it, numbered within its chat. The repository contract carries its three outcomes as a sealed result, because "already stored" is a normal answer here, not an exception:

```java
package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;

public record ChatMessageView(long orderId, long seq, long senderId, String clientId,
                              String body, OffsetDateTime sentAt) {
}
```

```java
package com.mamaput.mamaput.chat;

import java.util.List;

public interface ChatRepository {

    sealed interface StoreResult permits StoreResult.Stored, StoreResult.Repeat, StoreResult.NoChat {
        record Stored(ChatMessageView message) implements StoreResult {
        }

        record Repeat(ChatMessageView message) implements StoreResult {
        }

        record NoChat() implements StoreResult {
        }
    }

    StoreResult store(long orderId, long senderId, String clientId, String body);

    List<ChatMessageView> history(long orderId, long after, int limit);
}
```

```java
package com.mamaput.mamaput.chat;

import java.util.List;
import java.util.Map;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
public class PgChatRepository implements ChatRepository {

    private static final String COLUMNS = "order_id, seq, sender_id, client_id, body, sent_at";

    private static final RowMapper<ChatMessageView> ROW_MAPPER = (rs, rowNum) ->
            new ChatMessageView(rs.getLong("order_id"), rs.getLong("seq"),
                    rs.getLong("sender_id"), rs.getString("client_id"),
                    rs.getString("body"), rs.getTimestamp("sent_at").toInstant()
                            .atOffset(java.time.ZoneOffset.UTC));

    private final NamedParameterJdbcTemplate jdbc;
    private final TransactionTemplate transactions;

    public PgChatRepository(NamedParameterJdbcTemplate jdbc,
                            PlatformTransactionManager transactionManager) {
        this.jdbc = jdbc;
        this.transactions = new TransactionTemplate(transactionManager);
    }

    @Override
    public StoreResult store(long orderId, long senderId, String clientId, String body) {
        return transactions.execute(status -> {
            Map<String, Object> params = Map.of(
                    "orderId", orderId, "senderId", senderId,
                    "clientId", clientId, "body", body);
            List<Long> chat = jdbc.query(
                    "SELECT last_seq FROM chats WHERE order_id = :orderId FOR UPDATE",
                    params, Long.class);
            if (chat.isEmpty()) {
                return new StoreResult.NoChat();
            }
            List<ChatMessageView> again = jdbc.query(
                    "SELECT " + COLUMNS + " FROM chat_messages "
                            + "WHERE order_id = :orderId AND sender_id = :senderId "
                            + "AND client_id = :clientId",
                    params, ROW_MAPPER);
            if (!again.isEmpty()) {
                return new StoreResult.Repeat(again.get(0));
            }
            long seq = chat.get(0) + 1;
            jdbc.update("UPDATE chats SET last_seq = :seq WHERE order_id = :orderId",
                    Map.of("orderId", orderId, "seq", seq));
            List<ChatMessageView> inserted = jdbc.query(
                    "INSERT INTO chat_messages (order_id, seq, sender_id, client_id, body) "
                            + "VALUES (:orderId, :seq, :senderId, :clientId, :body) RETURNING *",
                    Map.of("orderId", orderId, "seq", seq, "senderId", senderId,
                            "clientId", clientId, "body", body),
                    ROW_MAPPER);
            return new StoreResult.Stored(inserted.get(0));
        });
    }

    @Override
    public List<ChatMessageView> history(long orderId, long after, int limit) {
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM chat_messages "
                        + "WHERE order_id = :orderId AND seq > :after "
                        + "ORDER BY seq ASC LIMIT :limit",
                Map.of("orderId", orderId, "after", after, "limit", limit),
                ROW_MAPPER);
    }
}
```

(The `TransactionTemplate` is this subject's transaction door from Payments and Webhooks 1 onward — one boundary per use case, no annotation proxy to reason about mid-lesson. The in-memory twin is `synchronized` methods over maps keyed by `(orderId, senderId, clientId)` plus a per-order list, the same logic in plain code; it is the version every test below runs against, and the reason the pure seq arithmetic gets exercised for real in verification.) Locking the chat row makes the numbers 1, 2, 3 with no gaps, in the order stored: if Ada and Tunde send at the same instant, one transaction waits at the `FOR UPDATE`, reads the updated `last_seq`, and takes the next number. Both getting 7 is impossible by construction, not by luck.

## Worked example 2: a resend, stored once
<!-- bite: a40f7b13-4b55-443a-a106-e0bebfb46ca2 -->

The chat's `last_seq` is 6. Ada sends "the gate is on the left" with phone id `c1`; the ack is lost with her signal, so her phone resends `c1`. Then Tunde sends his first message, also (coincidence) with id `c1`.

| Send | Lookup `(order, sender, clientId)` | Seq | Rows stored |
|---|---|---|---|
| Ada, `c1`, first try | not found | 6 + 1 = **7** | 1 |
| Ada, `c1`, resend | found → `Repeat` | **7** (acked again, not re-sent to the room) | still 1 |
| Tunde, `c1` | different sender → not found | 7 + 1 = **8** | 2 |

Two rows for three sends. The phone's random per-message id is an idempotency key in Idempotency 1's sense, minted by the client this time because the websocket has no HTTP header to carry one — and the unique constraint is the backstop if the lock discipline ever slips.

## Seeing a resend
<!-- bite: 22701fd4-cd2a-4b12-be76-eb7ad6db0f3b -->

A lost ack, a resend, and Tunde's reply.

![A resend stored once: Ada sends with client id c1 and it is stored as message 7, the acknowledgement is lost so she sends c1 again and gets 7 back with no second row, and Tunde sends his own c1 which is a different sender and becomes message 8.](../../../images/sb9-resend.svg)

## Step 5: rooms, on one server — and the handler that ties it together
<!-- bite: 5054e98f-b0a6-4df9-8480-7403d8b7f2c5 -->

Each server keeps its connections grouped by order. Sends are serialized per session through Spring's `ConcurrentWebSocketSessionDecorator` — `WebSocketSession.sendMessage` is documented not thread-safe, and two publishers (a room fan-out meeting a history replay) must not interleave frames; the decorator serializes sends and bounds the buffered bytes, which Part 2 leans on when a phone stops reading:

```java
package com.mamaput.mamaput.chat;

import java.io.IOException;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;

@Component
public class ChatRooms {

    private static final Logger LOGGER = System.getLogger(ChatRooms.class.getName());

    private final ConcurrentHashMap<Long, Set<WebSocketSession>> rooms = new ConcurrentHashMap<>();

    public void join(long orderId, WebSocketSession session) {
        rooms.computeIfAbsent(orderId, id -> ConcurrentHashMap.newKeySet()).add(session);
    }

    public void leave(long orderId, WebSocketSession session) {
        Set<WebSocketSession> room = rooms.get(orderId);
        if (room != null) {
            room.remove(session);
            if (room.isEmpty()) {
                rooms.remove(orderId, room);
            }
        }
    }

    public void send(long orderId, String text) {
        for (WebSocketSession session : rooms.getOrDefault(orderId, Set.of())) {
            if (!session.isOpen()) {
                continue;
            }
            try {
                session.sendMessage(new TextMessage(text));
            } catch (IOException | RuntimeException ex) {
                LOGGER.log(Level.WARNING, "chat send failed for order {0}: {1}",
                        orderId, ex.getMessage());
            }
        }
    }

    public List<WebSocketSession> allSessions() {
        return rooms.values().stream().flatMap(Set::stream).toList();
    }
}
```

The handler. Three Spring facts to hold while reading it: callbacks (`handleTextMessage`, `afterConnectionClosed`) receive the *raw* session, so the decorator is kept in a by-id map and all our sends go through it; the handshake attributes arrive on `session.getAttributes()`; and `handlePongMessage` is where the container's automatic pong becomes visible to us (Step 6):

```java
package com.mamaput.mamaput.chat;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.nio.ByteBuffer;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.PingMessage;
import org.springframework.web.socket.PongMessage;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.ConcurrentWebSocketSessionDecorator;
import org.springframework.web.socket.handler.TextWebSocketHandler;
import org.springframework.web.util.UriComponentsBuilder;

@Component
public class ChatHandler extends TextWebSocketHandler {

    private static final int MAX_FRAME_BYTES = 16 * 1024;
    private static final int HISTORY_PAGE = 50;

    private final ChatRepository chats;
    private final ChatRooms rooms;
    private final ObjectMapper objectMapper;
    private final ConcurrentHashMap<String, WebSocketSession> decoratedById =
            new ConcurrentHashMap<>();
    private final ConcurrentHashMap<String, Boolean> aliveById = new ConcurrentHashMap<>();

    public ChatHandler(ChatRepository chats, ChatRooms rooms, ObjectMapper objectMapper) {
        this.chats = chats;
        this.rooms = rooms;
        this.objectMapper = objectMapper;
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws Exception {
        long orderId = orderIdOf(session);
        WebSocketSession decorated = new ConcurrentWebSocketSessionDecorator(session, 10_000, 256 * 1024);
        decoratedById.put(session.getId(), decorated);
        aliveById.put(session.getId(), true);
        rooms.join(orderId, decorated);
        long after = afterOf(session);
        for (ChatMessageView message : chats.history(orderId, after, HISTORY_PAGE)) {
            sendFrame(decorated, ServerMessage.Message.of(message));
        }
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage payload) throws Exception {
        WebSocketSession decorated = decoratedById.get(session.getId());
        if (decorated == null) {
            return;
        }
        if (payload.getPayloadLength() > MAX_FRAME_BYTES) {
            decorated.close(CloseStatus.TOO_BIG);
            return;
        }
        ClientMessage parsed;
        try {
            parsed = ClientMessage.parse(objectMapper, payload.getPayload());
        } catch (JsonProcessingException | IllegalArgumentException ex) {
            sendFrame(decorated, new ServerMessage.ErrorFrame(
                    "error", "bad-message", "That message did not match the chat protocol."));
            return;
        }
        long orderId = orderIdOf(session);
        long userId = (Long) session.getAttributes().get("userId");
        if (parsed instanceof ClientMessage.History history) {
            for (ChatMessageView message : chats.history(orderId, history.after(), HISTORY_PAGE)) {
                sendFrame(decorated, ServerMessage.Message.of(message));
            }
            return;
        }
        ClientMessage.Send send = (ClientMessage.Send) parsed;
        ChatRepository.StoreResult result = chats.store(orderId, userId,
                send.clientId(), send.body());
        if (result instanceof ChatRepository.StoreResult.NoChat) {
            decorated.close(CloseStatus.POLICY_VIOLATION);
            return;
        }
        ChatMessageView stored = result instanceof ChatRepository.StoreResult.Stored storedOne
                ? storedOne.message()
                : ((ChatRepository.StoreResult.Repeat) result).message();
        sendFrame(decorated, new ServerMessage.Ack("ack", send.clientId(), stored.seq()));
        if (result instanceof ChatRepository.StoreResult.Stored) {
            rooms.send(orderId, frameJson(ServerMessage.Message.of(stored)));
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        cleanup(session);
    }

    @Override
    protected void handlePongMessage(WebSocketSession session, PongMessage message) {
        aliveById.put(session.getId(), true);
    }

    /** Every 30 s: ping the living, end the ones that stopped answering. */
    @Scheduled(fixedDelay = 30_000)
    public void heartbeat() {
        for (WebSocketSession session : rooms.allSessions()) {
            Boolean alive = aliveById.get(session.getId());
            if (alive == null) {
                continue;
            }
            if (!alive) {
                closeQuietly(session);
                continue;
            }
            aliveById.put(session.getId(), false);
            try {
                session.sendMessage(new PingMessage(ByteBuffer.wrap(new byte[0])));
            } catch (Exception ex) {
                closeQuietly(session);
            }
        }
    }

    private void cleanup(WebSocketSession session) {
        WebSocketSession decorated = decoratedById.remove(session.getId());
        aliveById.remove(session.getId());
        if (decorated != null) {
            rooms.leave(orderIdOf(session), decorated);
        }
    }

    private void closeQuietly(WebSocketSession session) {
        try {
            session.close(CloseStatus.GOING_AWAY);
        } catch (Exception ex) {
            // Already gone; the close callback will finish the bookkeeping.
        }
    }

    private void sendFrame(WebSocketSession session, ServerMessage frame) throws Exception {
        session.sendMessage(new TextMessage(frameJson(frame)));
    }

    private String frameJson(ServerMessage frame) {
        try {
            return objectMapper.writeValueAsString(frame);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("server frame could not be written", ex);
        }
    }

    private static long orderIdOf(WebSocketSession session) {
        return (Long) session.getAttributes().get("orderId");
    }

    private static long afterOf(WebSocketSession session) {
        if (session.getUri() == null) {
            return 0;
        }
        String after = UriComponentsBuilder.fromUri(session.getUri()).build()
                .getQueryParams().getFirst("after");
        try {
            return after == null ? 0 : Long.parseLong(after);
        } catch (NumberFormatException ex) {
            return 0;
        }
    }
}
```

A connection starts with history, like the kitchen stream starts with a snapshot: up to 50 messages after the number the phone already has (the `after` query parameter on reconnect — see the arithmetic in Check your understanding). A repeat is acked but not sent to the room again.

## Step 6: noticing dead phones
<!-- bite: 3561939c-66e8-4a17-bba9-2cf36b025fd2 -->

When Tunde's signal drops, his phone doesn't say goodbye. The TCP connection just goes quiet, and our server can keep the socket — and its room entry, holding the line against every message for that order — for a long time. (The SSE streams solve the same invisibility with heartbeats both ways counted as writes; a WebSocket needs the *reply* counted, because a server that only writes to a dead phone may be writing into a kernel buffer nobody reads — ping/pong proves a living peer, not just a writable socket.)

So every 30 seconds `heartbeat()` above sweeps: a socket that ponged since the last sweep is marked unproven and pinged; a socket still unproven at the next sweep is closed. Worst case, signal lost just after an answered ping: the next ping goes unanswered, and the one after — about **60 seconds** later — ends it. `closeQuietly` plus the close callback remove it from the room; nothing else holds a reference, so the entry dies with the socket. (A phone app's own automatic resize of this: browsers and the Tomcat client container answer ping with pong at protocol level, no app code on either side needs to see it — only the sweep does.)

## The Java in this lesson
<!-- bite: b6d74c77-8882-4154-af54-bbf550018441 -->

1. **`HandshakeInterceptor.beforeHandshake(...)` returning `false` + `response.setStatusCode(...)`**: The refusal spelling. There is no `res` to write a problem body to at handshake time, and none is needed — the client sees the status (401/403) as the connection failure, and the app code fetches a fresh ticket accordingly.
2. **Handshake attributes → `session.getAttributes()`**: The map we filled in the interceptor is the session's attributes, typed `Map<String, Object>` — hence the `(Long)` casts in the handler, the honest price of a stringly-typed handoff between two framework callbacks.
3. **`ConcurrentWebSocketSessionDecorator(session, 10_000, 256 * 1024)`**: Serialized sends with a 10-second send limit and a 256 KiB buffer ceiling per socket. It is both the thread-safety answer for `sendMessage` and, in Part 2, the backpressure tripwire.
4. **A record's compact constructor as the validator**: `Send`'s constructor trims and bounds-checks before the value can exist. Jackson's `treeToValue` runs it during binding, so validation rides the normal conversion path instead of a second pass the handler could forget.
5. **`sealed interface ... permits ...`**: The message vocabularies are closed sets the compiler enumerates; the handler's `instanceof` chain is exhaustive over them (`History` handled, the remainder necessarily `Send`), and adding a kind in Part 2 breaks every switch until it is handled — the policy-switch habit, applied to protocols.
6. **`CloseStatus.TOO_BIG` / `POLICY_VIOLATION`**: Named close codes instead of magic numbers: 1009 for the oversized frame, 1008 for "no chat exists for this order". The client can branch on the code; Part 2 adds 1013 and 1001 with the same discipline.

## Your project so far
<!-- bite: 0cc04e12-4046-4c69-acab-c8a313ba3083 -->

```text
mama-put/
├── pom.xml                                  ← + spring-boot-starter-websocket (Boot-managed)
├── src/main/resources/db/migration/
│   └── V019__riders_and_chat.sql          ← NEW: rider role, orders.rider_id, chats, chat_messages
└── src/main/java/com/mamaput/mamaput/
    ├── auth/
    │   └── Role.java                        ← + RIDER("rider")
    ├── orders/
    │   ├── Order.java                       ← + riderId (last component)
    │   ├── OrdersRepository.java          ← + assignRider(orderId, riderId)
    │   ├── PgOrdersRepository.java        ← assign: UPDATE ... RETURNING + chat row
    │   ├── InMemoryOrdersRepository.java  ← + assignRider twin
    │   ├── OrdersService.java             ← + assignRider (rider check), getForChat (404 collapse)
    │   └── OrdersController.java          ← + POST /{orderId}/rider (pin 57)
    └── chat/
        ├── ChatService.java               ← NEW: issueTicket = getForChat + ticket mint
        ├── ChatController.java            ← NEW: POST /chat-tickets (pin 58; no MVC op for /chat itself)
        ├── ChatMessageView.java           ← NEW: stored message shape
        ├── ChatRepository.java            ← NEW: store sealed result + history door
        ├── PgChatRepository.java          ← NEW: FOR UPDATE numbering, resend lookup, insert
        ├── InMemoryChatRepository.java    ← NEW: synchronized twin (tests)
        ├── ClientMessage.java             ← NEW: sealed Send/History, self-validating records
        ├── ServerMessage.java             ← NEW: sealed Message/Ack/ErrorFrame
        ├── ChatRooms.java                 ← NEW: per-order session sets, fan-out, allSessions
        ├── ChatHandshakeInterceptor.java  ← NEW: Origin, then ticket, then attributes
        ├── ChatHandler.java               ← NEW: history-first, protocol, store+ack, ping sweep
        └── ChatSocketConfig.java          ← NEW: register /chat with the interceptor
```

Only the new and changed files are shown. The chat works on one server for now.

The pin moves by two operations, derived in the open: **56 + 1 (`POST /orders/{id}/rider`, permission) + 1 (`POST /chat-tickets`, login) = 58** = 15 public + 10 login + 33 permission, cells unchanged at 33. And the deliberate non-move, argued aloud: **the WebSocket endpoint `/chat` adds zero to the operations pin**, because the pin counts MVC operations (`countOperations` over springdoc's document, and the route audit's walk over `RequestMappingHandlerMapping`) and a WebSocket handshake handler lives in a different mapping (`WebSocketHandlerMapping`) that neither walks. That invisibility is a feature with a warning label: the audit cannot see `/chat`, so the handshake checks are covered by their own tests (Step 7) and this paragraph is the classification the audit cannot do for itself. The contract test moves 56 → 58 in the same change.

## Step 7: testing
<!-- bite: d8794ecc-a71f-4169-9b0d-2b0c9125a283 -->

1. **The repository twin**: store → seq 1; resend same `(sender, clientId)` → `Repeat` with seq 1 and one row; other sender same clientId → seq 2. The pure arithmetic verified for real against `InMemoryChatRepository` while writing.
2. **The protocol**: `ClientMessage.parse` over `"not json"`, an unknown type, a 1,001-character body, and a blank clientId — each refused; a valid `send` with a padded body comes back trimmed.
3. **The handshake**: the interceptor over fake request/response objects — evil origin `403` (ticket unconsumed), spent ticket `401`, order-less ticket `401`, valid ticket attributes stashing `userId` and `orderId`.
4. **The sweep**: a fake session that never pongs is closed by the second `heartbeat()` call, and removed from its room — the dead-phone test, with a fake clock's worth of patience replaced by two direct calls.

## Common pitfalls
<!-- bite: 51b787af-52b1-4792-94b0-a607687f7e58 -->

1. **Checking who someone is after the upgrade.** By then they have a socket. Check in `beforeHandshake`, refuse by status, and stash only on success.
2. **Assuming MVC middleware covers frames.** After `101`, no filter, interceptor or advice sees a message. The handler's own parse, limits and checks are the whole border — write them like it.
3. **Forgetting Origin.** WebSockets have no CORS, so any website can try to connect from your user's browser. Check it before the ticket, so hostile pages can't spend credentials.
4. **Trusting messages because the connection was checked.** A logged-in client can still send nonsense. Parse and validate every frame; an invalid frame gets an error reply, not a hangup.
5. **Sending on the raw session from two threads.** `sendMessage` is not thread-safe. Decorate every session and send only through the decorator.
6. **No heartbeat.** Dead sockets pile up in rooms forever, receiving fan-out into the void. Ping, require pong, close the silent.

## Check your understanding
<!-- bite: c57d401b-8c1c-4382-ac19-2f228908f6bb -->

Try each one before you open the answer.

1. <!-- q: mcq id="0f7c1a35" -->
   Why does the chat use a WebSocket when the kitchen screen uses SSE?

   - [x] The chat needs many small messages in both directions; the kitchen only listens
   - [ ] SSE can't carry text
   - [ ] WebSockets work through more proxies than SSE
   - [ ] MVC interceptors run on WebSockets but not on SSE

   <details><summary>Answer</summary>

   Both Ada and Tunde talk, often and briefly. Over SSE every message they send would be a new HTTP request. A WebSocket carries both directions on one open connection. The kitchen only listens, so SSE — plain HTTP through the existing filters — is simpler there.

   </details>

2. <!-- q: open id="a37117f0" -->
   An upgrade request arrives with `Origin: https://evil.example` and a valid ticket. What does the server do, and why is the ticket not enough?

   <details><summary>Answer</summary>

   `403`, before the ticket is consumed. A page on evil.example running in Ada's browser could try to open the socket as her; WebSockets have no CORS to stop it. The Origin check refuses any page that isn't Mama Put's, and ordering it first means the hostile page never spends the ticket.

   </details>

3. <!-- q: open id="3a8338f9" -->
   The chat's `last_seq` is 6. Ada sends `c1`, loses the ack, resends `c1`. Tunde sends his own `c1`. What seqs come back, and how many rows exist?

   <details><summary>Answer</summary>

   7, 7 and 8. Ada's resend finds `(order, Ada, c1)` stored and gets 7 back. Tunde's `c1` has a different sender, so it is new and gets 8. **Two** rows.

   </details>

4. <!-- q: mcq id="c9abd58f" -->
   Ada and Tunde send at the same instant. What stops both getting number 9?

   - [x] `SELECT ... FOR UPDATE` on the chat row, so one transaction waits for the other
   - [ ] The unique `client_id`
   - [ ] The 30-second heartbeat
   - [ ] The frame size limit

   <details><summary>Answer</summary>

   Each `store` locks the chat's row before reading `last_seq`. The second waits until the first commits, then reads 9 and takes 10.

   </details>

5. <!-- q: mcq id="c03810dd" -->
   The server pings every 30 seconds and closes sockets that didn't answer the last ping. Tunde's phone loses signal just after a ping it answered. At most how long until the server closes his socket?

   - [x] About 60 seconds
   - [ ] About 30 seconds
   - [ ] Never, until he reconnects
   - [ ] At once

   <details><summary>Answer</summary>

   About 60 seconds. The next ping, 30 seconds later, goes unanswered; the sweep after that, at about 60 seconds, finds no pong since the last ping and closes the socket.

   </details>

6. <!-- q: open id="41fbbc57" -->
   A phone reconnects with `after=9`. The chat holds messages up to 75. How many frames does the handler send before live messages, and which seqs?

   <details><summary>Answer</summary>

   50 — the history page size. Seqs **10 through 59**. The phone then asks again with `after=59` (or sends a `history` frame) for 60–75; paging keeps one reconnect from dumping the whole chat into a weak connection.

   </details>

## Check your understanding: worked problems
<!-- bite: 6d475f02-b8cb-4d23-a604-709ccbe60fd8 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="813c75b7" answer="42" -->
   `last_seq` is 40. Ada sends a new message `x1`, resends `x1`, and Tunde sends `x2`. What is the highest seq assigned?

   <details><summary>Answer</summary>

   Ada's first send takes 40 + 1 = 41; her resend repeats 41 and stores nothing; Tunde's new message takes 41 + 1 = **42**. Two new messages, one resend, highest seq 42.

   </details>

2. <!-- q: exact id="d1acb443" answer="8" -->
   A reconnect uses `after=2`, the chat has 10 messages, history page is 50. How many history frames are sent?

   <details><summary>Answer</summary>

   Messages 3–10 exist (8 of them), under the 50 cap: **8** frames.

   </details>

3. <!-- q: open id="3dcefcd8" -->
   The frame limit is 16,384 bytes. A client sends a frame of 20,000 bytes, then a well-formed `send` on a new socket. What happens to the first socket, and does the second work?

   <details><summary>Answer</summary>

   The handler closes the first socket with `CloseStatus.TOO_BIG` (1009) before parsing — the check is on payload length, ahead of any JSON work. The second socket is unaffected: limits are per-connection, and a refused frame ends one socket, not the service.

   </details>

4. <!-- q: exact id="032e79b9" answer="58" -->
   The pin before this lesson is 56 (15 public + 9 login + 32 permission). This lesson adds the rider-assignment route (permission) and the chat-tickets route (login); the `/chat` handshake adds no MVC operation. What is the new pin?

   <details><summary>Answer</summary>

   56 + 1 + 1 = **58** = 15 public + 10 login + 33 permission. The WebSocket endpoint is invisible to the springdoc count and to the `RequestMappingHandlerMapping` audit by construction — classified here in prose, covered by handshake tests.

   </details>

## Practice
<!-- bite: 7cac802f-c9d8-4228-9136-fd7c35973f77 -->

1. Add V019, `RIDER`, `assignRider` (both twins) and `getForChat`, then the chat-ticket route and `ChatService`.
2. Write the handshake interceptor, handler, rooms and protocol; connect two WebSocket clients in terminals (any wscat-style tool) — one holding Ada's ticket, one Tunde's.
3. Send the same `send` frame twice from one client and confirm one stored row and two acks with the same seq; then connect with a spent ticket and record the refusal status.

**Done when** messages typed in one terminal appear in the other within a second; a used or missing ticket is refused `401`; an `Origin: https://evil.example` attempt is refused `403` with the ticket still spendable afterwards; a third user who is neither customer nor rider cannot mint a ticket for the order; and a socket whose pongs stop is closed by the second sweep.

## Tradeoffs and limits
<!-- bite: 3ea869fc-aa78-4c0e-9edd-dcc2309f4fdc -->

- **One server only, stated.** Rooms are in-memory sets; Ada on server A and Tunde on server B cannot hear each other yet. Part 2's Redis bus replaces the room fan-out without touching storage or protocol — that is why `rooms.send` takes finished text.
- **History is capped at 50 per ask.** A phone returning after a long tunnel pages repeatedly; a phone reconnecting fresh (`after=0`) receives seqs 1–50, then pages with the next `after`. The cap trades frames against catch-up completeness, and the `history` frame is the client's next page.
- **The decorator's buffer is the slow-phone fuse, half-set.** 256 KiB per socket bounds one stuck phone's memory claim; Part 2 teaches telling typing updates from chat messages inside that bound and closing with 1013 instead of throwing on the floor.
- **Frames bypass observability until we add counting.** No access log line exists per message; per-connection counters arrive with Part 2's limits. Until then, the room sends and the sweep are the observable surface.

## Before moving on
<!-- bite: 4703ee9b-e907-47e0-8ef6-7bc78258312c -->

Ada and Tunde can talk. Every message is checked, stored once, numbered in order, and delivered to everyone in the chat, and dead phones are noticed within a minute.

On one server. The kitchen stream already had to work across several API servers, and so must the chat: Ada and Tunde may well be connected to different ones. And Tunde rides under bridges: what does his phone miss while it's gone?

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/053-websockets-2|WebSockets 2]]. A Redis channel per chat, filling gaps by sequence number, backpressure for slow phones, per-connection limits, and closing politely on a deploy.

## Related
<!-- bite: b0dc6140-a5a6-4a63-962d-fe8c8e0e0eb4 -->

- [[backend/02-networking-and-protocols/11-real-time-2/index|Real-time 2: The WebSocket Handshake by Hand]]: what `101` and the upgrade really are
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]]: heartbeats, login on connect and catching up
- [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Previous: Real-time Updates 2]]

## About this lesson
<!-- bite: 1f539449-7af9-4d0d-bf19-90cf6766914a -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/050-websockets-1|WebSockets 1: A Chat Between Ada and Her Rider]]. Written from that lesson in Spring idiom (a `HandshakeInterceptor` doing the Origin-then-ticket checks the framework hook exists for, where Express hand-wrote them on Node's raw upgrade socket — with the residue stated that MVC interceptors still do not run on frames; zod-style message schemas become self-validating sealed records whose compact constructors refuse bad values during Jackson binding; room numbering by `SELECT ... FOR UPDATE` through the subject's `TransactionTemplate`; liveness by scheduled `PingMessage` sweeps surfaced through `handlePongMessage` instead of `ws` ping/pong events; the chat rule in `OrdersService.getForChat`'s 404 collapse instead of a new policy action, and rider assignment reusing `ORDER_UPDATE_STATUS`, both argued aloud), against the post-Real-time-Updates-2 state (pin 56 → 58 = 15 public + 10 login + 33 permission, the `/chat` handshake adding no MVC operation by construction and classified here in prose; migration V019 derived aloud after V018), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the seq/resend arithmetic (7, 7, 8 over two rows), the about-60-seconds dead-socket bound and the history page (10–59 of 66) were modelled in the batch diagram script (`scripts/diagrams/spring_batch9.py`, asserted before drawing) and the in-memory chat repository exercised in the scratch harness — but no Maven resolution, no real handshake, no frame exchange and no HTTP answer was observed, there being no Spring jars locally and no network installs; `HandshakeInterceptor` refusal semantics, `ConcurrentWebSocketSessionDecorator` constructor and send serialization, `handlePongMessage` delivery by the Tomcat container, and Jackson record binding through `treeToValue` head this batch's live-check list (LIVE 166). Lessons pin `postgres:17`; V019's SQL was exercised verbatim on a labelled scratch `postgres:16-alpine` over hand-made users/orders prerequisites.
- **Level:** Intermediate → Advanced. Lesson 52, part 1 of 2 on WebSockets, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers when a WebSocket beats SSE, checking Origin and a one-use order ticket before the upgrade, a self-validating message protocol, numbering messages with a row lock and resends made harmless by a client id, rooms, and ping/pong heartbeats.
