package com.mamaput.notifications.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;

import com.mamaput.notifications.events.DeadLetters.DeadLetter;
import com.mamaput.notifications.messages.OrderMessages;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BooleanSupplier;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.condition.EnabledIfEnvironmentVariable;
import org.springframework.amqp.AmqpException;
import org.springframework.amqp.core.BindingBuilder;
import org.springframework.amqp.core.Queue;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.amqp.rabbit.core.RabbitAdmin;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.amqp.rabbit.listener.RabbitListenerEndpointRegistry;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** With a real RabbitMQ, in its virtual host "test", so it leaves our own queues alone. */
@SpringBootTest(properties = {"notifications.event-bus=rabbitmq", "notifications.pauses=200ms,600ms",
    "notifications.most-queue-tries=4",
    "spring.rabbitmq.addresses=${TEST_RABBIT_URL:amqp://guest:guest@localhost:5672/test}"})
@DirtiesContext   // or it would go on listening while other tests run
class QueueListenerTest {

    private static final String SOMEBODY_ELSE = "somebody-else";
    private static final List<String> OURS = List.of(Queues.MAIN, Queues.DEAD, "notifications-wait-0.2s", "notifications-wait-0.6s");

    @MockitoBean
    OrderMessages messages;

    @Autowired
    RabbitTemplate rabbit;

    @Autowired
    RabbitAdmin admin;

    @Autowired
    RabbitListenerEndpointRegistry listeners;

    @Autowired
    DeadLetters deadLetters;

    @Autowired
    Post post;

    private final List<Long> heardAt = new CopyOnWriteArrayList<>();
    private volatile int failures;

    @BeforeEach
    void emptyQueues() {
        admin.initialize();
        Queue other = new Queue(SOMEBODY_ELSE);
        admin.declareQueue(other);
        admin.declareBinding(BindingBuilder.bind(other).to(new TopicExchange(Queues.EXCHANGE)).with("order.*"));
        OURS.forEach(queue -> admin.purgeQueue(queue));
        admin.purgeQueue(SOMEBODY_ELSE);
        failures = 0;
        doAnswer(call -> {
            heardAt.add(System.nanoTime() / 1_000_000);
            if (heardAt.size() <= failures) {
                throw new IllegalStateException("our database is away");
            }
            return null;
        }).when(messages).hear(any());
        listeners.start();
    }

    @AfterEach
    void cleanUp() {
        listeners.stop();
        admin.deleteQueue(SOMEBODY_ELSE);
    }

    private void say(String type) {
        rabbit.convertAndSend(Queues.EXCHANGE, type, event(type));
    }

    private static String event(String type) {
        return "{\"id\": \"%s\", \"type\": \"%s\", \"version\": 1, \"occurredAt\": \"2026-12-25T11:40:03Z\", \"data\": {}}"
                .formatted(UUID.randomUUID(), type);
    }

    private long in(String queue) {
        return admin.getQueueInfo(queue).getMessageCount();
    }

    private static void soon(BooleanSupplier happens) throws InterruptedException {
        long end = System.nanoTime() + 10_000_000_000L;
        while (!happens.getAsBoolean()) {
            assertTrue(System.nanoTime() < end, "it didn't happen");
            Thread.sleep(20);
        }
    }

    @Test
    void anEventIsHeardOnceAndThenItIsGone() throws InterruptedException {
        say("order.paid");
        say("kitchen.closed");   // nobody asked for this one
        soon(() -> heardAt.size() == 1);
        Thread.sleep(400);
        assertEquals(1, heardAt.size());
        for (String queue : OURS) {
            assertEquals(0, in(queue), queue);
        }
    }

    @Test
    void whatFailedWaitsLongerEachTimeAndNobodyElseHearsItAgain() throws InterruptedException {
        failures = 3;
        say("order.paid");
        soon(() -> heardAt.size() == 4);
        long first = heardAt.get(1) - heardAt.get(0);
        long second = heardAt.get(2) - heardAt.get(1);
        long third = heardAt.get(3) - heardAt.get(2);
        assertTrue(first >= 190 && first < 590, "first pause " + first);
        assertTrue(second >= 590, "second pause " + second);
        assertTrue(third >= 590, "the last pause again " + third);
        soon(() -> in(SOMEBODY_ELSE) == 1);
        assertEquals(0, in(Queues.DEAD));
    }

