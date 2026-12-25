---
id: 168905f7-13a2-4ccf-9229-11648a4f1280
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Keep the messages in the database, and send only "there's something new" around. Then lost news and slow phones do no harm.**

## Before you start
<!-- bite: 7d7094c3-2d75-4758-9851-65de12b2375b -->

You should have the chat from [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|WebSockets 1]], and the news through Redis from [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]].

After this lesson you will be able to:

1. Run the chat on several copies of the app.
2. Explain why a lost message in Redis isn't a lost message in the chat.
3. Keep one slow or greedy phone from hurting everybody else.

## What is still missing
<!-- bite: bbbb2997-baa1-4c3d-85e0-6f54d4c9f63d -->

On your laptop the chat works. In real life there's trouble from four sides:

1. **Two copies.** Ada is connected to copy A and Tunde to copy B. He writes, and her phone stays silent until she connects again.
2. **A slow phone.** Tunde is in a place with a bad network. We send, and nothing gets through. Where do all the messages wait?
3. **A fast phone.** Somebody writes a little program that sends a thousand messages a second.
4. **A new version.** You start the app again, and 500 phones lose their line. All of them come back in the same second.

## Think of it like this
<!-- bite: ba6867f9-b5a8-4a26-9eaa-7c44262ca827 -->

Picture a post office with boxes. Letters are put into a box and stay there. When something comes, the clerk rings you up and says only: "There's post." You go and take whatever is in the box.

If he forgets to call you once, nothing is lost. At the next call you take both letters. And if you're slow, the letters wait in the box and not in the clerk's hands. So he's free for others.

**Where the picture stops working.** Nobody empties our box. Each phone remembers the number of the last message it has, and takes what comes after it.

## Terms used in this lesson
<!-- bite: 91969cd7-1a7e-4bf2-a44d-b7fa9f8dd565 -->

