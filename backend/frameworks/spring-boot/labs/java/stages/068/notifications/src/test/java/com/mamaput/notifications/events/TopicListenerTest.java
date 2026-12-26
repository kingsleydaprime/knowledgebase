package com.mamaput.notifications.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doAnswer;

import com.mamaput.notifications.messages.OrderMessages;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.ThreadLocalRandom;
import java.util.function.BooleanSupplier;
import java.util.function.Predicate;
import java.util.stream.IntStream;
import java.util.stream.Stream;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.NewTopic;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.kafka.config.KafkaListenerEndpointRegistry;
import org.springframework.kafka.core.ConsumerFactory;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.transaction.CannotCreateTransactionException;
import org.springframework.util.backoff.BackOffExecution;

/** With a real Kafka, in topics of its own, which are gone afterwards. */
@SpringBootTest(properties = {"notifications.event-bus=kafka", "notifications.first-pause=100ms"})
@DirtiesContext   // or it would go on listening while other tests run
class TopicListenerTest {

    private static final String SERVERS = System.getenv().getOrDefault("TEST_KAFKA_SERVERS", "localhost:9092");
    private static final String OURS = "test-" + UUID.randomUUID();
    private static final String ORDERS = OURS + ".orders";
    private static final String DEAD = OURS + ".notifications-dead";

    /** One try: which order, which number in that order, when, and in which thread. */
    private record Heard(long order, int number, long at, String thread) { }

    @DynamicPropertySource
    static void ours(DynamicPropertyRegistry settings) {
        settings.add("notifications.topics", () -> OURS);
        settings.add("spring.kafka.bootstrap-servers", () -> SERVERS);
    }

    private static AdminClient admin;

    @MockitoBean
    OrderMessages messages;

    @Autowired
    KafkaTemplate<String, String> kafka;

    @Autowired
    ConsumerFactory<String, String> consumers;

    @Autowired
    KafkaListenerEndpointRegistry listeners;

    private final List<Heard> heard = new CopyOnWriteArrayList<>();
    private final Map<Long, RuntimeException> trouble = new ConcurrentHashMap<>();
    private volatile int slowBy;

    @BeforeAll
    static void makeTheTopic() throws Exception {
        admin = AdminClient.create(Map.of("bootstrap.servers", SERVERS));
        admin.createTopics(List.of(new NewTopic(ORDERS, 6, (short) 1))).all().get();
    }

    @AfterAll
    static void removeTheTopics() throws Exception {
        admin.deleteTopics(List.of(ORDERS, DEAD)).all().get();
        admin.close();
    }

    @BeforeEach
    void listen() {
        doAnswer(call -> {
            Event event = call.getArgument(0);
            long order = event.data().get("orderId").asLong();
            if (slowBy > 0) {
                Thread.sleep(ThreadLocalRandom.current().nextInt(slowBy));
            }
            heard.add(new Heard(order, event.data().get("number").asInt(), System.nanoTime() / 1_000_000, Thread.currentThread().getName()));
            if (trouble.containsKey(order)) {
                throw trouble.get(order);
            }
            return null;
        }).when(messages).hear(any());
    }

    private int say(long order, int number) {
        return kafka.send(ORDERS, "" + order, """
                {"id": "%s", "type": "order.ready", "version": 1, "occurredAt": "2026-12-25T11:40:03Z",
                 "data": {"orderId": %d, "customerId": 7, "number": %d}}""".formatted(UUID.randomUUID(), order, number))
                .join().getRecordMetadata().partition();
    }

    private List<Heard> of(long order) {
        return heard.stream().filter(one -> one.order() == order).toList();
    }

    private List<String> dead() {
        try (var reader = consumers.createConsumer("looks-" + UUID.randomUUID(), "")) {
            reader.subscribe(Set.of(DEAD));
            List<String> keys = new ArrayList<>();
            for (int i = 0; i < 15; i++) {
                reader.poll(Duration.ofMillis(200)).forEach(one -> keys.add(one.key()));
            }
            return keys;
        }
    }

    private static void soon(BooleanSupplier happens) throws InterruptedException {
        long end = System.nanoTime() + 20_000_000_000L;
        while (!happens.getAsBoolean()) {
            assertTrue(System.nanoTime() < end, "it didn't happen");
            Thread.sleep(20);
        }
    }

