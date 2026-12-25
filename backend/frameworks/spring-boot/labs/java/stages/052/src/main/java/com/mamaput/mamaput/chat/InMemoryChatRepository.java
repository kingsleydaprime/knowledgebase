package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryChatRepository implements ChatRepository {

    private final List<ChatMessage> messages = new ArrayList<>();

    @Override
    public synchronized void save(long orderId, long senderId, String clientId, String text) {
        List<ChatMessage> chat = messages.stream().filter(message -> message.orderId() == orderId).toList();
        if (chat.stream().noneMatch(old -> old.senderId() == senderId && old.clientId().equals(clientId))) {
            messages.add(new ChatMessage(orderId, chat.size() + 1, senderId, clientId, text, OffsetDateTime.now()));
        }
    }

    @Override
    public synchronized List<ChatMessage> after(long orderId, int number, int limit) {
        return messages.stream()
                .filter(message -> message.orderId() == orderId && message.number() > number)
                .limit(limit)
                .toList();
    }
}
