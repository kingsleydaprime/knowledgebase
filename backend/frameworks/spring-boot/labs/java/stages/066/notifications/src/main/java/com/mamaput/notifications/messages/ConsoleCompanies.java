package com.mamaput.notifications.messages;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;

/** For your own computer: these companies only print what they get. With the profile "live", you need real ones. */
@Configuration
@Profile("!live")
public class ConsoleCompanies {

    record ConsoleCompany(Channel channel) implements Company {

        @Override
        public String send(String to, Words words, String ourId) {
            System.out.println(channel + " to " + to + " | "
                    + (words.subject() == null ? "" : words.subject() + " | ") + words.body());
            return "console-" + ourId;
        }
    }

    @Bean
    Company email() {
        return new ConsoleCompany(Channel.EMAIL);
    }

    @Bean
    Company sms() {
        return new ConsoleCompany(Channel.SMS);
    }

    @Bean
    Company whatsapp() {
        return new ConsoleCompany(Channel.WHATSAPP);
    }
}
