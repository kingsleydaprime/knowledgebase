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
