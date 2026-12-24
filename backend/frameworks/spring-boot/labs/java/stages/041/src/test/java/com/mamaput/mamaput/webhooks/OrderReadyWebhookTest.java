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
import java.util.UUID;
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
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM jobs JOIN webhook_deliveries d ON d.id::text = about "
                + "WHERE kind = 'send-webhook'", Integer.class));
    }

    @Test
    void noWebhookMeansNotReady() {
        doThrow(new IllegalStateException("crash")).when(deliveries).add(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> orders.changeStatus(cook, order.id(), "ready"));
        assertEquals("pending", orders.get(cook, order.id()).status());
    }
}
