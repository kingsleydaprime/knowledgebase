package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.doReturn;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.mamaput.notifications.Trail;
import com.mamaput.notifications.events.Event;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.transaction.support.TransactionTemplate;

/** From the event to the message. */
class OrderMessagesTest extends Office {

    @Autowired
    TransactionTemplate transaction;

    private static final List<String> NOTHING = List.of();
    private static final String READY = "SMS +2348031234567 Hello Bayo, order 42 is ready. Come while it is hot!";
    private static final String QUESTION = "EMAIL bayo@test.example How was your food? | Hello Bayo, tell Mama how order 42 was.";

    @Test
    void theSameEventTwiceIsOneReceipt() {
        Event paid = paid();
        orders.hear(paid);
        orders.hear(paid);
        assertEquals(List.of("EMAIL bayo@test.example Your receipt for order 42 | Thank you, Bayo! We got ₦3,000."), sendNow());
        orders.hear(paid);
        assertEquals(NOTHING, sendNow());
        assertEquals("sent null", state(Kind.RECEIPT));
    }

    /** Maybe an hour later, and on another thread. */
    @Test
    void theNumberOfTheRequestIsStillThereWhenWeSend() {
        String[] seen = new String[1];
        whileSending = () -> seen[0] = Trail.id();
        orders.hear(paid());
        assertNull(Trail.id());
        sendNow();
        assertEquals("9f1c-42", seen[0]);
        assertNull(Trail.id());
    }

    @Test
    void whoGetsNoFoodHearsWhy() {
        orders.hear(cancelled("no-rider"));
        orders.hear(cancelled("no-rider"));
        assertEquals(List.of("SMS +2348031234567 Hello Bayo, order 42 is cancelled, because we found no rider. Your money is on its way back."), sendNow());
        assertEquals("sent null", state(Kind.CANCELLED));
    }

    @Test
    void whoCancelledItThemselvesHearsThatToo() {
        orders.hear(cancelled("customer-cancelled"));
        assertEquals(List.of("SMS +2348031234567 Hello Bayo, order 42 is cancelled, because you asked us to. Your money is on its way back."), sendNow());
    }

