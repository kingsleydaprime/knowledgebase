package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import jakarta.validation.Validator;
import java.io.IOException;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.event.ContextClosedEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.CloseStatus;
import org.springframework.web.socket.PongMessage;
import org.springframework.web.socket.TextMessage;
import org.springframework.web.socket.WebSocketSession;
import org.springframework.web.socket.handler.TextWebSocketHandler;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

/** Spring calls this when a phone connects, says something or goes away. */
@Component
public class ChatHandler extends TextWebSocketHandler {

    private static final int MOST_PER_PERSON = 5;
    private static final long PAUSE_MILLIS = 200;

    private final Map<String, Phone> phones = new ConcurrentHashMap<>();
    private final ChatService chat;
    private final ObjectMapper json;
    private final Validator validator;
    private final Duration ping;
    private final int most;

    public ChatHandler(ChatService chat, ObjectMapper json, Validator validator,
                       @Value("${mama.put.chat-ping}") Duration ping,
                       @Value("${mama.put.most-phones}") int most) {
        this.chat = chat;
        this.json = json;
        this.validator = validator;
        this.ping = ping;
        this.most = most;
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) throws IOException {
        Map<String, Object> known = session.getAttributes();   // from ChatDoor
        AuthUser user = (AuthUser) known.get("user");
        if (phones.size() >= most || phones.values().stream().filter(phone -> phone.user.id() == user.id())
                .count() >= MOST_PER_PERSON) {
            session.close(CloseStatus.SERVICE_OVERLOAD);
            return;
        }
        Phone phone = new Phone(session, user, (Long) known.get("orderId"),
                (Integer) known.get("after"), chat, json, ping);
        phones.put(session.getId(), phone);
        Thread.startVirtualThread(() -> {
            try {
                phone.run();
            } finally {
                phones.remove(session.getId());
            }
        });
    }

    @Override
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws Exception {
        Phone phone = phones.get(session.getId());
        if (phone == null) {
            return;   // we've just hung up
        }
        phone.heard();
        try {
            FromPhone said = json.readValue(message.getPayload(), FromPhone.class);
            if (said == null || !validator.validate(said).isEmpty()) {
                session.close(CloseStatus.BAD_DATA);
                return;
            }
            switch (said) {
                case FromPhone.Send send -> chat.send(phone.user, phone.orderId, send.clientId(), send.text().strip());
                case FromPhone.Typing typing -> chat.typing(phone.user, phone.orderId);
            }
            Thread.sleep(PAUSE_MILLIS);   // so at most five a second. The rest waits, and not in our memory
        } catch (JacksonException ex) {
            session.close(CloseStatus.BAD_DATA);
        } catch (OrderNotFoundException | ChatOverException ex) {
            session.close(CloseStatus.POLICY_VIOLATION);
        }
    }

    @Override
    protected void handlePongMessage(WebSocketSession session, PongMessage message) {
        Phone phone = phones.get(session.getId());
        if (phone != null) {
            phone.heard();
        }
    }

    @Override
    public void afterConnectionClosed(WebSocketSession session, CloseStatus status) {
        Phone phone = phones.get(session.getId());
        if (phone != null) {
            phone.close();
        }
    }

    public void chatChanged(long orderId) {
        phones.values().stream().filter(phone -> phone.orderId == orderId).forEach(Phone::tell);
    }

    public void typing(long orderId, long userId) {
        phones.values().stream().filter(phone -> phone.orderId == orderId && phone.user.id() != userId)
                .forEach(Phone::typing);
    }

    /** We may have missed something. A phone that has everything already gets nothing. */
    public void lookAgain() {
        phones.values().forEach(Phone::tell);
    }

    /** The app wants to stop. Each phone gets a last word, so that it goes to another copy at once. */
    @EventListener(ContextClosedEvent.class)
    public void closeAll() throws InterruptedException {
        phones.values().forEach(Phone::close);
        for (int i = 0; i < 20 && !phones.isEmpty(); i++) {
            Thread.sleep(100);   // at most two seconds, because a frozen phone takes nothing any more
        }
    }

    public int count() {
        return phones.size();
    }
}
