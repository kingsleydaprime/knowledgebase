package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyInt;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** Every test starts with a payment of 300,000 kobo that has come in. */
@SpringBootTest
@ActiveProfiles("postgres")
class RefundsTest {

    @Autowired
    RefundsService service;

    @Autowired
    RefundJob job;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    PaymentProvider paystack;

    AuthUser cook;
    long dishId;
    long orderId;
    String reference;

    @BeforeEach
    void aPaymentCameIn() {
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira) "
                + "VALUES ('Refund test rice', 3000) RETURNING id", Long.class);
        orderId = jdbc.queryForObject("INSERT INTO orders (dish_id, quantity, total_naira) "
                + "VALUES (?, 1, 3000) RETURNING id", Long.class, dishId);
        reference = newPayment();
    }

    private String newPayment() {
        String made = payments.create(orderId, "mp-" + UUID.randomUUID(), 300_000).reference();
        payments.markSucceeded(made);
        return made;
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM refunds WHERE payment_id IN (SELECT id FROM payments WHERE order_id = ?)", orderId);
        jdbc.update("DELETE FROM payments WHERE order_id = ?", orderId);
        jdbc.update("DELETE FROM orders WHERE id = ?", orderId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private long ask(int amountKobo) {
        return service.request(cook, reference, amountKobo).id();
    }

    private String statusOf(long id) {
        return service.of(reference).stream().filter(refund -> refund.id() == id).findFirst().orElseThrow().status();
    }

    private int inTheBooks(long id) {
        return jdbc.queryForObject("SELECT count(*) FROM ledger_movements WHERE reference = ?", Integer.class, "refund:" + id);
    }

    @Test
    void neverGivesBackMoreThanCameIn() {
        ask(100_000);
        assertEquals("Only 200000 kobo of this payment can still go back.",
                assertThrows(RefundTooLargeException.class, () -> ask(200_001)).getMessage());
        ask(200_000);
        assertThrows(RefundTooLargeException.class, () -> ask(1));
    }

    @Test
    void tenCooksAtOnceGiveItBackOnce() throws Exception {
        for (int round = 0; round < 20; round++) {
            String paid = newPayment();
            CountDownLatch start = new CountDownLatch(1);
            List<Future<RefundView>> answers = new ArrayList<>();
            try (var threads = Executors.newFixedThreadPool(10)) {
                for (int i = 0; i < 10; i++) {
                    answers.add(threads.submit(() -> {
                        start.await();
                        return service.request(cook, paid, 300_000);
                    }));
                }
                start.countDown();
            }
            assertEquals(1, answers.stream().filter(answer -> answer.state() == Future.State.SUCCESS).count());
        }
    }

    @Test
    void noMoneyCameSoNoneGoesBack() {
        String started = payments.create(orderId, "mp-" + UUID.randomUUID(), 300_000).reference();
        assertThrows(PaymentNotSucceededException.class, () -> service.request(cook, started, 1));
        assertThrows(PaymentNotFoundException.class, () -> service.request(cook, "mp-nobody", 1));
    }

    @Test
    void theBooksChangeOnlyWhenPaystackIsDone() {
        when(paystack.refund(reference, 50_000)).thenReturn("no-1-" + reference);
        long id = ask(50_000);
        job.run(String.valueOf(id));
        assertEquals("pending", statusOf(id));
        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-1-" + reference, 50_000, "processing")),
                List.of(new SeenRefund("no-1-" + reference, 50_000, "processed")));
        service.check(reference);
        assertEquals(0, inTheBooks(id));
        service.check(reference);
        service.check(reference);
        assertEquals("processed", statusOf(id));
        assertEquals(1, inTheBooks(id));
    }

    @Test
    void withoutAnAnswerItIsNeverSentAgain() {
        when(paystack.refund(any(), anyInt())).thenThrow(new PaymentCompanyException());
        long id = ask(50_000);
        job.run(String.valueOf(id));
        job.run(String.valueOf(id));
        verify(paystack, times(1)).refund(reference, 50_000);
        assertEquals("sending", statusOf(id));

        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-5-" + reference, 70_000, "processed")));
        service.check(reference);
        assertEquals("sending", statusOf(id));   // that's another one, so they don't know ours
        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-2-" + reference, 50_000, "pending")));
        service.check(reference);
        assertEquals("pending", statusOf(id));   // they had it all the time
    }

    @Test
    void aRefusedRefundDoesNotCount() {
        when(paystack.refund(any(), anyInt())).thenThrow(new RefundRefusedException("status 400"));
        long id = ask(300_000);
        job.run(String.valueOf(id));
        assertEquals("failed", statusOf(id));
        ask(300_000);   // so it can be asked for again
    }

    @Test
    void aFailedOrForeignRefundStaysOutOfTheBooks() {
        when(paystack.refund(reference, 50_000)).thenReturn("no-3-" + reference);
        long id = ask(50_000);
        job.run(String.valueOf(id));
        when(paystack.refundsOf(reference)).thenReturn(List.of(new SeenRefund("no-3-" + reference, 50_000, "failed"),
                new SeenRefund("no-4-" + reference, 70_000, "processed")));   // somebody used Paystack's website
        service.check(reference);
        assertEquals("failed", statusOf(id));
        assertEquals(0, inTheBooks(id));
    }
}
