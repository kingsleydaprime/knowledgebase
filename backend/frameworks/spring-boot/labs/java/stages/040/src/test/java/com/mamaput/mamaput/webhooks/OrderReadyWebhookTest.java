package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Stream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

@SpringBootTest
@ActiveProfiles("postgres")
class OrderReadyWebhookTest {

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoSpyBean   // the real one, but a test can make it fail
    WebhookDeliveries deliveries;

    AuthUser cook;
    long dishId;
    Order order;

    @BeforeEach
    void aPaidOrder() {
        jdbc.update("DELETE FROM webhook_deliveries");   // other tests make orders ready too
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Webhook test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(cook, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        orders.markPaid(order.id(), 1000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM webhook_deliveries");
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    @Test
    void twoTapsWriteOneWebhook() {
        orders.changeStatus(cook, order.id(), "ready");
        orders.changeStatus(cook, order.id(), "ready");
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM webhook_deliveries", Integer.class));
    }

    @Test
    void noWebhookMeansNotReady() {
        doThrow(new IllegalStateException("crash")).when(deliveries).add(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> orders.changeStatus(cook, order.id(), "ready"));
        assertEquals("pending", orders.get(cook, order.id()).status());
    }

    @Test
    void fourSendersNeverTakeTheSameOne() throws Exception {
        for (int i = 0; i < 100; i++) {
            deliveries.add(UUID.randomUUID(), "https://okada.test", "{}");
        }
        List<Future<List<UUID>>> senders = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(4)) {
            for (int i = 0; i < 4; i++) {
                senders.add(threads.submit(() -> Stream.generate(deliveries::claimNext)
                        .takeWhile(next -> next.isPresent()).map(next -> next.get().id()).toList()));
            }
        }
        List<UUID> taken = new ArrayList<>();
        for (Future<List<UUID>> sender : senders) {
            taken.addAll(sender.get());
        }
        assertEquals(100, taken.size());
        assertEquals(100, taken.stream().distinct().count());
    }
}
