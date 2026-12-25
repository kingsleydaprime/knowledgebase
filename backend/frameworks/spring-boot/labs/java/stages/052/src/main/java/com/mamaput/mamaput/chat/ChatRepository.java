package com.mamaput.mamaput.chat;

import java.util.List;

public interface ChatRepository {

    /**
     * Gives the message the next number of this chat and keeps it. If the phone sent it before, nothing happens.
     * The order must be locked, or two messages could get the same number.
     */
    void save(long orderId, long senderId, String clientId, String text);

    /** The next messages after this number, oldest first. */
    List<ChatMessage> after(long orderId, int number, int limit);
}
