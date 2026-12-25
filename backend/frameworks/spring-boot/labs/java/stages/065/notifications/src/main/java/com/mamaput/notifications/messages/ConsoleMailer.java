package com.mamaput.notifications.messages;

import org.springframework.stereotype.Component;

/** For your own computer: prints the email instead of sending it. */
@Component
public class ConsoleMailer implements Mailer {

    @Override
    public void send(String to, String subject, String text) {
        System.out.println("EMAIL to " + to + " | " + subject + " | " + text);
    }
}
