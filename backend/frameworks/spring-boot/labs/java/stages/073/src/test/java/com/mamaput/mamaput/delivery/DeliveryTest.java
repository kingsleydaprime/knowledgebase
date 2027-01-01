package com.mamaput.mamaput.delivery;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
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
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM jobs WHERE kind = 'book-rider'");
        jdbc.update("DELETE FROM outbox");
        jdbc.update("DELETE FROM users WHERE id IN (?, ?)", ada.id(), cook.id());
    }

    private String status() {
        return ordersRepository.findById(order).orElseThrow().status();
    }

    private State state() {
        return deliveries.find(order).orElseThrow().state();
    }

    @Test
    void aGoodDay() {
        orders.markPaid(order, 2_000);
        assertEquals("awaiting_rider", status());
        verify(jobs).add(JobKind.BOOK_RIDER, order + ":1", Duration.ZERO);
        assertThrows(WaitingForRiderException.class, () -> orders.changeStatus(cook, order, "ready"));
        assertEquals(List.of(), orders.toCook(cook).stream().filter(one -> one.id() == order).toList());

        book.run(order + ":1");
        verify(okada).book(order + ":1", "3 Akoka Road");
        service.hear(order, new News.RiderFound(1, "ok-" + order));
        assertEquals("pending", status());
        assertEquals(1, orders.toCook(cook).stream().filter(one -> one.id() == order).count());
        orders.changeStatus(cook, order, "ready");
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
}
