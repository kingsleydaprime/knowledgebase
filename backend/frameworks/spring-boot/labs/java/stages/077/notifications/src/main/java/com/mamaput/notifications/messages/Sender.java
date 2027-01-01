package com.mamaput.notifications.messages;

import com.mamaput.notifications.Trail;
import java.sql.Timestamp;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.dao.DataAccessException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.json.JsonMapper;

/** Takes the messages whose time has come, one after the other. Other copies of this program take other ones. */
@Component
public class Sender {

    record Due(UUID id, long customerId, Kind kind, Map<String, String> blanks, int tries, String requestId) { }

    private static final Logger LOG = LoggerFactory.getLogger(Sender.class);

    private final JdbcTemplate jdbc;
    private final TransactionTemplate transaction;
    private final JsonMapper json;
    private final Clock clock;
    private final Customers customers;
    private final Dishes dishes;
    private final Preferences preferences;
    private final Texts texts;
    private final QuietHours quietHours;
    private final AdvertLimit advertLimit;
    private final Map<Channel, Company> companies = new HashMap<>();
    private final Duration retryPause;
    private final int mostTries;

    public Sender(JdbcTemplate jdbc, TransactionTemplate transaction, JsonMapper json, Clock clock, Customers customers,
                  Dishes dishes, Preferences preferences, Texts texts, QuietHours quietHours, AdvertLimit advertLimit,
                  List<Company> companies, @Value("${notifications.retry-pause}") Duration retryPause,
                  @Value("${notifications.most-tries}") int mostTries) {
        this.jdbc = jdbc;
        this.transaction = transaction;
        this.json = json;
        this.clock = clock;
        this.customers = customers;
        this.dishes = dishes;
        this.preferences = preferences;
        this.texts = texts;
        this.quietHours = quietHours;
        this.advertLimit = advertLimit;
        companies.forEach(company -> this.companies.put(company.channel(), company));
        this.retryPause = retryPause;
        this.mostTries = mostTries;
    }

    @Scheduled(fixedDelayString = "${notifications.send-pause}", initialDelayString = "${notifications.send-pause}")
    public void sendAll() {
        while (transaction.execute(status -> sendNext())) { }
    }

    /** False if there's nothing to do. */
    private boolean sendNext() {
        Instant now = clock.instant();
        Optional<Due> next = jdbc.query("""
                SELECT id, customer_id, kind, blanks, tries, request_id FROM messages
                WHERE status = 'waiting' AND send_after <= ? ORDER BY send_after LIMIT 1
                FOR UPDATE SKIP LOCKED""", (rs, rowNum) -> new Due(rs.getObject("id", UUID.class),
                rs.getLong("customer_id"), Kind.valueOf(rs.getString("kind")),
                json.readValue(rs.getString("blanks"), new TypeReference<Map<String, String>>() { }),
                rs.getInt("tries"), rs.getString("request_id")), Timestamp.from(now)).stream().findFirst();
        if (next.isEmpty()) {
            return false;
        }
        try (var step = Trail.follow(next.get().requestId())) {
            return tryToSend(next.get(), now);
        }
    }

    private boolean tryToSend(Due message, Instant now) {
        try {
            send(message, now);
        } catch (DataAccessException ex) {
            throw ex;   // our own database is in trouble, so we can't write anything down
        } catch (Breaker.OpenException ex) {
            return false;   // nobody can get a message now. We leave them all as they are, and look again soon
        } catch (RuntimeException ex) {
            tryLater(message, now, ex);
        }
        return true;
    }

    private void send(Due message, Instant now) {
        Kind kind = message.kind();
        if (kind.manner != Kind.Manner.AT_ONCE && quietHours.over(now).isAfter(now)) {
            wait(message, quietHours.over(now), "quiet-hours");
            return;
        }
        var wish = preferences.of(message.customerId());
        if (kind.manner == Kind.Manner.ADVERT) {
            if (!wish.adverts()) {
                end(message, "refused", "adverts-off");
                return;
            }
            if (advertLimit.reached(message.customerId(), now)) {
                end(message, "refused", "advert-limit");
                return;
            }
        }
        Optional<Contact> contact = customers.find(message.customerId());
        if (contact.isEmpty()) {
            end(message, "refused", "no-such-customer");
            return;
        }
        List<String> tried = jdbc.queryForList("SELECT channel FROM deliveries WHERE message_id = ?", String.class, message.id());
        for (Channel channel : wish.channels()) {
            String address = channel.addressOf(contact.get());
            Optional<Words> words = texts.inUse(kind, channel);
            if (companies.containsKey(channel) && !tried.contains(channel.name())
                    && !address.isEmpty() && words.isPresent()) {
                Map<String, String> values = new HashMap<>(message.blanks());
                values.put("name", contact.get().name());
                if (words.get().needs("dish") && !values.containsKey("dish")) {
                    values.put("dish", values.containsKey("dishId") ? dishes.nameOf(Long.parseLong(values.get("dishId"))) : Dishes.NO_NAME);
                }
                String companyId = companies.get(channel)
                        .send(address, words.get().fill(values), message.id() + "-" + channel);
                jdbc.update("INSERT INTO deliveries (message_id, channel, text_version, company_id, sent_at) VALUES (?, ?, ?, ?, ?)",
                        message.id(), channel.name(), words.get().version(), companyId, Timestamp.from(now));
                end(message, "sent", null);
                LOG.atInfo().addKeyValue("messageId", message.id()).addKeyValue("customerId", message.customerId())
                        .log("{} went out by {}", kind, channel);   // who it was, but not the address
                return;
            }
        }
        end(message, tried.isEmpty() ? "refused" : "failed", "no-channel-left");
    }

    private void end(Due message, String status, String why) {
        jdbc.update("UPDATE messages SET status = ?, why = ? WHERE id = ?", status, why, message.id());
    }

    private void wait(Due message, Instant until, String why) {
        jdbc.update("UPDATE messages SET send_after = ?, why = ? WHERE id = ?", Timestamp.from(until), why, message.id());
    }

    private void tryLater(Due message, Instant now, RuntimeException ex) {
        LOG.warn("message {} isn't out, try {}: {}", message.id(), message.tries() + 1, ex.toString());
        jdbc.update("UPDATE messages SET tries = tries + 1 WHERE id = ?", message.id());
        if (message.tries() + 1 >= mostTries) {
            end(message, "failed", "given-up");
        } else {
            wait(message, now.plus(retryPause), ex.getClass().getSimpleName());
        }
    }
}
