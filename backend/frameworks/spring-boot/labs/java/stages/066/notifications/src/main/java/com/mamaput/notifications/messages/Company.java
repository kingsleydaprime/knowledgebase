package com.mamaput.notifications.messages;

/** Somebody who carries our messages: a mail company, a phone company, WhatsApp. */
public interface Company {

    Channel channel();

    /**
     * Gives them one message, and returns their number for it. An exception means: they didn't take it.
     * ourId is the same if we try again, so a good company notices and doesn't send it twice.
     */
    String send(String to, Words words, String ourId);
}
