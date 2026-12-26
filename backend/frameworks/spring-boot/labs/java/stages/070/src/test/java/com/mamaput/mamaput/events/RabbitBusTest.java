package com.mamaput.mamaput.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.events.EventData.OrderCollected;
import com.mamaput.mamaput.events.EventData.OrderReady;
import com.mamaput.mamaput.shared.Transactions;
import com.rabbitmq.client.ShutdownSignalException;
import java.net.URI;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.LongStream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.amqp.AmqpException;
import org.springframework.amqp.core.BindingBuilder;
import org.springframework.amqp.core.Message;
import org.springframework.amqp.core.Queue;
import org.springframework.amqp.core.TopicExchange;
import org.springframework.amqp.rabbit.connection.CachingConnectionFactory;
import org.springframework.amqp.rabbit.connection.CachingConnectionFactory.ConfirmType;
import org.springframework.amqp.rabbit.core.RabbitAdmin;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import tools.jackson.databind.json.JsonMapper;

/** From the outbox to a real RabbitMQ, in its virtual host "test". */
@SpringBootTest
@ActiveProfiles("postgres")
class RabbitBusTest {

    private static final String QUEUE = "relay-test";

    private final CachingConnectionFactory connection = to(
            System.getenv().getOrDefault("TEST_RABBIT_URL", "amqp://guest:guest@localhost:5672/test"));
    private final RabbitTemplate rabbit = new RabbitTemplate(connection);
    private final RabbitAdmin admin = new RabbitAdmin(connection);
    private final TopicExchange exchange = new TopicExchange(RabbitBus.EXCHANGE);

    @Autowired
    PgOutbox outbox;

    @Autowired
    Transactions transactions;

    @Autowired
    JdbcTemplate jdbc;

    @Autowired
    JsonMapper json;

    private static CachingConnectionFactory to(String url) {
        CachingConnectionFactory connection = new CachingConnectionFactory(URI.create(url));
        connection.setPublisherConfirmType(ConfirmType.SIMPLE);
        return connection;
    }

    @BeforeEach
    void anEmptyOutbox() {
        jdbc.update("DELETE FROM outbox");
        admin.declareExchange(exchange);
        queue(Map.of());
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM outbox");
        admin.deleteQueue(QUEUE);
        connection.destroy();
    }

    private void queue(Map<String, Object> settings) {
        admin.deleteQueue(QUEUE);
        Queue queue = new Queue(QUEUE, true, false, false, settings);
        admin.declareQueue(queue);
        admin.declareBinding(BindingBuilder.bind(queue).to(exchange).with("order.ready"));
    }

    private Relay relay(RabbitTemplate rabbit) {
        return new Relay(outbox, new RabbitBus().bus(rabbit, json), transactions);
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

    private List<Long> arrived() {
        List<Long> numbers = new ArrayList<>();
        Message message;
        while ((message = rabbit.receive(QUEUE, 200)) != null) {
            numbers.add(json.readTree(message.getBody()).at("/data/orderId").asLong());
        }
        return numbers;
    }

    @Test
    void inOrderAndOnlyToThoseWhoWantThem() {
        List<Long> numbers = LongStream.rangeClosed(1, 250).boxed().toList();
        numbers.forEach(number -> say(new OrderReady(number, 7L, 1)));
        say(new OrderCollected(1, 7L));   // nobody wants this one, and that isn't an error
        relay(rabbit).passOn();
        assertEquals(0, waiting());
        assertEquals(numbers, arrived());
    }

    @Test
    void aNoFromRabbitMqMeansTheyWait() {
        queue(Map.of("x-max-length", 1, "x-overflow", "reject-publish"));   // room for one
        for (int i = 1; i <= 3; i++) {
            say(new OrderReady(i, 7L, 1));
        }
        assertThrows(AmqpException.class, () -> relay(rabbit).passOnSome());
        assertEquals(3, waiting());
        queue(Map.of());
        relay(rabbit).passOn();
        assertEquals(List.of(1L, 2L, 3L), arrived());
    }

    @Test
    void withoutRabbitMqOrItsExchangeTheyWait() {
        say(new OrderReady(1, 7L, 1));
        CachingConnectionFactory nobody = to("amqp://guest:guest@localhost:1");
        relay(new RabbitTemplate(nobody)).passOn();   // it only writes to the log
        nobody.destroy();
        assertEquals(1, waiting());
        admin.deleteExchange(RabbitBus.EXCHANGE);
        assertThrows(ShutdownSignalException.class, () -> relay(rabbit).passOnSome());
        relay(rabbit).passOn();
        assertEquals(1, waiting());
    }
}
