package com.mamaput.notifications.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doNothing;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;

import com.mamaput.notifications.messages.OrderMessages;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.data.domain.Range;
import org.springframework.data.redis.connection.lettuce.LettuceConnectionFactory;
import org.springframework.data.redis.core.StringRedisTemplate;
import tools.jackson.databind.json.JsonMapper;

/** Needs the Redis on port 6381, where it takes shelf number 1, so it leaves our own stream alone. Two listeners play two copies of the program. */
class ListenerTest {

    private static final Duration STUCK = Duration.ofMillis(200);

    private final LettuceConnectionFactory connection = new LettuceConnectionFactory(
            LettuceConnectionFactory.createRedisConfiguration(
                    System.getenv().getOrDefault("TEST_LIMITS_REDIS_URL", "redis://localhost:6381/1")));
    private final OrderMessages messages = mock(OrderMessages.class);
    private StringRedisTemplate redis;
    private Listener one;
    private Listener two;

    @BeforeEach
    void anEmptyStream() {
        connection.start();
        redis = new StringRedisTemplate(connection);
        redis.delete(List.of(Listener.STREAM, Listener.DEAD));
        one = copy("one");
        two = copy("two");
    }

    @AfterEach
    void cleanUp() {
        redis.delete(List.of(Listener.STREAM, Listener.DEAD));
        connection.destroy();
    }

    private Listener copy(String name) {
        return new Listener(redis, new EventReader(new JsonMapper()), messages, name, STUCK, 3);
    }

    private void say(String event) {
        redis.opsForStream().add(Listener.STREAM, Map.of("event", event));
    }

    private void say(int howMany) {
        for (int i = 0; i < howMany; i++) {
            say("{\"id\": \"%s\", \"type\": \"test\", \"version\": 1, \"occurredAt\": \"2026-12-25T11:40:03Z\", \"data\": {}}"
                    .formatted(UUID.randomUUID()));
        }
    }

    private long inHand() {
        return redis.opsForStream().pending(Listener.STREAM, Listener.GROUP).getTotalPendingMessages();
    }

    private List<Object> dead() {
        return redis.opsForStream().range(Listener.DEAD, Range.unbounded()).stream()
                .map(message -> message.getValue().get("why")).toList();
    }

    private void verifyHeard(int howOften) {
        verify(messages, times(howOften)).hear(any());
    }

    @Test
    void theFirstTimeWeDontWantOldNews() {
        say(3);
        one.listen();
        verifyHeard(0);
        say(1);
        one.listen();
        verifyHeard(1);
    }

    @Test
    void twoCopiesShareTheWork() {
        one.takeNew();
        two.takeNew();
        say(15);
        assertEquals(10, one.takeNew());
        assertEquals(5, two.takeNew());
        assertEquals(0, one.takeNew());
        verifyHeard(15);
        assertEquals(0, inHand());
    }

    @Test
    void whatComesWhileWeAreAwayWaitsForUs() {
        one.takeNew();
        say(25);
        copy("one").listen();   // a new start
        verifyHeard(25);
    }

    @Test
    void whatFailedIsTriedAgainLater() throws InterruptedException {
        one.takeNew();
        say(1);
        doThrow(new IllegalStateException("the app is away")).when(messages).hear(any());
        one.listen();
        assertEquals(1, inHand());
        assertEquals(0, two.takeStuck());   // not yet
        doNothing().when(messages).hear(any());
        Thread.sleep(STUCK.toMillis() + 50);
        assertEquals(1, two.takeStuck());   // another copy may do it
        verifyHeard(2);
        assertEquals(0, inHand());
        assertEquals(List.of(), dead());
    }

    @Test
    void whatNeverWorksIsPutAside() throws InterruptedException {
        one.takeNew();
        say(1);
        doThrow(new IllegalStateException("a mistake in our program")).when(messages).hear(any());
        for (int i = 0; i < 6; i++) {
            one.listen();
            Thread.sleep(STUCK.toMillis() + 50);
        }
        verifyHeard(3);
        assertEquals(List.of("given up after 3 tries"), dead());
        assertEquals(0, inHand());
    }

    @Test
    void whatWeCannotReadIsPutAsideAtOnceAndTheNextOneIsHeard() {
        one.takeNew();
        say("this isn't JSON");
        say(1);
        one.listen();
        verifyHeard(1);
        assertEquals(1, dead().size());
        assertTrue(dead().getFirst().toString().startsWith("we can't read it"));
        assertEquals(0, inHand());
    }

    @Test
    void redisCameBackEmpty() {
        one.takeNew();
        redis.delete(Listener.STREAM);
        say(2);
        one.listen();   // the group is gone, and we notice it here
        verify(messages, never()).hear(any());
        one.listen();
        verifyHeard(2);
    }
}
