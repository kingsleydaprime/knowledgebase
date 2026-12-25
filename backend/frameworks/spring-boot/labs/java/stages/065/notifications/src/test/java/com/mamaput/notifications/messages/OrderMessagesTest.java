package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.doNothing;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.notifications.events.Event;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import tools.jackson.databind.json.JsonMapper;

/** Needs the database of notifications. The app and the mail are played by Mockito. */
@SpringBootTest
class OrderMessagesTest {

    @Autowired
    OrderMessages messages;

    @Autowired
    Reviews reviews;

    @Autowired
    JdbcTemplate jdbc;

    @Autowired
    JsonMapper json;

    @MockitoBean
    Customers customers;

    @MockitoBean
    Mailer mailer;

    @BeforeEach
    void nothingSentYet() {
        jdbc.update("DELETE FROM sent_messages");
        jdbc.update("DELETE FROM reviews");
        when(customers.find(7)).thenReturn(Optional.of(new Contact("Bayo", "bayo@test.example")));
    }

    private Event event(String type, int version, String data) {
        return new Event(UUID.randomUUID(), type, version, Instant.now(), json.readTree(data));
    }

    private Event paid() {
        return event("order.paid", 1, "{\"orderId\": 42, \"customerId\": 7, \"totalNaira\": 3000}");
    }

    private Event news(String type) {
        return event(type, 1, "{\"orderId\": 42, \"customerId\": 7}");
    }

    private int rows(String table) {
        return jdbc.queryForObject("SELECT count(*) FROM " + table, Integer.class);
    }

    private void anHourLater() {
        jdbc.update("UPDATE reviews SET ask_at = ask_at - interval '1 hour'");
        reviews.askNow();
    }

    private void verifyMails(int howMany) {
        verify(mailer, times(howMany)).send(any(), any(), any());
    }

    @Test
    void theSameEventTwiceIsOneReceipt() {
        Event paid = paid();
        messages.hear(paid);
        messages.hear(paid);
        verify(mailer, times(1)).send("bayo@test.example", "Your receipt for order 42", "Thank you, Bayo! We got ₦3,000.");
        verifyMails(1);
    }

    /** The first copy is in the middle of sending when the second one starts. */
    @Test
    void twoCopiesAtTheSameMomentAreOneReceipt() throws Exception {
        CountDownLatch sending = new CountDownLatch(1);
        CountDownLatch goOn = new CountDownLatch(1);
        doAnswer(call -> {
            sending.countDown();
            assertTrue(goOn.await(10, TimeUnit.SECONDS));
            return null;
        }).when(mailer).send(any(), any(), any());
        Event paid = paid();
        try (ExecutorService pool = Executors.newFixedThreadPool(2)) {
            Future<?> first = pool.submit(() -> messages.hear(paid));
            assertTrue(sending.await(10, TimeUnit.SECONDS));
            Future<?> second = pool.submit(() -> messages.hear(paid));
            Thread.sleep(300);   // so that the second one gets to the row and waits there
            goOn.countDown();
            first.get(10, TimeUnit.SECONDS);
            second.get(10, TimeUnit.SECONDS);
        }
        verifyMails(1);
    }

    @Test
    void ifTheMailFailsTheNextTrySendsIt() {
        Event paid = paid();
        doThrow(new IllegalStateException("mail is down")).when(mailer).send(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> messages.hear(paid));
        assertEquals(0, rows("sent_messages"));
        doNothing().when(mailer).send(any(), any(), any());
        messages.hear(paid);
        verifyMails(2);
        assertEquals(1, rows("sent_messages"));
    }

    @Test
    void withoutTheAppItIsNotDone() {
        when(customers.find(7)).thenThrow(new IllegalStateException("the app is away"));
        assertThrows(IllegalStateException.class, () -> messages.hear(paid()));
        assertEquals(0, rows("sent_messages"));
    }

    @Test
    void nobodyToWriteTo() {
        when(customers.find(8)).thenReturn(Optional.empty());
        messages.hear(event("order.paid", 1, "{\"orderId\": 1, \"customerId\": null, \"totalNaira\": 500}"));
        messages.hear(event("order.collected", 1, "{\"orderId\": 1, \"customerId\": null}"));
        messages.hear(event("order.paid", 1, "{\"orderId\": 2, \"customerId\": 8, \"totalNaira\": 500}"));   // the account is gone
        verifyMails(0);
        assertEquals(0, rows("reviews"));
    }

    @Test
    void whatWeDontKnowIsDone() {
        messages.hear(event("order.eaten", 1, "{\"spoons\": 2}"));
        messages.hear(event("order.paid", 2, "{\"somethingNew\": true}"));
        verify(customers, never()).find(anyLong());
        verifyMails(0);
    }

    @Test
    void theQuestionComesAnHourLaterAndOnce() {
        Event collected = news("order.collected");
        messages.hear(collected);
        reviews.askNow();
        verifyMails(0);
        anHourLater();
        verify(mailer).send("bayo@test.example", "How was your food?", "Hello Bayo, tell Mama how order 42 was.");
        messages.hear(collected);
        messages.hear(news("order.ready"));   // the cook taps back and forth
        messages.hear(news("order.collected"));
        anHourLater();
        verifyMails(1);
    }

    @Test
    void theWrongOrderWasTapped() {
        messages.hear(news("order.collected"));
        messages.hear(news("order.ready"));   // changed back
        anHourLater();
        verifyMails(0);
    }

    @Test
    void theQuestionWaitsForTheApp() {
        when(customers.find(7)).thenThrow(new IllegalStateException("the app is away"));
        messages.hear(news("order.collected"));
        anHourLater();
        verifyMails(0);
        doReturn(Optional.of(new Contact("Bayo", "bayo@test.example"))).when(customers).find(7);
        reviews.askNow();
        verifyMails(0);   // five minutes aren't over
        anHourLater();
        verifyMails(1);
    }
}
