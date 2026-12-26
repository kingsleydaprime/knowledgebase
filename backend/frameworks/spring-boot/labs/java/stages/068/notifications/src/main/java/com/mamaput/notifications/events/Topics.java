package com.mamaput.notifications.events;

import java.time.Duration;
import java.util.concurrent.TimeUnit;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.common.config.TopicConfig;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.NestedRuntimeException;
import org.springframework.dao.DataAccessResourceFailureException;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.listener.DefaultErrorHandler;
import org.springframework.transaction.CannotCreateTransactionException;
import org.springframework.util.backoff.BackOff;
import org.springframework.util.backoff.ExponentialBackOff;
import tools.jackson.core.JacksonException;

/** What we do with an event that failed. All that is behind it in its partition waits, so we can't take a day. */
@Configuration
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "kafka")
public class Topics {

    private static final Logger LOG = LoggerFactory.getLogger(Topics.class);

    private final String dead;
    private final Duration firstPause;

    Topics(@Value("${notifications.topics}") String ours, @Value("${notifications.first-pause}") Duration firstPause) {
        this.dead = ours + ".notifications-dead";
        this.firstPause = firstPause;
    }

    /** For a person. Nothing in it gets too old. */
    @Bean
    NewTopic forAPerson() {
        return TopicBuilder.name(dead).partitions(1).replicas(1).config(TopicConfig.RETENTION_MS_CONFIG, "-1").build();
    }

    @Bean
    DefaultErrorHandler whatFailed(KafkaTemplate<String, String> kafka, KafkaAdmin admin) {
        DefaultErrorHandler handler = new DefaultErrorHandler(
                (event, ex) -> putAside(kafka, admin, event, ex), pauses(4));   // 1, 2, 4 and 8 s
        handler.addNotRetryableExceptions(JacksonException.class);   // tomorrow we can't read it, either
        // Our database is away? Then no other event can go on, either, so we wait as long as it takes.
        handler.setBackOffFunction((event, ex) -> ourDatabaseIsAway(ex) ? pauses(Integer.MAX_VALUE) : null);
        handler.setRetryListeners((event, ex, tries) -> LOG.warn("order {}, try {} didn't work: {}", event.key(), tries, why(ex)));
        return handler;
    }

    /** Before a transaction, it's the first one. In the middle of one, it's the second. */
    private static boolean ourDatabaseIsAway(Exception ex) {
        return ex instanceof NestedRuntimeException all
                && (all.contains(CannotCreateTransactionException.class) || all.contains(DataAccessResourceFailureException.class));
    }

    BackOff pauses(int most) {
        ExponentialBackOff pauses = new ExponentialBackOff(firstPause.toMillis(), 2);
        pauses.setMaxInterval(10 * firstPause.toMillis());
        pauses.setMaxAttempts(most);
        return pauses;
    }

    /** An exception in here means: keep it, and try all of it again. */
    private void putAside(KafkaTemplate<String, String> kafka, KafkaAdmin admin, ConsumerRecord<?, ?> event, Exception ex) {
        LOG.error("order {} goes to {}, its later events go on without this one: {}", event.key(), dead, why(ex));
        try {
            admin.initialize();   // makes the topic if Kafka was away when we started
            kafka.send(dead, String.valueOf(event.key()), String.valueOf(event.value())).get(5, TimeUnit.SECONDS);
        } catch (Exception problem) {
            throw new IllegalStateException("no place in " + dead, problem);
        }
    }

    private static String why(Exception ex) {
        return String.valueOf(ex.getCause() == null ? ex : ex.getCause());
    }
}
