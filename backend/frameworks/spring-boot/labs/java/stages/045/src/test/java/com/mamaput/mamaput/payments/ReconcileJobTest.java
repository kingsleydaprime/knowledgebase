package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.contains;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.shared.Mailer;
import java.time.Instant;
import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** Uses a day in 2001, so that it can't meet the payments of other tests. */
@SpringBootTest
@ActiveProfiles("postgres")
class ReconcileJobTest {

    private static final LocalDate DAY = LocalDate.of(2001, 3, 9);

    @Autowired
    ReconcileJob job;

    @Autowired
    ReconciliationReports reports;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    Ledger ledger;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    PaymentProvider paystack;

    @MockitoBean
    Mailer mailer;

    long dishId;
    long orderId;
    String reference;

    @BeforeEach
    void anOrderWithAPayment() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira) "
                + "VALUES ('Reconcile test rice', 3000) RETURNING id", Long.class);
        orderId = jdbc.queryForObject("INSERT INTO orders (dish_id, quantity, total_naira) "
                + "VALUES (?, 1, 3000) RETURNING id", Long.class, dishId);
        reference = "mp-" + System.nanoTime();
        payments.create(orderId, reference, 300_000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM payments WHERE order_id = ?", orderId);
        jdbc.update("DELETE FROM orders WHERE id = ?", orderId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM reconciliation_reports WHERE day = ?", DAY);
    }

    private void paystackLists(String status, int feesKobo) {
        when(paystack.paidBetween(DAY.minusDays(1), DAY.plusDays(1))).thenReturn(List.of(new SeenTransaction(
                reference, status, 300_000, "NGN", feesKobo, Instant.parse("2001-03-09T12:00:00Z"))));
    }

    private ReconciliationReport report() {
        job.run(DAY.toString());
        return reports.of(DAY).orElseThrow();
    }

    /** We counted it that day, with a fee of 14,500 in the books. */
    private void weCountedIt() {
        payments.markSucceeded(reference);
        ledger.post(Movement.capture(reference, 300_000, 14_500));
        jdbc.update("UPDATE payments SET settled_at = '2001-03-09T22:59:59Z' WHERE reference = ?", reference);
    }

    @Test
    void aPaymentWeNeverHeardOfIsCountedNow() {
        paystackLists("success", 14_500);
        assertEquals(new ReconciliationReport(DAY, 0, 1, List.of()), report());
        assertEquals("succeeded", payments.findByReference(reference).orElseThrow().status());
        assertEquals(new ReconciliationReport(DAY, 1, 0, List.of()), report());   // the second run replaces the first
        verify(mailer, never()).send(any(), any(), any());
    }

    @Test
    void moneyThatPaystackDoesNotKnowIsAnAlarm() {
        weCountedIt();
        when(paystack.verify(reference)).thenReturn(new SeenPayment("unknown", 0, "NGN", null));
        assertEquals("only-here", report().problems().get(0).kind());
        verify(mailer).send(anyString(), eq("1 payment problems on 2001-03-09"), contains(reference));
    }

    @Test
    void aLateListIsNoAlarm() {
        weCountedIt();
        when(paystack.verify(reference)).thenReturn(new SeenPayment("reversed", 300_000, "NGN", 14_500));
        assertEquals(List.of(), report().problems());
    }

    @Test
    void aWrongFeeIsPutRightWithACorrection() {
        weCountedIt();
        paystackLists("success", 15_000);
        assertEquals(new Problem("wrong-fee", reference, "our books say 14500 kobo, and they kept 15000"),
                report().problems().get(0));
        ledger.post(new Movement("correction:" + reference,
                Map.of(Account.MAMA_PUT, -500L, Account.PAYSTACK_FEES, 500L)));
        assertEquals(new ReconciliationReport(DAY, 1, 0, List.of()), report());
    }

    @Test
    void whatWasPaidAndWentBackStaysAProblem() {
        paystackLists("reversed", 14_500);   // we never heard of it, and somebody already gave it back
        assertEquals("not-settled", report().problems().get(0).kind());
    }

    @Test
    void withoutTheirListThereIsNoReport() {
        when(paystack.paidBetween(any(), any())).thenThrow(new PaymentCompanyException());
        assertThrows(PaymentCompanyException.class, () -> job.run(DAY.toString()));
        assertTrue(reports.of(DAY).isEmpty());
    }

    @Test
    void anOldRefundWithoutAnAnswerIsMentioned() {
        weCountedIt();
        paystackLists("success", 14_500);
        jdbc.update("INSERT INTO refunds (payment_id, amount_kobo, reason, status, created_at) SELECT id, 500, 'staff', "
                + "'sending', now() - interval '61 minutes' FROM payments WHERE reference = ?", reference);
        try {
            assertEquals("refund-stuck", report().problems().get(0).kind());
        } finally {
            jdbc.update("DELETE FROM refunds WHERE payment_id = (SELECT id FROM payments WHERE reference = ?)", reference);
        }
    }
}