1. **Backpressure**: Whoever sends has to wait when the other side can't keep up. The pressure goes back to the sender, and doesn't fill our memory.
2. **Flag**: A note that's either there or not. Ten times "Tunde is writing" is still one note.
3. **Jitter**: A bit of luck in a waiting time, so that not everybody comes back at the same moment.
4. **Close codes** we use now: `1013` (we're full, come back later), and again `1001` (going away).

## Step 1: tell the other copies
<!-- bite: 644c247a-ef9e-4a41-9cd4-555b1424ef1b -->

Real-time Updates 2 has `RedisNews`, which tells all copies when an order changes. The chat uses the same connection to Redis, with a second channel called `chats`. A message there is very short:

1. `42` means: there's something new in the chat of order 42.
2. `42 7` means: user 7 is writing something in there.

![Tunde writes to copy B. B keeps the message in PostgreSQL, and then sends only the number 42 through Redis. Copy A hears it, and the thread of Ada's phone reads the new message from PostgreSQL.](../../../images/sb9-chat-bus.svg)

The other channel, `orders-changed`, now wakes the phones, too. When an order is collected, its chat is over, and the phones have to hear that.

What Ada and Tunde write never goes through Redis. `kitchen/RedisNews.java` is now:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.chat.ChatChanged;
import com.mamaput.mamaput.chat.ChatHandler;
import com.mamaput.mamaput.chat.Typing;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.shared.SafeRedis;
import java.util.List;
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

/** Tells every copy of the app what changed. Each copy tells its own screens and phones. */
@Component
@Profile("postgres")
public class RedisNews implements MessageListener, SubscriptionListener, DisposableBean {

    private static final Logger LOG = LoggerFactory.getLogger(RedisNews.class);
    private static final String ORDERS = "orders-changed";
    private static final String CHATS = "chats";

    private final SafeRedis redis;
    private final Screens screens;
    private final ChatHandler phones;
    private final RedisMessageListenerContainer container = new RedisMessageListenerContainer();
    private volatile boolean stopped;

    public RedisNews(SafeRedis redis, Screens screens, ChatHandler phones) {
        this.redis = redis;
        this.screens = screens;
        this.phones = phones;
        container.setConnectionFactory(redis.connection());
        container.addMessageListener(this, List.of(ChannelTopic.of(ORDERS), ChannelTopic.of(CHATS)));   // one line for both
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
        pass(ORDERS, String.valueOf(change.orderId()));
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(ChatChanged change) {
        pass(CHATS, String.valueOf(change.orderId()));
    }

    @EventListener
    public void tell(Typing typing) {
        pass(CHATS, typing.orderId() + " " + typing.userId());
    }

    private void pass(String channel, String news) {
        try {
            redis.commands().convertAndSend(channel, news);
        } catch (DataAccessException ex) {
            LOG.warn("Redis can't pass on {} {}: {}", channel, news, ex.getClass().getSimpleName());
            hear(channel, news);   // at least those who are connected to us
        }
    }

    @Override
    public void onMessage(Message message, byte[] pattern) {
        hear(new String(message.getChannel()), new String(message.getBody()));
    }

    private void hear(String channel, String news) {
        String[] numbers = news.split(" ");
        long orderId = Long.parseLong(numbers[0]);
        if (channel.equals(ORDERS)) {
            screens.orderChanged(orderId);
            phones.chatChanged(orderId);   // when the order is collected, the chat is over
        } else if (numbers.length == 1) {
            phones.chatChanged(orderId);
        } else {
            phones.typing(orderId, Long.parseLong(numbers[1]));
        }
    }

    /** False as long as Redis hasn't answered. Then the news of the other copies doesn't reach us. */
    public boolean listening() {
        return container.isListening();
    }

    /** Also runs when the connection is back after a break. Redis kept nothing for us, so everybody starts over. */
    @Override
    public void onChannelSubscribed(byte[] channel, long count) {
        LOG.info("listening to {}", new String(channel));
        if (new String(channel).equals(ORDERS)) {
            screens.startOver();
        } else {
            phones.lookAgain();
        }
    }

    @Override
    public void destroy() throws Exception {
        stopped = true;
        container.destroy();
    }
}
```

`onChannelSubscribed` runs once for each channel. That's why it looks at the name. At first we didn't do that, and each screen in the kitchen got its whole list twice.

**Is one channel enough for all chats?** Each copy hears about every chat, and ignores those it has no phone for. For Mama that's nothing. With a hundred thousand chats you'd take a channel for each one, and listen only to those you need.

## Step 1: without Redis
<!-- bite: 2c531e34-8511-480c-ae51-4db1da2f3c04 -->

`kitchen/LocalNews.java` tells our own phones, when the app runs without PostgreSQL:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.chat.ChatChanged;
import com.mamaput.mamaput.chat.ChatHandler;
import com.mamaput.mamaput.chat.Typing;
import com.mamaput.mamaput.orders.OrderChanged;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Without PostgreSQL the orders are in this one program's memory, so nobody else has to hear about them. */
@Component
@Profile("!postgres")
public class LocalNews {

    private final Screens screens;
    private final ChatHandler phones;

    public LocalNews(Screens screens, ChatHandler phones) {
        this.screens = screens;
        this.phones = phones;
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        screens.orderChanged(change.orderId());
        phones.chatChanged(change.orderId());   // when the order is collected, the chat is over
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(ChatChanged change) {
        phones.chatChanged(change.orderId());
    }

    @EventListener
    public void tell(Typing typing) {
        phones.typing(typing.orderId(), typing.userId());
    }
}
```

`ChatHandler` no longer listens to `ChatChanged` itself. Otherwise the phones on this copy would be told twice.

## Step 2: nothing gets lost
<!-- bite: bddcaef8-f732-45f7-ad21-c750764b072b -->

Redis keeps nothing. If it's away for a moment, the news is gone. In many chats this leaves a hole, and then the phone has to notice that number 10 is missing, hold back number 12, and ask for the rest.

We don't need that, because our phone's thread never sends the message it was told about. It asks the database: "What comes after 9?" So it can't leave anything out.

![This phone has message 9. The news of 10 and 11 got lost while Redis was away. Then the news of message 12 comes, and the thread asks for everything after 9. So the phone gets 10, 11 and 12 in the right order.](../../../images/sb9-gap-fill.svg)

And if nobody writes a message 12? When Redis is back, `onChannelSubscribed` calls `lookAgain()`, and every phone's thread looks once.

What does that cost? One small query for each phone in a chat, whenever somebody writes. There are two phones in a chat. In a group of a thousand people you'd have to think again.

## Step 3: a phone that doesn't read
<!-- bite: f343610c-8d18-4d23-9238-3fa2c2553f4a -->

Tunde's phone is frozen. The line is open, but nothing goes through. Our thread calls `sendMessage`, and there it waits, because the network takes nothing any more. That's backpressure, and here it's good for us:

1. The thread has at most 50 messages in its hand. All the others are in PostgreSQL.
2. It's Tunde's own thread, so Ada's phone hears everything at once.
3. After about 20 seconds Tomcat gives up. There's an error, and we let the phone go. When it's back, it says `after=9` and gets the rest.

![Tunde's thread waits for his frozen phone with at most 50 messages in its hand. All other messages stay in PostgreSQL. After about 20 seconds the phone is let go. Ada's phone has its own thread and hears at once.](../../../images/sb9-slow-phone.svg)

We tried it. 20 MB of messages were waiting for a frozen phone, and the app needed between 7 and 15 MB more memory. Ada's phone still heard a new message after 0.1 seconds.

## Step 3: "Tunde is writing…"
<!-- bite: 27e768d6-6bd2-43d2-8fa8-35e22388fdcc -->

This one isn't kept in the database, because in a few seconds it's worth nothing. `chat/Typing.java`:

```java
package com.mamaput.mamaput.chat;

/** This person is writing something. It's not kept anywhere, because in a few seconds it's worth nothing. */
public record Typing(long orderId, long userId) {
}
```

`chat/FromPhone.java` gets a second kind:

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
@JsonSubTypes({
        @JsonSubTypes.Type(value = FromPhone.Send.class, name = "send"),
        @JsonSubTypes.Type(value = FromPhone.Typing.class, name = "typing")})
public sealed interface FromPhone {

    record Send(@NotNull @Pattern(regexp = "[A-Za-z0-9-]{1,64}") String clientId,
                @NotBlank @Size(max = 1000) @Pattern(regexp = "[^\\x00]*") String text) implements FromPhone {
    }

    record Typing() implements FromPhone {
    }
}
```

In `chat/ChatService.java`:

```java
    public void typing(AuthUser actor, long orderId) {
        checkOpen(actor, orderId, orders.findById(orderId));
        news.publishEvent(new Typing(orderId, actor.id()));
    }
```

There's no transaction here, so `RedisNews` listens to it with a plain `@EventListener`.

Now `chat/Phone.java`. Should we keep a list of such notes for each phone? For a slow phone that list would grow and grow. So it's a flag:

```java
    private static final TextMessage TYPING = new TextMessage("{\"type\":\"typing\"}");
```

```java
    private volatile boolean typing;   // the other one is writing
```

```java
    /** A note, not a list: if this phone is slow, ten of these are still one. */
    void typing() {
        typing = true;
        tell();
    }
```

And in `run()`, right after the new messages:

```java
                if (open && something) {
                    sendNew();
                    if (typing) {
                        typing = false;
                        session.sendMessage(TYPING);
                    }
                }
```

## Step 4: a phone that's too fast
<!-- bite: 64526ae3-8875-4032-ad9a-5a60362c1328 -->

At the end of `handleTextMessage` there's a new line: `Thread.sleep(200)`. Isn't it bad to let a thread sleep? Not here. It's a virtual thread, and it belongs to this one line. As long as it sleeps, we don't read the next message. So one phone gets at most five messages a second through.

And the rest? We don't take them, so they stay in the network, and soon the sender can't send any more. We tried it with a program that sent as fast as it could. It got rid of 1,747 messages of 1,000 characters, then it was stuck. We had kept 11 of them by then, and our memory hadn't grown.

Nobody gets an error, and nothing is lost. For a person who types, 200 milliseconds are nothing.

## Step 4: not too many lines
<!-- bite: 71ad5b1b-7011-4ce6-b694-6c91b11bee22 -->

One copy takes at most 500 phones, and at most five of one person. In `application.properties`:

```properties
mama.put.most-phones=${MOST_PHONES:500}
```

Whoever is too many gets `1013`, which means: we're full, come back later. Each phone that waits costs about 80 KB, so 500 of them are about 40 MB.

`chat/ChatHandler.java` is now:

```java
package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import jakarta.validation.Validator;
import java.io.IOException;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.event.ContextClosedEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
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

    private static final int MOST_PER_PERSON = 5;
    private static final long PAUSE_MILLIS = 200;

    private final Map<String, Phone> phones = new ConcurrentHashMap<>();
    private final ChatService chat;
    private final ObjectMapper json;
    private final Validator validator;
    private final Duration ping;
    private final int most;

    public ChatHandler(ChatService chat, ObjectMapper json, Validator validator,
                       @Value("${mama.put.chat-ping}") Duration ping,
                       @Value("${mama.put.most-phones}") int most) {
        this.chat = chat;
        this.json = json;
        this.validator = validator;
        this.ping = ping;
        this.most = most;
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws IOException {
        Map<String, Object> known = session.getAttributes();   // from ChatDoor
        AuthUser user = (AuthUser) known.get("user");
        if (phones.size() >= most || phones.values().stream().filter(phone -> phone.user.id() == user.id())
                .count() >= MOST_PER_PERSON) {
            session.close(CloseStatus.SERVICE_OVERLOAD);
            return;
        }
        Phone phone = new Phone(session, user, (Long) known.get("orderId"),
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
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws Exception {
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
                case FromPhone.Typing typing -> chat.typing(phone.user, phone.orderId);
            }
            Thread.sleep(PAUSE_MILLIS);   // so at most five a second. The rest waits, and not in our memory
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

    public void chatChanged(long orderId) {
        phones.values().stream().filter(phone -> phone.orderId == orderId).forEach(Phone::tell);
    }

    public void typing(long orderId, long userId) {
        phones.values().stream().filter(phone -> phone.orderId == orderId && phone.user.id() != userId)
                .forEach(Phone::typing);
    }

    /** We may have missed something. A phone that has everything already gets nothing. */
    public void lookAgain() {
        phones.values().forEach(Phone::tell);
    }

    /** The app wants to stop. Each phone gets a last word, so that it goes to another copy at once. */
    @EventListener(ContextClosedEvent.class)
    public void closeAll() throws InterruptedException {
        phones.values().forEach(Phone::close);
        for (int i = 0; i < 20 && !phones.isEmpty(); i++) {
            Thread.sleep(100);   // at most two seconds, because a frozen phone takes nothing any more
        }
    }

    public int count() {
        return phones.size();
    }
}
```

## Step 5: a polite goodbye
<!-- bite: 1795e0b1-dff3-46aa-ab89-900d5f6e9c2d -->

When you put a new version online, the old app stops. Without `closeAll`, the lines are just cut. We had 460 phones connected, and all 460 saw only that the line was dead. With `closeAll`, all 460 got `1001`, and the app still stopped in about half a second.

**Why `ContextClosedEvent`, and not `@PreDestroy`?** We tried `@PreDestroy` first. By then the web server had already cut the lines.

The page has to do its part, too. If 500 phones come back in the same second, the new app has a hard start. In `chat.html`, `comeBack` gets a better waiting time:

```html
    const wait = Math.min(30_000, 1000 * 2 ** tries++);   // 1 second, 2, 4, … and at most 30
    setTimeout(connect, wait * (0.5 + Math.random() / 2));   // not everybody at the same moment
```

The first try comes after half a second to one second. If the app is still away, the wait doubles each time.

## Step 5: the rest of the page
<!-- bite: 6aeddabb-35f4-4c2a-aec0-c64d1e87c2a2 -->

Three more places in `chat.html` change. The line with the variables, and `onopen`, which starts to count again:

```html
  let tokens, socket, lastSign, tries = 0, lastTyping = 0, quiet;
```

```html
    socket.onopen = () => { tries = 0; show('Connected'); waiting.forEach(push); };   // maybe the server never got these
```

At the top of `hear`, right after `lastSign`:

```html
    if (message.type === 'typing') {
      show('Writing…');
      clearTimeout(quiet);
      quiet = setTimeout(() => socket && show('Connected'), 4000);
    }
```

And above `byId('write').onsubmit`:

```html
  byId('write').oninput = () => {   // tell the other one, but only every two seconds
    if (Date.now() - lastTyping < 2000 || socket?.readyState !== WebSocket.OPEN) return;
    lastTyping = Date.now();
    socket.send(JSON.stringify({ type: 'typing' }));
  };
```

## Step 6: the tests
<!-- bite: 98f0b699-e67d-45bb-8202-e2783d92079c -->

`chat/BusyChatTest.java` runs without Redis on purpose. So it also shows that a chat goes on when Redis is away:

```java
package com.mamaput.mamaput.chat;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.orders.RidersService;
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

/** Too many, too fast and too slow. There's no Redis here, so it also shows that a chat works without one. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = "mama.put.most-phones=8")
@ActiveProfiles("postgres")
class BusyChatTest {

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
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    AuthUser tunde;
    long dishId;
    long orderId;

    @BeforeEach
    void tundeBringsAdasOrder() {
        ada = testUsers.add(Role.CUSTOMER);
        tunde = testUsers.add(Role.RIDER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Busy rice', 1000, 10) RETURNING id", Long.class);
        orderId = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString()).id();
        riders.assign(testUsers.add(Role.STAFF), orderId, tunde.id());
    }

    @AfterEach
    void cleanUp() throws InterruptedException {
        for (int i = 0; i < 100 && handler.count() > 0; i++) {
            Thread.sleep(50);
        }
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private TestPhone connect(AuthUser user) {
        return new TestPhone(port, "/orders/" + orderId + "/chat", "Authorization", testUsers.bearer(user));
    }

    @Test
    void whoIsFastWaits() throws Exception {
        try (TestPhone adas = connect(ada); TestPhone tundes = connect(tunde)) {
            long began = System.nanoTime();
            for (int i = 1; i <= 10; i++) {
                adas.send("a" + i, "message " + i);
            }
            for (int i = 1; i <= 10; i++) {
                assertEquals(i + " other: message " + i, tundes.message());
            }
            long millis = (System.nanoTime() - began) / 1_000_000;
            assertTrue(millis >= 1800, "all ten after " + millis + " ms");   // nine pauses, and nothing is lost
        }
    }

    @Test
    void theOtherOneSeesThatYouWrite() throws Exception {
        try (TestPhone adas = connect(ada); TestPhone tundes = connect(tunde)) {
            adas.raw("{\"type\":\"typing\"}");
            assertEquals("{\"type\":\"typing\"}", tundes.next());
            assertEquals("nothing", adas.next());
            assertEquals(List.of(), chat.after(ada, orderId, 0));   // it isn't kept
        }
    }

    @Test
    void placesAreCounted() throws Exception {
        List<TestPhone> open = new ArrayList<>();
        try {
            for (int i = 0; i < 6; i++) {
                open.add(connect(ada));
            }
            assertEquals("closed 1013", open.getLast().next());   // five for one person
            for (int i = 0; i < 4; i++) {
                open.add(connect(tunde));
            }
            assertEquals("closed 1013", open.getLast().next());   // and eight for everybody
            assertEquals(8, handler.count());
        } finally {
            open.forEach(TestPhone::close);
        }
    }
}
```

`ChatTest` stays as it is, but now its news goes through a real Redis.

## Trying it
<!-- bite: f79e8a26-96c4-4d83-bffe-9804c647e923 -->

Start the app twice, the second time with `SERVER_PORT=8082`. Open the chat as Ada on port 8080, and as Tunde on 8082. Each one sees what the other one writes, and also "Writing…".

Now stop the second Redis (port 6381). Write a message as Tunde. Ada sees nothing. Start Redis again, and a moment later the message is there. She didn't have to do anything.

This is what we saw with two copies:

| What we did | What the other copy's phone got |
|---|---|
| Tunde writes | the message |
| Tunde types | `typing`, and Tunde's own phone gets nothing |
| Redis is away, and Tunde writes | nothing yet |
| Redis is back | the message, once |
| We stop the copy that Ada is on | `1001`, and it can go to the other one |

## Your project so far
<!-- bite: c2208a11-dbd2-4201-838e-9deb3ff3a5c9 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── chat/
│   │   ├── Typing.java                       ← NEW
│   │   ├── ChatHandler.java                  ← limits, a pause, a goodbye
│   │   ├── Phone.java                        ← a flag for "is writing"
│   │   └── FromPhone · ChatService           ← typing
│   └── kitchen/
│       └── RedisNews · LocalNews             ← also for the chat
├── main/resources/static/chat.html           ← waits longer each time
└── test/java/com/mamaput/mamaput/
    └── chat/BusyChatTest.java                ← NEW
```

## Common pitfalls
<!-- bite: 6ecd3a19-dfc8-4a62-8465-60f82795082f -->

1. **Sending the messages themselves through Redis.** Then each lost one leaves a hole.
2. **A list of waiting messages for each phone.** One frozen phone fills your memory. Keep the last number, and leave the rest in the database.
3. **One thread that sends to everybody.** The first frozen phone stops them all for 20 seconds.
4. **Coming back at once, all together.** Wait a bit longer each time, and add some luck.
5. **Believing that a line is a login forever.** We check it again with each message and each look into the database.

## Check your understanding
<!-- bite: ae1566d7-9d48-4488-8556-761e105d1100 -->

Try each one before you open the answer.

1. <!-- q: mcq id="21093b28" -->
   Copy B keeps Tunde's message as number 11. Then Redis is away, and the news never reaches copy A. What happens to the message?

   - [x] It's safe in PostgreSQL, and Ada's phone gets it as soon as Redis is back
   - [ ] It's lost
   - [ ] Tunde has to send it again
   - [ ] It's taken out of the database again

   <details><summary>Answer</summary>

   Only the news got lost. When A can listen again, all of its phones look once. If Ada connects again earlier, she gets it even sooner.

   </details>

2. <!-- q: open id="85f54820" -->
   A phone has message 9. The news of 10 and 11 gets lost, and the news of 12 arrives. What does the phone get, and in which order?

   <details><summary>Answer</summary>

   10, 11 and 12. The thread doesn't ask for number 12. It asks for everything after 9.

   </details>

3. <!-- q: mcq id="718f1b06" -->
   Somebody says: "A phone must always go back to the same copy of the app." Is that right for our chat?

   - [x] No, because each copy can read all messages from the same database
   - [ ] Yes, because the messages are in the memory of that copy
   - [ ] Yes, because the ticket is only good there
   - [ ] No, because Redis keeps the messages

   <details><summary>Answer</summary>

   The phone brings the number of its last message. That's all another copy needs to know.

   </details>

4. <!-- q: open id="48986bcf" -->
   Why does the page wait between half a second and one second, and not exactly one second?

   <details><summary>Answer</summary>

   When the app stops, all phones lose their line at the same moment. If they all wait exactly one second, they also come back at the same moment. With some luck in the time, they come one after the other.

   </details>

5. <!-- q: exact id="77670364" answer="2000" -->
   4,000 phones come back after a new version. Each one waits between 500 and 1,000 milliseconds. About how many come in the first 250 of those 500 milliseconds?

   <details><summary>Answer</summary>

   Half of them, so **2,000**.

   </details>

6. <!-- q: exact id="6b1d94e2" answer="6" -->
   A program sends 31 messages at once on one line. We take one, then sleep 200 milliseconds, and so on. After how many seconds is the last one kept?

   <details><summary>Answer</summary>

   There are 30 pauses before the last one: 30 × 0.2 = **6** seconds.

   </details>

7. <!-- q: open id="c3a07f5d" -->
   Tunde types for a minute, and Ada's phone is frozen all that time. How many "is writing" notes are waiting for her?

   <details><summary>Answer</summary>

   One at most. It's a flag, and it's set again and again. In a list there would be 30 of them.

   </details>

## Practice
<!-- bite: fa7fb8eb-30e3-4a48-a364-30517b71b826 -->

1. Take the line with `Thread.sleep(PAUSE_MILLIS)` out. Which test fails? Put it back.
2. Let `closeAll` do nothing. Open the chat and stop the app. Which code does your browser show in `event.code`? Put it back.
3. Ada wants to see that Tunde has read her message. What would his phone send, and would you keep it in the database? Write down your answer first, then try it.

**Done when** the chat works between two copies of the app, a message written while Redis is away arrives when it's back, and a page returns by itself after you start the app again.

## Before moving on
<!-- bite: 681e5e4e-66ca-4734-ba96-e9b532b2bc4d -->

The chat runs on many copies. A slow phone hurts only itself, a fast one is slowed down, and nothing gets lost.

So far, every app got what we thought it needs. Now Mama's nephew writes a phone app. For one screen, it has to ask our API seven times. He'd like to say in one request exactly what he needs.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|GraphQL 1]]. One address, and the client says what it wants.

## Related
<!-- bite: 815b954c-44c0-4903-9d2b-3a98fb7bdfb9 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|Previous: WebSockets 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]]: news through Redis
- [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]]: the second Redis

## About this lesson
<!-- bite: 786a130d-92d5-47e7-8f69-850997b1e021 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey 9.0.9 (a free copy of Redis). All tests pass. Two copies of the app ran at the same time, and Redis was stopped and started again. A frozen phone, a program that writes as fast as it can, and 460 phones that do nothing were tried against the running app with 256 MB of memory. We broke it on purpose seven times (nobody is told that the chat is over, silent without Redis, no pause, one person takes every place, no limit for all, you see your own "writing", told before the commit), and the tests noticed each one. Not tried: a real network with real phones, more than 460 lines, and a load balancer in front.
- **Level:** Advanced. Lesson 53, part 2 of 2 on WebSockets, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a chat on many copies of the app, lost news, backpressure in both directions, limits, and coming back after a restart.
