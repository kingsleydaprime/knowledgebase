package com.mamaput.mamaput.chat;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.List;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryChatRepository implements ChatRepository {

    private record Kept(ChatMessage message, Long riderId) {
    }

    private final List<Kept> messages = new ArrayList<>();

    @Override
    public synchronized void save(long orderId, long senderId, Long riderId, String clientId, String text) {
        List<ChatMessage> chat = messages.stream().map(Kept::message)
                .filter(message -> message.orderId() == orderId).toList();
        if (chat.stream().noneMatch(old -> old.senderId() == senderId && old.clientId().equals(clientId))) {
            messages.add(new Kept(new ChatMessage(orderId, chat.size() + 1, senderId, clientId, text,
                    OffsetDateTime.now()), riderId));
        }
    }

    @Override
    public synchronized List<ChatMessage> after(long orderId, int number, int limit, Long riderId) {
        return messages.stream()
                .filter(kept -> riderId == null || kept.riderId() == null || kept.riderId().equals(riderId))
                .map(Kept::message)
                .filter(message -> message.orderId() == orderId && message.number() > number)
                .limit(limit)
                .toList();
    }
}
