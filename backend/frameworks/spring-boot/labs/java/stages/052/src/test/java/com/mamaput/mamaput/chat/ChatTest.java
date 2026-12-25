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
