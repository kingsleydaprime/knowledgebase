package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.chat.ChatChanged;
import com.mamaput.mamaput.chat.ChatHandler;
import com.mamaput.mamaput.chat.Typing;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.shared.SafeRedis;
import java.time.Duration;
import java.util.List;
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

/** Tells every copy of the app what changed. Each copy tells its own screens and phones. */
@Component
@Profile("postgres")
public class RedisNews implements MessageListener, SubscriptionListener, DisposableBean {

    private static final Logger LOG = LoggerFactory.getLogger(RedisNews.class);
    private static final String ORDERS = "orders-changed";
    private static final String CARDS = "cards-changed";
    private static final String CHATS = "chats";

    private final SafeRedis redis;
    private final Screens screens;
    private final ChatHandler phones;
    private final RedisMessageListenerContainer container = new RedisMessageListenerContainer();
    private volatile boolean stopped;

    public RedisNews(SafeRedis redis, Screens screens, ChatHandler phones) {
        this.redis = redis;
        this.screens = screens;
        this.phones = phones;
        container.setConnectionFactory(redis.connection());
        container.addMessageListener(this, List.of(ChannelTopic.of(ORDERS), ChannelTopic.of(CARDS), ChannelTopic.of(CHATS)));   // one line for all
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
        pass(ORDERS, String.valueOf(change.orderId()));
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(CardChanged change) {
        pass(CARDS, String.valueOf(change.orderId()));
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(BoardRebuilt news) {
        pass(CARDS, "all");
    }

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(ChatChanged change) {
        pass(CHATS, String.valueOf(change.orderId()));
    }

    @EventListener
    public void tell(Typing typing) {
        pass(CHATS, typing.orderId() + " " + typing.userId());
    }

    private void pass(String channel, String news) {
        try {
            redis.commands().convertAndSend(channel, news);
        } catch (DataAccessException ex) {
            LOG.warn("Redis can't pass on {} {}: {}", channel, news, ex.getClass().getSimpleName());
            hear(channel, news);   // at least those who are connected to us
        }
    }

    @Override
    public void onMessage(Message message, byte[] pattern) {
        hear(new String(message.getChannel()), new String(message.getBody()));
    }

    private void hear(String channel, String news) {
        if (news.equals("all")) {
            screens.startOver();
            return;
        }
        String[] numbers = news.split(" ");
        long orderId = Long.parseLong(numbers[0]);
        if (channel.equals(ORDERS)) {
            screens.orderChanged(orderId);
            phones.chatChanged(orderId);   // when the order is collected, the chat is over
        } else if (channel.equals(CARDS)) {
            screens.cardChanged(orderId);
        } else if (numbers.length == 1) {
            phones.chatChanged(orderId);
        } else {
            phones.typing(orderId, Long.parseLong(numbers[1]));
        }
    }

    /** False as long as Redis hasn't answered. Then the news of the other copies doesn't reach us. */
    public boolean listening() {
        return container.isListening();
    }

    /** Also runs when the connection is back after a break. Redis kept nothing for us, so everybody starts over. */
    @Override
    public void onChannelSubscribed(byte[] channel, long count) {
        LOG.info("listening to {}", new String(channel));
        if (new String(channel).equals(ORDERS)) {
            screens.startOver();
        } else if (new String(channel).equals(CHATS)) {
            phones.lookAgain();
        }
    }

    @Override
    public void destroy() throws InterruptedException {
        stopped = true;
        // If Redis has just gone away, this waits for its answer forever, and then the whole app doesn't stop.
        Thread goodbye = Thread.startVirtualThread(() -> {
            try {
                container.destroy();
            } catch (Exception ex) {
                LOG.debug("Redis didn't hear our goodbye", ex);
            }
        });
        goodbye.join(Duration.ofSeconds(5));
    }
}
