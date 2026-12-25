package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderCancelledException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.orders.PriceChangedException;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** The pot has 10 plates, and one costs 1,000 naira. */
@SpringBootTest
@ActiveProfiles("postgres")
class CancelUnpaidTest {

    private static final SeenPayment NOT_YET = new SeenPayment("abandoned", 200_000, "NGN", null);
    private static final SeenPayment PAID = new SeenPayment("success", 200_000, "NGN", 3_000);

    @Autowired
    CancelUnpaidJob job;

    @Autowired
    OrdersService orders;

    @Autowired
    PaymentsService service;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    PaymentProvider paystack;

    AuthUser bayo;
    long dishId;

    @BeforeEach
    void aPotOfRice() {
        bayo = testUsers.add(Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Cancel test rice', 1000, 10) RETURNING id", Long.class);
        when(paystack.verify(anyString())).thenReturn(NOT_YET);
    }

    @AfterEach
    void cleanUp() {
        String ours = " IN (SELECT p.id FROM payments p JOIN orders o ON o.id = order_id WHERE dish_id = ?)";
        jdbc.update("DELETE FROM refunds WHERE payment_id" + ours, dishId);
        jdbc.update("DELETE FROM payments WHERE id" + ours, dishId);
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    /** Two plates, placed some minutes ago. */
    private Order order(int minutesAgo) {
        Order order = orders.place(bayo, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        jdbc.update("UPDATE orders SET created_at = now() - ? * interval '1 minute' WHERE id = ?", minutesAgo, order.id());
        return order;
    }

    private String payment(Order order) {
        return payments.create(order.id(), "mp-" + UUID.randomUUID(), 200_000).reference();
    }

    private String status(Order order) {
        return orders.get(bayo, order.id()).status();
    }

    private int platesLeft() {
        return jdbc.queryForObject("SELECT portions_left FROM dishes WHERE id = ?", Integer.class, dishId);
    }

    @Test
    void afterHalfAnHourThePlatesGoBack() {
        Order old = order(31);
        Order young = order(29);
        Order paid = order(31);
        orders.markPaid(paid.id(), 2_000);
        assertEquals(4, platesLeft());
        job.run("now");
        job.run("now");   // a job may run twice
        assertEquals("cancelled pending pending", status(old) + " " + status(young) + " " + status(paid));
        assertEquals(6, platesLeft());
    }

    @Test
    void weAskPaystackFirst() {
        Order paidButTheNewsGotLost = order(31);
        String reference = payment(paidButTheNewsGotLost);
        when(paystack.verify(reference)).thenReturn(PAID);
        Order nobodyKnows = order(32);
        String silent = payment(nobodyKnows);
        when(paystack.verify(silent)).thenThrow(new PaymentCompanyException());
        Order abandoned = order(31);
        payment(abandoned);
        job.run("now");
        assertTrue(orders.get(bayo, paidButTheNewsGotLost.id()).paidAt() != null);
        assertEquals("pending pending cancelled",
                status(paidButTheNewsGotLost) + " " + status(nobodyKnows) + " " + status(abandoned));
    }

    @Test
    void moneyThatComesTooLateGoesBack() {
        Order order = order(31);
        String reference = payment(order);
        job.run("now");
        assertEquals(Outcome.SENT_BACK, service.settle(reference, PAID));
        assertEquals("cancelled", status(order));
    }

    @Test
    void cancelledIsTheEnd() {
        Order order = order(31);
        assertTrue(orders.cancelUnpaid(order.id()));
        AuthUser cook = testUsers.add(Role.STAFF);
        assertThrows(OrderCancelledException.class, () -> orders.changeStatus(cook, order.id(), "pending"));
        assertThrows(OrderCancelledException.class, () -> service.startCheckout(bayo, order.id()));
        assertFalse(orders.cancelUnpaid(order.id()));
        assertEquals(10, platesLeft());
    }

    /** The payment and the job meet at the same moment. Either she has food, or her money goes back. */
    @Test
    void payingWhileWeCancel() throws Exception {
        for (int round = 0; round < 10; round++) {
            Order order = order(31);
            String reference = payment(order);
            AtomicInteger paid = new AtomicInteger();
            try (var threads = Executors.newFixedThreadPool(2)) {
                threads.submit(() -> service.settle(reference, PAID) == Outcome.PAID ? paid.incrementAndGet() : 0);
                threads.submit(() -> orders.cancelUnpaid(order.id()));
            }
            assertEquals(paid.get() == 1 ? "pending" : "cancelled", status(order));
            jdbc.update("UPDATE orders SET status = 'collected' WHERE id = ? AND status = 'pending'", order.id());
            jdbc.update("UPDATE dishes SET portions_left = 10 WHERE id = ?", dishId);
        }
    }

    /** Two calls with one key at the same time, and a price that doesn't fit any more. */
    @Test
    void theAgreedTotalHolds() {
        AtomicInteger placed = new AtomicInteger();
        String key = "quote-" + UUID.randomUUID();
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int i = 0; i < 8; i++) {
                threads.submit(() -> {
                    orders.placeFor(bayo, new PlaceOrder(dishId, 2), key, 2_000);
                    placed.incrementAndGet();
                });
            }
        }
        assertTrue(placed.get() >= 1);
        assertEquals(8, platesLeft());
        jdbc.update("UPDATE dishes SET price_naira = 1500 WHERE id = ?", dishId);
        assertThrows(PriceChangedException.class,
                () -> orders.placeFor(bayo, new PlaceOrder(dishId, 2), key + "2", 2_000));
        assertEquals(8, platesLeft());
    }
}