    /** The first copy is in the middle of sending when the second one looks for work. */
    @Test
    void twoCopiesTakeDifferentMessages() throws Exception {
        orders.hear(paid());
        orders.hear(news("order.ready"));
        CountDownLatch sending = new CountDownLatch(1);
        CountDownLatch goOn = new CountDownLatch(1);
        whileSending = () -> {
            whileSending = () -> { };   // only the first one waits
            sending.countDown();
            try {
                assertTrue(goOn.await(10, TimeUnit.SECONDS));
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
        };
        try (ExecutorService pool = Executors.newFixedThreadPool(1)) {
            Future<?> first = pool.submit(sender::sendAll);
            assertTrue(sending.await(10, TimeUnit.SECONDS));
            sender.sendAll();
            assertEquals(1, OUT.size());   // the other message, and it didn't wait for the first copy
            goOn.countDown();
            first.get(10, TimeUnit.SECONDS);
        }
        assertEquals(2, OUT.size());
    }

    @Test
    void withoutTheAppItIsTriedAgain() {
        when(customers.find(7)).thenThrow(new IllegalStateException("the app is away"));
        orders.hear(paid());
        assertEquals(NOTHING, sendNow());
        assertEquals("waiting IllegalStateException", state(Kind.RECEIPT));
        doReturn(Optional.of(BAYO)).when(customers).find(7);
        assertEquals(NOTHING, later(Duration.ofSeconds(59)));
        assertEquals(1, later(Duration.ofSeconds(1)).size());
    }

    /** Nobody could get a message now, so nothing is counted, and as soon as the app is back, all of them go out. */
    @Test
    void whileTheBreakerIsOpenTheMessagesStayAsTheyAre() {
        when(customers.find(anyLong())).thenThrow(new Breaker.OpenException("the app"));
        orders.hear(paid());
        orders.hear(news("order.ready"));
        assertEquals(NOTHING, sendNow());
        verify(customers).find(7);   // one look, and not one for each message
        assertEquals(0, jdbc.queryForObject("SELECT sum(tries) FROM messages", Integer.class));
        assertEquals("waiting null", state(Kind.RECEIPT));
        doReturn(Optional.of(BAYO)).when(customers).find(7);
        assertEquals(2, sendNow().size());
    }

    @Test
    void oneBadMessageDoesNotStopTheOthers() {
        TROUBLE.put(Channel.EMAIL, new IllegalStateException("mail is down"));
        orders.hear(paid());
        orders.hear(news("order.ready"));
        assertEquals(List.of(READY), sendNow());
        jdbc.update("UPDATE messages SET tries = 1438 WHERE kind = 'RECEIPT'");
        later(Duration.ofMinutes(1));
        assertEquals("waiting IllegalStateException", state(Kind.RECEIPT));
        later(Duration.ofMinutes(1));
        assertEquals("failed given-up", state(Kind.RECEIPT));
    }

    @Test
    void nobodyToWriteTo() {
        for (String type : List.of("order.paid", "order.ready", "order.collected")) {
            orders.hear(event(type, 1, "{\"orderId\": 1, \"customerId\": null, \"totalNaira\": 500}"));
        }
        assertEquals(0, rows("messages"));
        orders.hear(event("order.paid", 1, "{\"orderId\": 2, \"customerId\": 8, \"totalNaira\": 500}"));
        assertEquals(NOTHING, sendNow());
        assertEquals("refused no-such-customer", state(Kind.RECEIPT));
    }

    @Test
    void whatWeDontKnowIsDone() {
        orders.hear(event("order.eaten", 1, "{\"spoons\": 2}"));
        orders.hear(event("order.paid", 2, "{\"somethingNew\": true}"));
        assertEquals(0, rows("messages"));
        verify(customers, never()).find(anyLong());
    }

    @Test
    void theQuestionComesAnHourLaterAndOnce() {
        orders.hear(news("order.collected"));
        assertEquals(NOTHING, later(Duration.ofMinutes(59)));
        assertEquals(List.of(QUESTION), later(Duration.ofMinutes(1)));
        orders.hear(news("order.ready"));   // the cook taps back and forth
        orders.hear(news("order.collected"));
        assertEquals(List.of(), later(Duration.ofHours(2)));
    }

    @Test
    void theWrongOrderWasTapped() {
        orders.hear(news("order.ready"));
        assertEquals(List.of(READY), sendNow());
        orders.hear(news("order.collected"));
        orders.hear(news("order.ready"));   // changed back
        assertEquals(NOTHING, later(Duration.ofHours(2)));
        orders.hear(news("order.collected"));   // and now it's true
        assertEquals(List.of(QUESTION), later(Duration.ofHours(1)));
    }

    /** The first news failed and came back later than the second one. No broker is needed for that. */
    @Test
    void oldNewsComesTooLate() {
        Event ready = news("order.ready");
        now = now.plusSeconds(60);
        Event collected = news("order.collected");
        orders.hear(collected);
        orders.hear(ready);
        assertEquals(NOTHING, sendNow());
        orders.hear(collected);   // the same one again is fine
        assertEquals(List.of(QUESTION), later(Duration.ofHours(1)));
        assertEquals(1, rows("messages"));
    }

    /** A copy is in the middle of the older news when another copy gets the newer news. */
    @Test
    void theNewerNewsWaitsForTheOlderOne() throws Exception {
        Event ready = news("order.ready");
        now = now.plusSeconds(60);
        Event collected = news("order.collected");
        try (ExecutorService pool = Executors.newFixedThreadPool(2)) {
            List<Future<?>> copies = transaction.execute(status -> {
                messages.tell(7, Kind.READY, "42", Map.of("order", "42"), Duration.ZERO);   // it isn't saved yet, so the first copy gets stuck at this row
                Future<?> first = pool.submit(() -> orders.hear(ready));
                assertThrows(TimeoutException.class, () -> first.get(500, TimeUnit.MILLISECONDS));
                Future<?> second = pool.submit(() -> orders.hear(collected));
                assertThrows(TimeoutException.class, () -> second.get(500, TimeUnit.MILLISECONDS));
                return List.of(first, second);
            });
            for (Future<?> copy : copies) {
                copy.get(10, TimeUnit.SECONDS);
            }
        }
        assertEquals("stopped null", state(Kind.READY));
        assertEquals("waiting null", state(Kind.REVIEW));
    }

    @Test
    void whoHasTheFoodNeedsNoText() {
        TROUBLE.put(Channel.SMS, new IllegalStateException("the phone company is away"));
        orders.hear(news("order.ready"));
        sendNow();
        orders.hear(news("order.collected"));
        TROUBLE.clear();
        assertEquals(NOTHING, later(Duration.ofMinutes(5)));
        assertEquals("stopped IllegalStateException", state(Kind.READY));
    }
}
