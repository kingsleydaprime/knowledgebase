package com.mamaput.mamaput.delivery;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.jobs.JobsStore;
import com.mamaput.mamaput.kitchen.Projector;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderAlreadyPaidException;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import com.mamaput.mamaput.orders.OrdersRepository;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.orders.WaitingForRiderException;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

/** With the real database. Only Okada Riders is played. */
@SpringBootTest
@ActiveProfiles("postgres")
class DeliveryTest {

    @Autowired
    DeliveriesService service;

    @Autowired
    DeliveriesRepository deliveries;

    @Autowired
    BookRiderJob book;

    @Autowired
    Projector projector;

    @Autowired
    StopWaitingJob stop;

    @Autowired
    OrdersService orders;

    @Autowired
    OrdersRepository ordersRepository;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoSpyBean
    JobsStore jobs;

    @MockitoBean
    OkadaClient okada;

    AuthUser ada;
    AuthUser cook;
    long dishId;
    long order;

    @BeforeEach
    void adaWantsItAtHome() {
        ada = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) VALUES ('Delivery rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString()).id();
        service.want(ada, order, "3 Akoka Road");
        when(okada.book(anyString(), anyString())).thenReturn("ok-" + order);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM delivery_diary WHERE order_id IN (SELECT id FROM orders WHERE dish_id = ?)", dishId);
        jdbc.update("DELETE FROM deliveries WHERE order_id IN (SELECT id FROM orders WHERE dish_id = ?)", dishId);
        jdbc.update("DELETE FROM refunds WHERE payment_id IN (SELECT id FROM payments WHERE order_id IN (SELECT id FROM orders WHERE dish_id = ?))", dishId);
        jdbc.update("DELETE FROM payments WHERE order_id IN (SELECT id FROM orders WHERE dish_id = ?)", dishId);
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM jobs WHERE kind IN ('book-rider', 'stop-waiting', 'cancel-booking', 'send-refund')");
        jdbc.update("DELETE FROM outbox");
        jdbc.update("DELETE FROM users WHERE id IN (?, ?)", ada.id(), cook.id());
    }

    private String status() {
        return ordersRepository.findById(order).orElseThrow().status();
    }

    private State state() {
        return deliveries.find(order).orElseThrow().state();
    }

    /** Where the kitchen sees it, a moment later. */
    private String place() {
        projector.catchUp();
        for (int i = 0; i < 100 && jdbc.queryForObject("SELECT count(*) FROM order_history WHERE on_board_at IS NULL", Integer.class) > 0; i++) {
            projector.catchUp();   // another one may be at it
        }
        return jdbc.queryForObject("SELECT place FROM kitchen_board WHERE order_id = ? AND delivery", String.class, order);
    }

    @Test
    void aGoodDay() {
        orders.markPaid(order, 2_000);
        assertEquals("awaiting_rider", status());
        verify(jobs).add(JobKind.BOOK_RIDER, order + ":1", Duration.ZERO);
        assertThrows(WaitingForRiderException.class, () -> orders.changeStatus(cook, order, "ready"));
        assertEquals("WAITING_FOR_RIDER", place());

        book.run(order + ":1");
        verify(okada).book(order + ":1", "3 Akoka Road");
        service.hear(order, new News.RiderFound(1, "ok-" + order));
        assertEquals("pending", status());
        assertEquals("TO_COOK", place());
        orders.changeStatus(cook, order, "ready");
        assertEquals(0, jdbc.queryForObject("SELECT count(*) FROM outbox WHERE event::jsonb->>'type' = 'order.ready'", Integer.class));
        service.hear(order, new News.PickedUp("ok-" + order));
        service.hear(order, new News.PickedUp("ok-" + order));   // they say it twice
        assertEquals("collected", status());
        assertEquals(1, jdbc.queryForObject("SELECT count(*) FROM outbox WHERE event::jsonb->>'type' = 'order.collected'", Integer.class));
        service.hear(order, new News.Arrived("ok-" + order));
        assertEquals(State.DELIVERED, service.get(ada, order).state());
        assertEquals(List.of("Paid[]: WANTED -> LOOKING", "Accepted[attempt=1, bookingId=ok-%d]: LOOKING -> LOOKING".formatted(order),
                "RiderFound[attempt=1, bookingId=ok-%d]: LOOKING -> COMING".formatted(order),
                "PickedUp[bookingId=ok-%d]: COMING -> ON_THE_WAY".formatted(order), "PickedUp[bookingId=ok-%d]: ON_THE_WAY -> ON_THE_WAY".formatted(order),
                "Arrived[bookingId=ok-%d]: ON_THE_WAY -> DELIVERED".formatted(order)), deliveries.diary(order));
    }

