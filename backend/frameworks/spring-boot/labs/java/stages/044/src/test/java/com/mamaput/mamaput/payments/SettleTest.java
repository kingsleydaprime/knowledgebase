package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrderNotPaidException;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** One plate costs 1,000 naira here, so 100,000 kobo. */
@SpringBootTest
@ActiveProfiles("postgres")
class SettleTest {

    private static final SeenPayment PAID = new SeenPayment("success", 100_000, "NGN", 1_500);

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

    AuthUser ada;
    long dishId;
    Order order;
    String reference;

    @BeforeEach
    void adaStartsToPay() {
        ada = testUsers.add(Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Settle test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        reference = newPayment();
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM refunds WHERE payment_id IN (SELECT id FROM payments WHERE order_id = ?)", order.id());
        jdbc.update("DELETE FROM payments WHERE order_id = ?", order.id());
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private String newPayment() {
        return payments.create(order.id(), "mp-" + UUID.randomUUID(), 100_000).reference();
    }

    private Order orderNow() {
        return orders.get(ada, order.id());
    }

    @Test
    void theSameNewsTwentyTimesCountsOnce() throws Exception {
        List<Future<Outcome>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                answers.add(threads.submit(() -> service.settle(reference, PAID)));
            }
        }
        List<Outcome> outcomes = new ArrayList<>();
        for (Future<Outcome> answer : answers) {
            outcomes.add(answer.get());
        }
        assertEquals(1, Collections.frequency(outcomes, Outcome.PAID));
        assertEquals(19, Collections.frequency(outcomes, Outcome.ALREADY_COUNTED));
        assertNotNull(orderNow().paidAt());
    }

    @Test
    void onlyTheRightAmountInNairaCounts() {
        assertEquals(Outcome.NEEDS_A_PERSON, service.settle(reference, new SeenPayment("success", 1000, "NGN", 15)));
        assertEquals(Outcome.NEEDS_A_PERSON, service.settle(reference, new SeenPayment("success", 100_000, "GHS", 1_500)));
        assertEquals(Outcome.UNKNOWN, service.settle("mp-nobody", PAID));
        assertNull(orderNow().paidAt());
    }

    @Test
    void aCustomerWhoIsStillTypingCanStillPay() {
        assertEquals(Outcome.WAITING, service.settle(reference, new SeenPayment("ongoing", 100_000, "NGN", null)));
        assertEquals(Outcome.FAILED, service.settle(reference, new SeenPayment("failed", 100_000, "NGN", null)));
        assertEquals(Outcome.PAID, service.settle(reference, PAID));   // her second card worked
    }

    @Test
    void payingInTwoTabsSendsTheSecondBackOnce() {
        String otherTab = newPayment();
        assertEquals(Outcome.PAID, service.settle(reference, PAID));
        assertEquals(Outcome.SENT_BACK, service.settle(otherTab, PAID));
        assertEquals(Outcome.ALREADY_COUNTED, service.settle(otherTab, PAID));
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM refunds r JOIN jobs j ON j.about = r.id::text "
                + "AND j.kind = 'send-refund' WHERE r.amount_kobo = 100000 AND r.reason = 'not-needed' "
                + "AND r.payment_id = (SELECT id FROM payments WHERE reference = ?)", Integer.class, otherTab));
    }

    @Test
    void theBooksSayWhereEveryKoboWent() {
        service.settle(reference, PAID);
        service.settle(reference, PAID);
        assertEquals(List.of("customers -100000", "mama_put 98500", "paystack_fees 1500"), jdbc.queryForList(
                "SELECT account || ' ' || amount_kobo FROM ledger_entries JOIN ledger_movements m ON m.id = movement_id "
                        + "WHERE m.reference = 'capture:' || ? ORDER BY account", String.class, reference));
    }

    @Test
    void payingForOnePlateDoesNotBuyFive() {
        orders.changeQuantity(ada, order.id(), 5);   // after she opened the page for one plate
        assertEquals(Outcome.SENT_BACK, service.settle(reference, PAID));
        assertNull(orderNow().paidAt());
    }

    @Test
    void aPaidOrderIsCookedAndStaysAsItIs() {
        AuthUser cook = testUsers.add(Role.STAFF);
        assertThrows(OrderNotPaidException.class, () -> orders.changeStatus(cook, order.id(), "ready"));
        service.settle(reference, PAID);
        assertThrows(OrderAlreadyPaidException.class, () -> orders.changeQuantity(ada, order.id(), 5));
        assertEquals("ready", orders.changeStatus(cook, order.id(), "ready").status());
    }
}
