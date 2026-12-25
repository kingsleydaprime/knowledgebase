package com.mamaput.mamaput.chat;

/** The order is collected, so there's nothing left to talk about. */
public class ChatOverException extends RuntimeException {

    public ChatOverException(long orderId) {
        super("The chat of order " + orderId + " is over.");
    }
}