    /** Paid and "look for a rider" are one thing. Never one without the other. */
    @Test
    void ifTheJobCannotBeWrittenDownNothingIsPaid() {
        doThrow(new IllegalStateException("the lights went out")).when(jobs).add(any(), anyString(), any());
        assertThrows(IllegalStateException.class, () -> orders.markPaid(order, 2_000));
        assertEquals("pending", status());
        assertEquals(State.WANTED, state());
        assertEquals(null, ordersRepository.findById(order).orElseThrow().paidAt());
    }

    @Test
    void aSlowJobBooksNobody() {
        orders.markPaid(order, 2_000);
        service.hear(order, new News.RiderFound(1, "ok-" + order));
        book.run(order + ":1");
        verify(okada, never()).book(anyString(), anyString());
    }

    /** The answer got lost on its way. The second try uses the same reference, so they give us the same rider. */
    @Test
    void aSecondTryAsksForTheSameBooking() {
        orders.markPaid(order, 2_000);
        when(okada.book(anyString(), anyString())).thenThrow(new IllegalStateException("no answer")).thenReturn("ok-" + order);
        assertThrows(IllegalStateException.class, () -> book.run(order + ":1"));
        book.run(order + ":1");
        verify(okada, times(2)).book(order + ":1", "3 Akoka Road");
        assertEquals("ok-" + order, deliveries.find(order).orElseThrow().bookingId());
    }

