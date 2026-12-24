package com.mamaput.mamaput.payments;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.contains;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.Mailer;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

@SpringBootTest
@ActiveProfiles("postgres")
class ReceiptTest {

    private static final SeenPayment PAID = new SeenPayment("success", 200_000, "NGN", 1_500);

    @Autowired
    PaymentsService service;

    @Autowired
    PaymentsRepository payments;

    @Autowired
    OrdersService orders;

    @Autowired
    ReceiptJob receiptJob;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    Mailer mailer;

    @MockitoSpyBean
    JobsStore jobs;

    AuthUser ada;
    long dishId;
    Order order;
    Payment payment;

    @BeforeEach
    void adaStartsToPay() {
        ada = testUsers.add(Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Receipt test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        payment = payments.create(order.id(), "mp-" + UUID.randomUUID(), 200_000);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM payments WHERE order_id = ?", order.id());
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private int receiptJobs() {
        return jdbc.queryForObject("SELECT count(*) FROM jobs WHERE kind = 'send-receipt' AND about = ?",
                Integer.class, String.valueOf(payment.id()));
    }

    @Test
    void threeWebhooksMakeOneReceipt() {
        for (int i = 0; i < 3; i++) {
            service.settle(payment.reference(), PAID);
        }
        assertEquals(1, receiptJobs());
        receiptJob.run(String.valueOf(payment.id()));
        receiptJob.run(String.valueOf(payment.id()));
        verify(mailer, times(1)).send(anyString(), anyString(), contains("₦2,000"));
    }

    @Test
    void paidAndReceiptComeTogetherOrNotAtAll() {
        doThrow(new IllegalStateException("crash")).when(jobs).add(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> service.settle(payment.reference(), PAID));
        assertNull(orders.get(ada, order.id()).paidAt());
        assertEquals("started", payments.findById(payment.id()).orElseThrow().status());
    }

    @Test
    void noMailMeansNotSent() {
        service.settle(payment.reference(), PAID);
        doThrow(new IllegalStateException("mail is down")).when(mailer).send(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> receiptJob.run(String.valueOf(payment.id())));
        assertEquals(false, payments.findById(payment.id()).orElseThrow().receiptSent());
    }
}