    @Test
    void whatNeverWorksIsPutAsideAndAPersonCanSendItAgain() throws InterruptedException {
        failures = 4;
        say("order.paid");
        soon(() -> in(Queues.DEAD) == 1);
        assertEquals(4, heardAt.size());
        for (int i = 0; i < 25; i++) {   // looking doesn't use it up
            List<DeadLetter> found = deadLetters.look();
            assertEquals(1, found.size(), "look number " + i);
            assertEquals("given up: java.lang.IllegalStateException: our database is away", found.getFirst().why());
        }
        assertEquals(1, deadLetters.sendAgain());
        soon(() -> heardAt.size() == 5);
        soon(() -> in(Queues.DEAD) == 0);
    }

    @Test
    void sentAgainStartsFromTheFirstTry() throws InterruptedException {
        failures = 5;
        say("order.paid");
        soon(() -> in(Queues.DEAD) == 1);
        assertEquals(1, deadLetters.sendAgain());
        soon(() -> heardAt.size() == 6);   // number 5 failed, too, and number 6 came after a pause
        assertEquals(List.of(), deadLetters.look());
    }

    @Test
    void whatWeCannotReadIsPutAsideAtOnce() throws InterruptedException {
        rabbit.convertAndSend(Queues.EXCHANGE, "order.paid", "this isn't JSON");
        say("order.paid");
        soon(() -> heardAt.size() == 1 && in(Queues.DEAD) == 1);
        DeadLetter broken = deadLetters.look().getFirst();
        assertEquals("this isn't JSON", broken.event());
        assertTrue(broken.why().startsWith("we can't read it"), broken.why());
        assertEquals(1, deadLetters.sendAgain());   // it comes back here, and we don't go round for ever
        soon(() -> in(Queues.DEAD) == 1);
    }

    /** We take it and hang up without an answer. For RabbitMQ, that's a program that died. */
    @Test
    void whatKillsUsEachTimeIsPutAsideByRabbitMq() throws Exception {
        listeners.stop();
        say("order.paid");
        soon(() -> in(Queues.MAIN) == 1);
        for (int i = 0; i < 30 && in(Queues.DEAD) == 0; i++) {
            try (var connection = rabbit.getConnectionFactory().createConnection();
                 var channel = connection.createChannel(false)) {
                channel.basicGet(Queues.MAIN, false);
                channel.abort();
            }
            Thread.sleep(50);
        }
        soon(() -> in(Queues.DEAD) == 1);
        assertEquals("it came back too often, maybe it kills our program", deadLetters.look().getFirst().why());
        verify(messages, never()).hear(any());
    }

    @Test
    void withoutAPlaceForTheCopyTheOldOneStays() throws InterruptedException {
        assertThrows(AmqpException.class, () -> post.put("no-such-queue", new byte[0], 1, "why"));
        admin.deleteQueue("notifications-wait-0.2s");
        failures = 1_000;
        say("order.paid");
        soon(() -> in(Queues.DEAD) == 1);   // it came back at once, again and again, but it isn't lost
        assertTrue(heardAt.size() > 5, "tried " + heardAt.size() + " times");
    }

    /** The pause is over, but the main queue is gone. RabbitMQ asks again every 3 minutes, and our checks set that to 2 seconds. */
    @Test
    @EnabledIfEnvironmentVariable(named = "TEST_RABBIT_ASKS_SOON", matches = "yes")
    void withoutAMainQueueAWaitingEventIsKept() throws InterruptedException {
        listeners.stop();
        post.put("notifications-wait-0.2s", event("order.paid").getBytes(), 1, "why");
        admin.deleteQueue(Queues.MAIN);
        Thread.sleep(1_000);
        admin.initialize();   // the queue is back
        listeners.start();
        soon(() -> heardAt.size() == 1);
    }

    @Test
    void aWrongNameStopsUsAtTheStart() {
        assertThrows(IllegalStateException.class, () -> new EventBus("rabbit"));
        new EventBus("rabbitmq");
        new EventBus("kafka");
        new EventBus("redis");
    }
}
