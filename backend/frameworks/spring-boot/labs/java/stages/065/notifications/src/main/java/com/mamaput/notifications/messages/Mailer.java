package com.mamaput.notifications.messages;

public interface Mailer {

    void send(String to, String subject, String text);
}
