package com.mamaput.mamaput.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.events.EventData.OrderCollected;
import com.mamaput.mamaput.events.EventData.OrderReady;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ExecutionException;
import java.util.function.Consumer;
import org.apache.kafka.clients.admin.AdminClient;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.autoconfigure.AutoConfigurations;
import org.springframework.boot.kafka.autoconfigure.KafkaAutoConfiguration;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.runner.ApplicationContextRunner;
import org.springframework.boot.test.context.ConfigDataApplicationContextInitializer;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import tools.jackson.databind.json.JsonMapper;

/** From the outbox to a real Kafka, with the settings of our application.properties and topics of its own. */
@SpringBootTest
@ActiveProfiles("postgres")
class KafkaBusTest {

    private static final String SERVERS = System.getenv().getOrDefault("TEST_KAFKA_SERVERS", "localhost:9092");

    private final String ours = "test-" + UUID.randomUUID();

    @Autowired
    PgOutbox outbox;

    @Autowired
    Transactions transactions;

    @Autowired
    JdbcTemplate jdbc;

    @Autowired
    JsonMapper json;

    @BeforeEach
    @AfterEach
    void anEmptyOutbox() {
        jdbc.update("DELETE FROM outbox");
    }

    private void passOn(String servers) {
        withBus(servers, bus -> new Relay(outbox, bus, transactions).passOn());
    }

    private void withBus(String servers, Consumer<Bus> work, String... settings) {
        new ApplicationContextRunner()
                .withInitializer(new ConfigDataApplicationContextInitializer())
                .withConfiguration(AutoConfigurations.of(KafkaAutoConfiguration.class))
                .withBean(JsonMapper.class, () -> json)
                .withUserConfiguration(KafkaBus.class)
                .withPropertyValues("spring.profiles.active=worker", "mama.put.event-bus=kafka", "mama.put.topics=" + ours,
                        "spring.kafka.bootstrap-servers=" + servers)
                .withPropertyValues(settings)
                .run(context -> work.accept(context.getBean(Bus.class)));
    }

    private void say(EventData data) {
        transactions.inTransaction(() -> {
            outbox.say(data);
            return null;
        });
    }

    private int waiting() {
        return jdbc.queryForObject("SELECT count(*) FROM outbox WHERE passed_on_at IS NULL", Integer.class);
    }

    @Test
    void anOrderStaysInOnePartitionAndInOrder() throws Exception {
        for (long order = 1; order <= 60; order++) {
            say(new OrderReady(order, 7L, 1));
        }
        for (long order = 1; order <= 60; order++) {
            say(new OrderCollected(order, 7L));
        }
        passOn(SERVERS);
        assertEquals(0, waiting());

        Map<String, List<String>> types = new HashMap<>();
        Map<String, Set<Integer>> partitions = new HashMap<>();
        try (var reader = new KafkaConsumer<>(Map.<String, Object>of("bootstrap.servers", SERVERS, "group.id", ours,
                "auto.offset.reset", "earliest"), new StringDeserializer(), new StringDeserializer());
             var admin = AdminClient.create(Map.of("bootstrap.servers", SERVERS))) {
            reader.subscribe(Set.of(ours + ".orders"));
            for (int found = 0, looks = 0; found < 120 && looks < 50; looks++) {
                for (var one : reader.poll(Duration.ofMillis(300))) {
                    found++;
                    assertEquals(one.key(), json.readTree(one.value()).at("/data/orderId").asString());
                    types.computeIfAbsent(one.key(), key -> new ArrayList<>()).add(json.readTree(one.value()).get("type").asString());
                    partitions.computeIfAbsent(one.key(), key -> new HashSet<>()).add(one.partition());
                }
            }
            assertEquals(6, admin.describeTopics(Set.of(ours + ".orders")).allTopicNames().get().get(ours + ".orders").partitions().size());
            admin.deleteTopics(Set.of(ours + ".orders")).all().get();
        }
        assertEquals(60, types.size());
        types.values().forEach(each -> assertEquals(List.of("order.ready", "order.collected"), each));
        partitions.values().forEach(each -> assertEquals(1, each.size()));
        assertEquals(6, partitions.values().stream().flatMap(Set::stream).distinct().count());
    }

    /** This topic takes nothing longer than ten bytes. Whoever doesn't wait for the answer never hears that. */
    @Test
    void aNoFromKafkaMeansTheyWait() throws Exception {
        say(new OrderReady(1, 7L, 1));
        try (var admin = AdminClient.create(Map.of("bootstrap.servers", SERVERS))) {
            admin.createTopics(List.of(new NewTopic(ours + ".orders", 6, (short) 1)
                    .configs(Map.of("max.message.bytes", "10")))).all().get();
            withBus(SERVERS, bus -> {
                assertThrows(RuntimeException.class, () -> new Relay(outbox, bus, transactions).passOnSome());
                assertEquals(1, waiting());
            });
            admin.deleteTopics(Set.of(ours + ".orders")).all().get();
        }
    }

    /** Like when Kafka starts after us. It would make the topic itself, but with one partition. */
    @Test
    void theTopicIsMadeBeforeTheFirstEvent() throws Exception {
        say(new OrderReady(1, 7L, 1));
        try (var admin = AdminClient.create(Map.of("bootstrap.servers", SERVERS))) {
            withBus(SERVERS, bus -> {
                try {
                    new Relay(outbox, bus, transactions).passOn();
                    assertEquals(0, waiting());
                    assertEquals(6, admin.describeTopics(Set.of(ours + ".orders")).allTopicNames().get().get(ours + ".orders").partitions().size());
                    admin.deleteTopics(Set.of(ours + ".orders")).all().get();
                } catch (InterruptedException | ExecutionException ex) {
                    throw new AssertionError(ex);
                }
            }, "spring.kafka.admin.auto-create=false");   // so nobody has made it at the start
        }
    }

    @Test
    void withoutKafkaTheyWait() {
        say(new OrderReady(1, 7L, 1));
        long start = System.nanoTime();
        passOn("localhost:1");   // it only writes to the log
        assertTrue(System.nanoTime() - start < 15_000_000_000L, "a database connection waits with us");
        assertEquals(1, waiting());
    }
}
