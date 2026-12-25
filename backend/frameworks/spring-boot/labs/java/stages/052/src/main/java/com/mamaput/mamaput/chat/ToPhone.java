package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;

/** What a phone gets. "mine" and "clientId" tell it that its own message has arrived. */
public record ToPhone(String type, int number, boolean mine, String clientId, String text, OffsetDateTime sentAt) {

    static ToPhone of(ChatMessage message, long readerId) {
        return new ToPhone("message", message.number(), message.senderId() == readerId, message.clientId(),
                message.text(), message.sentAt());
    }
}
