package com.mamaput.mamaput.kitchen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doAnswer;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.Transactions;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

/** Real connections, because that's where streams go wrong. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"mama.put.screen-ping=100ms",
                "mama.put.screen-life=1h", "mama.put.most-screens=3"})
@ActiveProfiles("postgres")
class KitchenStreamTest {

    @LocalServerPort
    int port;

    @MockitoSpyBean   // the real one, but we can step in
    PgBoard board;

    @Autowired
    OrdersService orders;

    @Autowired
    Screens screens;

    @Autowired
    Transactions transactions;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    AuthUser cook;
    long dishId;
    Order order;

    @BeforeEach
    void adaOrders() {
        cleanUp();
        ada = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Stream test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM order_history WHERE dish = 'Stream test rice'");
        jdbc.update("DELETE FROM kitchen_board WHERE dish = 'Stream test rice'");
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private Listener kitchen() throws Exception {
        return new Listener(port, "/kitchen/orders/stream", testUsers.bearer(cook));
    }

    private void pay() {
        transactions.inTransaction(() -> orders.markPaid(order.id(), 2000));
    }

    private String rice(String status) {
        return "\"dish\":\"Stream test rice\",\"quantity\":2,\"status\":\"" + status + "\"";
    }

    @Test
    void aPaidOrderShowsUpByItself() throws Exception {
        try (Listener screen = kitchen()) {
            assertEquals("text/event-stream", screen.response.headers().firstValue("Content-Type").orElseThrow());
            String all = screen.message();
            assertTrue(all.startsWith("all-orders [") && !all.contains("Stream test rice"), all);
            assertEquals("nothing", screen.message());   // she hasn't paid yet

            pay();
            String paid = screen.message();
            assertTrue(paid.startsWith("order {\"id\":" + order.id()) && paid.contains(rice("pending")), paid);

            orders.changeStatus(cook, order.id(), "ready");
            assertTrue(screen.message().contains(rice("ready")));
        }
    }

    @Test
    void aPaymentThatIsRolledBackIsNeverTold() throws Exception {
        try (Listener screen = kitchen()) {
            screen.message();
            try {
                transactions.inTransaction(() -> {
                    orders.markPaid(order.id(), 2000);
                    throw new IllegalStateException("the rest went wrong");
                });
            } catch (IllegalStateException expected) {
                // that's what this test is about
            }
            assertEquals("nothing", screen.message());
        }
    }

    @Test
    void anOrderThatIsPaidWhileWeLookIsNotLost() throws Exception {
        doAnswer(call -> {
            Object list = call.callRealMethod();   // we have the list, and Ada isn't in it
            pay();                                 // and right now she pays
            return list;
        }).when(board).open();
        try (Listener screen = kitchen()) {
            assertFalse(screen.message().contains("Stream test rice"));
            assertTrue(screen.message().contains(rice("pending")));
        }
    }

    @Test
    void whoComesBackGetsEverythingThatHappened() throws Exception {
        try (Listener screen = kitchen()) {
            screen.message();
        }
        pay();   // the Wi-Fi was gone
        try (Listener screen = kitchen()) {
            assertTrue(screen.message().contains(rice("pending")));
        }
    }

    @Test
    void thereIsRoomForThreeAndWhoLeavesMakesRoom() throws Exception {
        waitFor(0);
        try (Listener one = kitchen(); Listener two = kitchen(); Listener three = kitchen()) {
            waitFor(3);
            try (Listener oneTooMany = kitchen()) {
                assertEquals(503, oneTooMany.response.statusCode());
                assertTrue(oneTooMany.next().contains("too-many-screens"));
            }
        }
        waitFor(0);
    }

    private void waitFor(int count) throws InterruptedException {
        for (int i = 0; i < 100 && screens.count() != count; i++) {
            Thread.sleep(50);
        }
        assertEquals(count, screens.count());
    }
}
