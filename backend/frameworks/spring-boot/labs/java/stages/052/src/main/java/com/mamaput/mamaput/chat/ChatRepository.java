package com.mamaput.mamaput.chat;

import java.util.List;

public interface ChatRepository {

    /**
     * Gives the message the next number of this chat and keeps it. If the phone sent it before, nothing happens.
     * The order must be locked, or two messages could get the same number.
     */
    void save(long orderId, long senderId, Long riderId, String clientId, String text);

    /**
     * The next messages after this number, oldest first. With a riderId, only what this rider may see:
     * not what was written while somebody else was bringing the order. Without one (null), everything.
     */
    List<ChatMessage> after(long orderId, int number, int limit, Long riderId);
}
