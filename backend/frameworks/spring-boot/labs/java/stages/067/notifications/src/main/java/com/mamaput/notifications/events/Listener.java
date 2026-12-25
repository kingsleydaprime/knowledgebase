package com.mamaput.notifications.events;

import com.mamaput.notifications.messages.OrderMessages;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.dao.DataAccessException;
import org.springframework.data.domain.Range;
import org.springframework.data.redis.connection.stream.Consumer;
import org.springframework.data.redis.connection.stream.MapRecord;
import org.springframework.data.redis.connection.stream.PendingMessage;
import org.springframework.data.redis.connection.stream.ReadOffset;
import org.springframework.data.redis.connection.stream.StreamOffset;
import org.springframework.data.redis.connection.stream.StreamReadOptions;
import org.springframework.data.redis.core.StreamOperations;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import tools.jackson.core.JacksonException;

/** Reads the stream together with all other copies of this program. Each message goes to one of us. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "redis")
public class Listener {

    static final String STREAM = "orders";
    static final String GROUP = "notifications";
    static final String DEAD = "orders-dead";

    private static final Logger LOG = LoggerFactory.getLogger(Listener.class);
    private static final int AT_ONCE = 10;

    private final StreamOperations<String, String, String> stream;
    private final EventReader reader;
    private final OrderMessages messages;
    private final Consumer me;
    private final Duration stuckAfter;
    private final int mostTries;
    private ReadOffset start = ReadOffset.latest();   // the first time, only what comes from now on
    private boolean groupIsThere;

    public Listener(StringRedisTemplate redis, EventReader reader, OrderMessages messages,
                    @Value("${notifications.copy}") String copy,
                    @Value("${notifications.stuck-after}") Duration stuckAfter,
                    @Value("${notifications.most-tries}") int mostTries) {
        this.stream = redis.opsForStream();
        this.reader = reader;
        this.messages = messages;
        this.me = Consumer.from(GROUP, copy);
        this.stuckAfter = stuckAfter;
        this.mostTries = mostTries;
    }

    @Scheduled(fixedDelayString = "${notifications.listen-pause}")
    public void listen() {
        try {
            while (takeStuck() + takeNew() > 0) { }   // there may be more, so no pause now
        } catch (DataAccessException ex) {
            groupIsThere = false;   // maybe Redis came back empty
            LOG.warn("we can't hear anything: {}. We try again soon.", ex.getClass().getSimpleName());
        }
    }

    int takeNew() {
        makeGroup();
        List<MapRecord<String, String, String>> fresh = stream.read(me, StreamReadOptions.empty().count(AT_ONCE),
                StreamOffset.create(STREAM, ReadOffset.lastConsumed()));
        fresh.forEach(this::handle);
        return fresh.size();
    }

    /** Messages that somebody took and never finished: it crashed, or it failed. */
    int takeStuck() {
        makeGroup();
        int taken = 0;
        for (PendingMessage old : stream.pending(STREAM, GROUP, Range.unbounded(), AT_ONCE, stuckAfter)) {
            // Empty if another copy was faster: for Redis, the message isn't old any more.
            for (var message : stream.claim(STREAM, GROUP, me.getName(), stuckAfter, old.getId())) {
                taken++;
                if (old.getTotalDeliveryCount() >= mostTries) {
                    putAside(message, "given up after " + old.getTotalDeliveryCount() + " tries");
                } else {
                    handle(message);
                }
            }
        }
        return taken;
    }

    private void handle(MapRecord<String, String, String> message) {
        try {
            messages.hear(reader.read(message.getValue().get("event")));
            stream.acknowledge(GROUP, message);   // only now
        } catch (JacksonException ex) {
            putAside(message, "we can't read it: " + ex.getOriginalMessage());   // tomorrow we can't, either
        } catch (RuntimeException ex) {
            LOG.warn("{} isn't done, we try again in {} s: {}", message.getId(), stuckAfter.toSeconds(), ex.toString());
        }
    }

    /** For a person to look at. First the copy, and then the ack, so it can't get lost in between. */
    private void putAside(MapRecord<String, String, String> message, String why) {
        LOG.error("{} goes to {}: {}", message.getId(), DEAD, why);
        stream.add(DEAD, Map.of("event", String.valueOf(message.getValue().get("event")), "why", why));
        stream.acknowledge(GROUP, message);
    }

    private void makeGroup() {
        if (groupIsThere) {
            return;
        }
        try {
            stream.createGroup(STREAM, start, GROUP);
        } catch (DataAccessException ex) {
            if (!String.valueOf(ex.getMostSpecificCause().getMessage()).startsWith("BUSYGROUP")) {
                throw ex;
            }
        }
        groupIsThere = true;   // we made it, or it was there already
        start = ReadOffset.from("0");   // if it ever disappears, we want everything that's in the stream
    }
}