    @Test
    void twoNewsAtTheSameMoment() throws Exception {
        orders.markPaid(order, 2_000);
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int i = 0; i < 8; i++) {
                threads.submit(() -> service.hear(order, new News.RiderFound(1, "ok-" + order)));
            }
        }
        assertEquals(1, deliveries.diary(order).stream().filter(line -> line.endsWith("LOOKING -> COMING")).count());
        assertEquals(9, deliveries.diary(order).size());
    }

    @Test
    void whoCollectsItThemselvesHasNoDelivery() {
        Order other = orders.place(ada, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        orders.markPaid(other.id(), 1_000);
        assertEquals("pending", ordersRepository.findById(other.id()).orElseThrow().status());
        assertThrows(NoDeliveryException.class, () -> service.get(ada, other.id()));
    }

    @Test
    void onlyForYourOwnOrderAndOnlyBeforePaying() {
        AuthUser bayo = testUsers.add(Role.CUSTOMER);
        assertThrows(OrderNotFoundException.class, () -> service.want(bayo, order, "5 Yaba Street"));
        assertThrows(OrderNotFoundException.class, () -> service.get(bayo, order));
        orders.markPaid(order, 2_000);
        assertThrows(OrderAlreadyPaidException.class, () -> service.want(ada, order, "5 Yaba Street"));
        assertEquals("3 Akoka Road", service.get(ada, order).address());
        jdbc.update("DELETE FROM users WHERE id = ?", bayo.id());
    }

    /** Its plates are still in the kitchen's way, so they count. */
    @Test
    void platesThatWaitForARiderCount() {
        long before = ordersRepository.pendingPlates();
        orders.markPaid(order, 2_000);
        assertEquals("awaiting_rider", status());
        assertEquals(before, ordersRepository.pendingPlates());
    }

    private void pays() {
        jdbc.update("INSERT INTO payments (order_id, reference, amount_kobo, status) VALUES (?, ?, 200000, 'succeeded')", order, "mp-" + order);
        orders.markPaid(order, 2_000);
    }

    private int portions() {
        return jdbc.queryForObject("SELECT portions_left FROM dishes WHERE id = ?", Integer.class, dishId);
    }

    private List<String> refunds() {
        return jdbc.queryForList("SELECT refunds.amount_kobo || ' ' || reason FROM refunds JOIN payments ON payments.id = payment_id WHERE order_id = ? ORDER BY refunds.id", String.class, order);
    }

    private List<String> jobsOf(String kind) {
        return jdbc.queryForList("SELECT about FROM jobs WHERE kind = ? ORDER BY id", String.class, kind);
    }

    /** Nobody is free, and then nobody answers. Everything goes back to where it was. */
    @Test
    void aBadDay() {
        pays();
        assertEquals(8, portions());
        book.run(order + ":1");
        verify(jobs).add(JobKind.STOP_WAITING, order + ":1", Duration.ofMinutes(10));
        service.hear(order, new News.NoRider(1));
        assertEquals(List.of("ok-" + order), jobsOf("cancel-booking"));
        when(okada.book(order + ":2", "3 Akoka Road")).thenReturn("ok-second-" + order);
        book.run(order + ":2");
        stop.run(order + ":1");   // the clock of the first attempt. It's too late to matter
        assertEquals(State.LOOKING, state());
        assertEquals("awaiting_rider", status());

        stop.run(order + ":2");
        stop.run(order + ":2");   // jobs may run twice
        assertEquals(State.CANCELLED, state());
        assertEquals("cancelled", status());
        assertEquals(10, portions());
        assertEquals(List.of("200000 no-rider"), refunds());
        assertEquals(1, jobsOf("send-refund").size());
        assertEquals(List.of("ok-" + order, "ok-second-" + order), jobsOf("cancel-booking"));
        assertEquals("no-rider", jdbc.queryForObject("SELECT event::jsonb->'data'->>'reason' FROM outbox WHERE event::jsonb->>'type' = 'order.cancelled'", String.class));
    }

    /** All of it, or nothing. A cancelled order whose money stays with us would be the worst. */
    @Test
    void ifTheRefundCannotBeWrittenDownNothingIsCancelled() {
        pays();
        doThrow(new IllegalStateException("the lights went out")).when(jobs).add(eq(JobKind.SEND_REFUND), anyString(), any());
        assertThrows(IllegalStateException.class, () -> service.cancel(ada, order));
        assertEquals("awaiting_rider", status());
        assertEquals(8, portions());
        assertEquals(List.of(), refunds());
    }

    @Test
    void whatTheStaffGaveBackIsNotGivenBackTwice() {
        pays();
        jdbc.update("INSERT INTO refunds (payment_id, amount_kobo, reason, status) SELECT id, 50000, 'staff', 'processed' FROM payments WHERE order_id = ?", order);
        jdbc.update("INSERT INTO refunds (payment_id, amount_kobo, reason, status) SELECT id, 70000, 'staff', 'failed' FROM payments WHERE order_id = ?", order);
        service.cancel(ada, order);
        assertEquals(List.of("50000 staff", "70000 staff", "150000 customer-cancelled"), refunds());
    }

    @Test
    void adaChangesHerMind() {
        assertThrows(TooLateToCancelException.class, () -> service.cancel(ada, order));   // not paid: it ends by itself
        pays();
        AuthUser bayo = testUsers.add(Role.CUSTOMER);
        assertThrows(OrderNotFoundException.class, () -> service.cancel(bayo, order));
        jdbc.update("DELETE FROM users WHERE id = ?", bayo.id());
        assertEquals(State.CANCELLED, service.cancel(ada, order).state());
        assertEquals(State.CANCELLED, service.cancel(ada, order).state());   // twice is once
        assertEquals(List.of("200000 customer-cancelled"), refunds());
    }

    @Test
    void nobodyStopsACookWhoIsCooking() {
        pays();
        service.hear(order, new News.RiderFound(1, "ok-" + order));
        assertThrows(TooLateToCancelException.class, () -> service.cancel(ada, order));
        assertEquals("pending", status());
        assertEquals(List.of(), refunds());
    }

    /** Ada cancels in the same moment in which a rider is found. One of them is first, and both ends are clean. */
    @Test
    void cancelledAndFoundAtTheSameMoment() throws Exception {
        pays();
        try (var threads = Executors.newFixedThreadPool(2)) {
            threads.submit(() -> service.cancel(ada, order));
            threads.submit(() -> service.hear(order, new News.RiderFound(1, "ok-" + order)));
        }
        if (state() == State.CANCELLED) {
            assertEquals(List.of("ok-" + order), jobsOf("cancel-booking"));
            assertEquals(10, portions());
        } else {
            assertEquals(State.COMING, state());
            assertEquals(List.of(), refunds());
        }
    }
}
