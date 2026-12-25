package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.shared.SafeRedis;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.DisposableBean;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.annotation.Profile;
import org.springframework.context.event.EventListener;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.connection.MessageListener;
import org.springframework.data.redis.connection.SubscriptionListener;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;

/** Tells every copy of the app which order changed. Each copy tells its own screens. */
@Component
@Profile("postgres")
public class RedisNews implements MessageListener, SubscriptionListener, DisposableBean {

    private static final Logger LOG = LoggerFactory.getLogger(RedisNews.class);
    private static final String CHANNEL = "orders-changed";

    private final SafeRedis redis;
    private final Screens screens;
    private final RedisMessageListenerContainer container = new RedisMessageListenerContainer();
    private volatile boolean stopped;

    public RedisNews(SafeRedis redis, Screens screens) {
        this.redis = redis;
        this.screens = screens;
        container.setConnectionFactory(redis.connection());
        container.addMessageListener(this, ChannelTopic.of(CHANNEL));   // one line to Redis, however many screens
        container.afterPropertiesSet();
    }

    @EventListener(ApplicationReadyEvent.class)
    public void listen() {
        Thread.startVirtualThread(() -> {   // the app starts without Redis, too
            while (!stopped) {
                try {
                    container.start();
                    return;   // from now on, the container comes back by itself
                } catch (RuntimeException ex) {
                    LOG.warn("Redis doesn't answer, so we only hear our own news. We try again in 5 seconds.");
                    container.stop();   // without this, the next start does nothing, and says nothing
                    pause();
                }
            }
        });
    }

    private static void pause() {
        try {
            Thread.sleep(5000);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        }
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        try {
            redis.commands().convertAndSend(CHANNEL, String.valueOf(change.orderId()));
        } catch (DataAccessException ex) {
            LOG.warn("Redis can't pass on that order {} changed: {}", change.orderId(), ex.getClass().getSimpleName());
            screens.orderChanged(change.orderId());   // at least the screens that are connected to us
        }
    }

    @Override
    public void onMessage(Message message, byte[] pattern) {
        screens.orderChanged(Long.parseLong(new String(message.getBody())));
    }

    /** False as long as Redis hasn't answered. Then the news of the other copies doesn't reach us. */
    public boolean listening() {
        return container.isListening();
    }

    /** Also runs when the connection is back after a break. Redis kept nothing for us, so everybody starts over. */
    @Override
    public void onChannelSubscribed(byte[] channel, long count) {
        LOG.info("listening to {}", CHANNEL);
        screens.startOver();
    }

    @Override
    public void destroy() throws Exception {
        stopped = true;
        container.destroy();
    }
}
