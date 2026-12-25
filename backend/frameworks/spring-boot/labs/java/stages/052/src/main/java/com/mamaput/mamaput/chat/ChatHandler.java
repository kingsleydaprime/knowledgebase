package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import jakarta.validation.Validator;
import java.io.IOException;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;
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

    private final Map<String, Phone> phones = new ConcurrentHashMap<>();
    private final ChatService chat;
    private final ObjectMapper json;
    private final Validator validator;
    private final Duration ping;

    public ChatHandler(ChatService chat, ObjectMapper json, Validator validator,
                       @Value("${mama.put.chat-ping}") Duration ping) {
        this.chat = chat;
        this.json = json;
        this.validator = validator;
        this.ping = ping;
    }

    @Override
    public void afterConnectionEstablished(WebSocketSession session) {
        Map<String, Object> known = session.getAttributes();   // from ChatDoor
        Phone phone = new Phone(session, (AuthUser) known.get("user"), (Long) known.get("orderId"),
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
    protected void handleTextMessage(WebSocketSession session, TextMessage message) throws IOException {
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
            }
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

    @TransactionalEventListener(fallbackExecution = true)
    public void tell(ChatChanged change) {
        phones.values().stream().filter(phone -> phone.orderId == change.orderId()).forEach(Phone::tell);
    }

    /** When the order is collected, the chat is over. */
    @TransactionalEventListener(fallbackExecution = true)
    public void tell(OrderChanged change) {
        tell(new ChatChanged(change.orderId()));
    }

    public int count() {
        return phones.size();
    }
}
