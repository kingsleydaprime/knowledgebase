package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import java.io.IOException;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.Semaphore;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.PingMessage;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import tools.jackson.databind.ObjectMapper;

/** One phone in a chat. Its own thread does all the sending, so everything goes out one after the other. */
class Phone {

    private static final Logger LOG = LoggerFactory.getLogger(Phone.class);

    private static final TextMessage TYPING = new TextMessage("{\"type\":\"typing\"}");
    private static final TextMessage PING = new TextMessage("{\"type\":\"ping\"}");

    final AuthUser user;
    final long orderId;
    private final WebSocketSession session;
    private final ChatService chat;
    private final ObjectMapper json;
    private final long pingNanos;
    private final Semaphore news = new Semaphore(1);   // 1, so the thread looks for messages at once
    private int sent;   // the number of the last message that this phone got
    private volatile boolean typing;   // the other one is writing
    private volatile boolean heard = true;
    private volatile boolean open = true;

    Phone(WebSocketSession session, AuthUser user, long orderId, int after, ChatService chat, ObjectMapper json,
          Duration ping) {
        this.session = session;
        this.user = user;
        this.orderId = orderId;
        this.sent = after;
        this.chat = chat;
        this.json = json;
        this.pingNanos = ping.toNanos();
    }

    /** There may be something new. Never waits. */
    void tell() {
        news.release();
    }

    /** A note, not a list: if this phone is slow, ten of these are still one. */
    void typing() {
        typing = true;
        tell();
    }

    /** The phone said something, or it answered a ping. So it's alive. */
    void heard() {
        heard = true;
    }

    void close() {
        open = false;
        tell();   // wakes the thread up, so that it can stop
    }

    /** Runs as long as the phone is there. */
    void run() {
        CloseStatus why = CloseStatus.GOING_AWAY;
        try {
            long nextPing = System.nanoTime() + pingNanos;
            while (open) {
                boolean something = news.tryAcquire(nextPing - System.nanoTime(), TimeUnit.NANOSECONDS);
                news.drainPermits();   // told five times? We look once
                if (open && something) {
                    sendNew();
                    if (typing) {
                        typing = false;
                        session.sendMessage(TYPING);
                    }
                }
                if (open && System.nanoTime() >= nextPing) {
                    if (!heard) {
                        LOG.debug("no answer to our ping, so this phone is gone");
                        return;
                    }
                    heard = false;
                    session.sendMessage(new PingMessage());   // the phone answers this by itself
                    session.sendMessage(PING);   // and this one is for our page, which can't see the other
                    nextPing = System.nanoTime() + pingNanos;
                }
            }
        } catch (OrderNotFoundException | ChatOverException ex) {
            why = CloseStatus.POLICY_VIOLATION;   // another rider has the order, or it's collected
        } catch (IOException | IllegalStateException ex) {
            LOG.debug("a phone is gone: {}", ex.getMessage());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        } catch (RuntimeException ex) {
            LOG.warn("this phone has to come back", ex);
            why = CloseStatus.SERVER_ERROR;
        } finally {
            hangUp(why);
        }
    }

    private void sendNew() throws IOException {
        List<ChatMessage> next;
        do {
            next = chat.after(user, orderId, sent);
            for (ChatMessage message : next) {
                session.sendMessage(new TextMessage(json.writeValueAsString(ToPhone.of(message, user.id()))));
                sent = message.number();
            }
        } while (next.size() == ChatService.PAGE);
    }

    private void hangUp(CloseStatus why) {
        try {
            session.close(why);
        } catch (IOException | IllegalStateException ex) {
            LOG.debug("it was closed already: {}", ex.getMessage());
        }
    }
}
