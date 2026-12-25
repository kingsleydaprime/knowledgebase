package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.events.Outbox;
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
import org.springframework.test.util.AopTestUtils;

@SpringBootTest
@ActiveProfiles("postgres")
class PaidEventTest {

    private static final SeenPayment PAID = new SeenPayment("success", 200_000, "NGN", 1_500);

    @Autowired
    PaymentsService service;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoSpyBean
    Outbox outbox;

    AuthUser ada;
    long dishId;
    Order order;
    Payment payment;

    @BeforeEach
    void adaStartsToPay() {
        ada = testUsers.add(Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Paid event test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        payment = payments.create(order.id(), "mp-" + UUID.randomUUID(), 200_000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM outbox");
        jdbc.update("DELETE FROM payments WHERE order_id = ?", order.id());
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private int events() {
        return jdbc.queryForObject("SELECT count(*) FROM outbox WHERE event::jsonb->>'type' = 'order.paid' "
                + "AND event::jsonb->'data'->>'orderId' = ?", Integer.class, String.valueOf(order.id()));
    }

    @Test
    void threeWebhooksSayItOnce() {
        for (int i = 0; i < 3; i++) {
            service.settle(payment.reference(), PAID);
        }
        assertEquals(1, events());
    }

    @Test
    void paidAndItsEventComeTogetherOrNotAtAll() {
        Outbox inside = AopTestUtils.getUltimateTargetObject(outbox);   // past the check for a transaction
        doThrow(new IllegalStateException("crash")).when(inside).say(any());
        assertThrows(IllegalStateException.class, () -> service.settle(payment.reference(), PAID));
        assertNull(orders.get(ada, order.id()).paidAt());
        assertEquals("started", payments.findById(payment.id()).orElseThrow().status());
        assertEquals(0, events());
    }
}
