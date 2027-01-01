package com.mamaput.notifications.messages;

import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.when;

import com.mamaput.notifications.events.Event;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneId;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.TestConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Import;
import org.springframework.context.annotation.Primary;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import tools.jackson.databind.json.JsonMapper;

/** The whole office with its real database. We set the clock, and the companies write down what they get. */
@SpringBootTest
@Import(Office.Fakes.class)
@ActiveProfiles("live")
abstract class Office {

    /** What the companies got, like "SMS +234… Hello Bayo". */
    static final List<String> OUT = Collections.synchronizedList(new ArrayList<>());
    static final Map<Channel, RuntimeException> TROUBLE = new HashMap<>();
    static Runnable whileSending = () -> { };
    static Instant now;

    @TestConfiguration
    static class Fakes {

        record FakeCompany(Channel channel) implements Company {

            @Override
            public String send(String to, Words words, String ourId) {
                if (TROUBLE.containsKey(channel)) {
                    throw TROUBLE.get(channel);
                }
                whileSending.run();
                OUT.add(channel + " " + to + " " + (words.subject() == null ? "" : words.subject() + " | ") + words.body());
                return ourId;
            }
        }

        @Bean
        Company email() {
            return new FakeCompany(Channel.EMAIL);
        }

        @Bean
        Company sms() {
            return new FakeCompany(Channel.SMS);
        }

        @Bean
        Company whatsapp() {
            return new FakeCompany(Channel.WHATSAPP);
        }

        @Bean
        @Primary
        Clock ourClock() {
            return new Clock() {
                @Override
                public Instant instant() {
                    return now;
                }

                @Override
                public ZoneId getZone() {
                    return ZoneOffset.UTC;
                }

                @Override
                public Clock withZone(ZoneId zone) {
                    return this;
                }
            };
        }
    }

    static final Contact BAYO = new Contact("Bayo", "bayo@test.example", "+2348031234567");

    @Autowired
    OrderMessages orders;

    @Autowired
    Messages messages;

    @Autowired
    Sender sender;

    @Autowired
    Preferences preferences;

    @Autowired
    Texts texts;

    @Autowired
    JdbcTemplate jdbc;

    @Autowired
    JsonMapper json;

    @MockitoBean
    Customers customers;

    @MockitoBean
    Dishes dishes;

    @BeforeEach
    void anEmptyOffice() {
        for (String table : List.of("deliveries", "messages", "preferences", "latest_news")) {
            jdbc.update("DELETE FROM " + table);
        }
        jdbc.update("UPDATE texts SET in_use = false WHERE version > 1");
        jdbc.update("DELETE FROM texts WHERE version > 1");
        jdbc.update("UPDATE texts SET in_use = true");
        OUT.clear();
        TROUBLE.clear();
        whileSending = () -> { };
        inLagos("2026-12-07T12:00");
        when(customers.find(anyLong())).thenReturn(Optional.empty());
        when(customers.find(7)).thenReturn(Optional.of(BAYO));
    }

    static void inLagos(String time) {
        now = OffsetDateTime.parse(time + "+01:00").toInstant();
    }

    /** Lets time go by, and then the sender looks. Returns what went out just now. */
    List<String> later(Duration wait) {
        now = now.plus(wait);
        OUT.clear();
        sender.sendAll();
        return List.copyOf(OUT);
    }

    List<String> sendNow() {
        return later(Duration.ZERO);
    }

    Event event(String type, int version, String data) {
        return new Event(UUID.randomUUID(), type, version, now, "9f1c-42", json.readTree(data));
    }

    Event paid() {
        return event("order.paid", 1, "{\"orderId\": 42, \"customerId\": 7, \"totalNaira\": 3000}");
    }

    Event ready(int dishId) {
        return event("order.ready", 1, "{\"orderId\": 42, \"customerId\": 7, \"dishId\": " + dishId + "}");
    }

    Event cancelled(String reason) {
        return event("order.cancelled", 1, "{\"orderId\": 42, \"customerId\": 7, \"reason\": \"" + reason + "\"}");
    }

    Event news(String type) {
        return event(type, 1, "{\"orderId\": 42, \"customerId\": 7}");
    }

    /** Like "sent null". */
    String state(Kind kind) {
        return jdbc.queryForObject("SELECT status || ' ' || coalesce(why, 'null') FROM messages WHERE kind = ? "
                + "ORDER BY send_after DESC LIMIT 1", String.class, kind.name());
    }

    int rows(String table) {
        return jdbc.queryForObject("SELECT count(*) FROM " + table, Integer.class);
    }

    void prefer(boolean adverts, Channel... channels) {
        preferences.save(7, new Preferences.Preference(List.of(channels), adverts));
    }
}
