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