    /** Finds three new orders: two in the same partition, and one in another. */
    private long[] neighboursAndAStranger(long from) {
        int home = say(from, 0);
        Predicate<Long> there = order -> say(order, 0) == home;
        long next = Stream.iterate(from + 1, order -> order + 1).filter(there).findFirst().orElseThrow();
        long far = Stream.iterate(from + 1, order -> order + 1).filter(there.negate()).findFirst().orElseThrow();
        return new long[] {from, next, far};
    }

    @Test
    void eachOrderStaysInOrderAndManyAreDoneAtOnce() throws InterruptedException {
        slowBy = 4;
        for (int number = 0; number < 20; number++) {
            for (long order = 1; order <= 50; order++) {
                say(order, number);
            }
        }
        soon(() -> heard.size() == 1_000);
        for (long order = 1; order <= 50; order++) {
            assertEquals(IntStream.range(0, 20).boxed().toList(), of(order).stream().map(Heard::number).toList(), "order " + order);
        }
        assertEquals(6, heard.stream().map(Heard::thread).distinct().count());
    }

    @Test
    void whatFailedHoldsUpItsPartitionAndNoOther() throws InterruptedException {
        long[] orders = neighboursAndAStranger(1_000);
        soon(() -> !of(orders[2]).isEmpty() && !of(orders[1]).isEmpty());
        trouble.put(orders[0], new CannotCreateTransactionException("our database is away"));
        say(orders[0], 1);
        say(orders[0], 2);
        say(orders[1], 1);
        soon(() -> of(orders[0]).size() >= 1 + 7);   // more than five tries, and it doesn't give up
        say(orders[2], 1);
        soon(() -> of(orders[2]).getLast().number() == 1);
        assertEquals(0, of(orders[1]).getLast().number());   // it waits behind the other one
        trouble.clear();
        soon(() -> of(orders[1]).getLast().number() == 1);
        assertEquals(2, of(orders[0]).getLast().number());
        assertEquals(List.of(1, 1, 1), of(orders[0]).subList(1, 4).stream().map(Heard::number).toList());
        assertTrue(!dead().contains("" + orders[0]));
    }

    @Test
    void theDatabaseMayAlsoGoAwayInTheMiddle() throws InterruptedException {
        trouble.put(2_000L, new DataAccessResourceFailureException("gone"));
        say(2_000, 1);
        soon(() -> of(2_000).size() == 7);
        trouble.clear();
        say(2_000, 2);
        soon(() -> of(2_000).getLast().number() == 2);
        assertTrue(!dead().contains("2000"));
    }

    @Test
    void ourOwnMistakeIsPutAsideAfterFiveTries() throws InterruptedException {
        trouble.put(3_000L, new IllegalStateException("we have a bug"));
        say(3_000, 1);
        soon(() -> of(3_000).size() == 5);
        trouble.clear();
        say(3_000, 2);
        soon(() -> of(3_000).getLast().number() == 2);
        List<Long> at = of(3_000).stream().map(Heard::at).toList();
        assertEquals(6, at.size());
        assertTrue(at.get(4) - at.get(3) >= 790, "the last pause: " + (at.get(4) - at.get(3)));
        assertEquals(1, dead().stream().filter("3000"::equals).count());
    }

    @Test
    void thePausesGrow() {
        var pauses = new Topics(OURS, Duration.ofSeconds(1)).pauses(6).start();
        assertEquals(List.of(1_000L, 2_000L, 4_000L, 8_000L, 10_000L, 10_000L, BackOffExecution.STOP),
                Stream.generate(pauses::nextBackOff).limit(7).toList());
    }

    @Test
    void whatWeCannotReadIsPutAsideAtOnce() throws InterruptedException {
        say(4_000, 0);
        soon(() -> of(4_000).size() == 1);
        kafka.send(ORDERS, "4000", "this isn't JSON").join();
        say(4_000, 1);
        soon(() -> of(4_000).size() == 2);
        long gap = of(4_000).get(1).at() - of(4_000).get(0).at();
        assertTrue(gap < 1_400, "nobody waited for a second try: " + gap);   // five tries take 1,500 ms
        assertEquals(1, dead().stream().filter("4000"::equals).count());
    }

    @Test
    void whatCameWhileWeWereAwayIsHeardAndNothingTwice() throws InterruptedException {
        say(5_000, 1);
        soon(() -> of(5_000).size() == 1);
        listeners.stop();
        say(5_000, 2);
        listeners.start();
        soon(() -> of(5_000).getLast().number() == 2);
        assertEquals(2, of(5_000).size());
    }
}
