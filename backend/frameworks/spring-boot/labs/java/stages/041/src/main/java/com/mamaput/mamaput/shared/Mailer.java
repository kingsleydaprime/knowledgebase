package com.mamaput.mamaput.shared;

public interface Mailer {

    void send(String to, String subject, String text);
}
