package com.mamaput.mamaput.events;

import java.time.Duration;
import java.util.List;
import java.util.concurrent.CompletableFuture;
import org.apache.kafka.clients.admin.NewTopic;
import org.apache.kafka.common.config.TopicConfig;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.kafka.core.KafkaTemplate;
import tools.jackson.databind.json.JsonMapper;

/** Writes events into a topic in Kafka. All events of one order go into the same partition. */
@Configuration
@Profile("worker")
@ConditionalOnProperty(name = "mama.put.event-bus", havingValue = "kafka")
public class KafkaBus {

    private final String topic;

    KafkaBus(@Value("${mama.put.topics}") String ours) {
        this.topic = ours + ".orders";
    }

    @Bean
    NewTopic orders() {
        return TopicBuilder.name(topic).partitions(6).replicas(1)   // with three servers: replicas(3)
                .config(TopicConfig.RETENTION_MS_CONFIG, "" + Duration.ofDays(7).toMillis()).build();
    }

    @Bean
    Bus bus(KafkaTemplate<String, String> kafka, KafkaAdmin admin, JsonMapper json) {
        return new Bus() {

            private boolean topicIsThere;

            @Override
            public void carry(List<String> events) {
                if (!topicIsThere && !admin.initialize()) {   // Kafka would make one itself, with one partition
                    throw new IllegalStateException("Kafka is away");
                }
                topicIsThere = true;
                List<? extends CompletableFuture<?>> answers = events.stream().map(event -> kafka.send(topic,
                        json.readTree(event).at("/data/orderId").asString(), event)).toList();   // the key is the order
                answers.forEach(CompletableFuture::join);   // until now, they may still be here, in our own memory
            }
        };
    }
}
