package com.mamaput.notifications.events;

import com.rabbitmq.client.AMQP.BasicProperties;
import com.rabbitmq.client.Channel;
import com.rabbitmq.client.GetResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.springframework.amqp.rabbit.core.RabbitTemplate;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.stereotype.Component;

/** The events that we put aside. A person looks at them, repairs what was broken, and sends them in again. */
@Component
@ConditionalOnProperty(name = "notifications.event-bus", havingValue = "rabbitmq")
public class DeadLetters {

    public record DeadLetter(String event, String why) { }

    private static final int MOST = 100;

    private final RabbitTemplate rabbit;
    private final Post post;

    DeadLetters(RabbitTemplate rabbit, Post post) {
        this.rabbit = rabbit;
        this.post = post;
    }

    /** RabbitMQ can't show a message without giving it to us. So we take them, and then we give them all back. */
    public List<DeadLetter> look() {
        return rabbit.execute(channel -> {
            List<GetResponse> all = take(channel);
            giveBack(channel, all);
            return all.stream().map(one -> new DeadLetter(new String(one.getBody(), StandardCharsets.UTF_8),
                    whyOf(one.getProps()))).toList();
        });
    }

    /** Back to the main queue, as if they were new. Returns how many. */
    public int sendAgain() {
        return rabbit.execute(channel -> {
            List<GetResponse> all = take(channel);   // first take, then send, or a broken one would go round for ever
            try {
                for (GetResponse one : all) {
                    post.put(Queues.MAIN, one.getBody(), 0, "sent again");
                    channel.basicAck(one.getEnvelope().getDeliveryTag(), false);   // first the copy, and then the ack
                }
            } catch (RuntimeException ex) {
                giveBack(channel, all);
                throw ex;
            }
            return all.size();
        });
    }

    private static List<GetResponse> take(Channel channel) throws IOException {
        List<GetResponse> all = new ArrayList<>();
        GetResponse one;
        while (all.size() < MOST && (one = channel.basicGet(Queues.DEAD, false)) != null) {
            all.add(one);
        }
        return all;
    }

    /** All that we still have in hand. */
    private static void giveBack(Channel channel, List<GetResponse> all) throws IOException {
        if (!all.isEmpty()) {
            channel.basicNack(all.getLast().getEnvelope().getDeliveryTag(), true, true);
        }
    }

    private static String whyOf(BasicProperties about) {
        Map<String, Object> headers = about.getHeaders() == null ? Map.of() : about.getHeaders();
        Object reason = headers.get("x-first-death-reason");   // RabbitMQ writes this one, if it was the one who gave up
        return "delivery_limit".equals(String.valueOf(reason)) ? "it came back too often, maybe it kills our program"
                : String.valueOf(headers.get(Post.WHY));
    }
}
