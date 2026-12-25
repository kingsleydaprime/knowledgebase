package com.mamaput.notifications.office;

import com.mamaput.notifications.messages.Channel;
import com.mamaput.notifications.messages.Kind;
import com.mamaput.notifications.messages.Messages;
import com.mamaput.notifications.messages.Preferences;
import com.mamaput.notifications.messages.Preferences.Preference;
import com.mamaput.notifications.messages.Texts;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** For Mama's helpers. There's no login yet, so nobody outside this computer may reach it. */
@RestController
public class OfficeController {

    record NewText(String subject, String body) { }

    record Special(String id, String dish, int priceNaira) { }

    private final Texts texts;
    private final Preferences preferences;
    private final Messages messages;
    private final JdbcTemplate jdbc;

    public OfficeController(Texts texts, Preferences preferences, Messages messages, JdbcTemplate jdbc) {
        this.texts = texts;
        this.preferences = preferences;
        this.messages = messages;
        this.jdbc = jdbc;
    }

    @PostMapping("/texts/{kind}/{channel}")
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Integer> write(@PathVariable Kind kind, @PathVariable Channel channel, @RequestBody NewText text) {
        return Map.of("version", texts.save(kind, channel, text.subject(), text.body()));
    }

    @PostMapping("/texts/{kind}/{channel}/{version}/use")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void use(@PathVariable Kind kind, @PathVariable Channel channel, @PathVariable int version) {
        texts.use(kind, channel, version);
    }

    @PutMapping("/customers/{id}/preferences")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void prefer(@PathVariable long id, @RequestBody Preference wish) {
        if (wish.channels() == null || wish.channels().contains(null)) {
            throw new IllegalArgumentException("say which channels, or [] for none");
        }
        preferences.save(id, wish);
    }

    /** The id is our own, like "2026-12-25-suya". The same one twice is one special. */
    @PostMapping("/specials")
    public Map<String, Integer> special(@RequestBody Special special) {
        if (special.id() == null || special.dish() == null) {
            throw new IllegalArgumentException("a special needs an id and a dish");
        }
        return Map.of("customers", messages.tellAllWhoWantAdverts(Kind.SPECIAL, special.id(),
                Map.of("dish", special.dish(), "price", "₦" + "%,d".formatted(special.priceNaira()))));
    }

    /** "Why didn't I get anything?" */
    @GetMapping("/messages")
    public List<Map<String, Object>> of(@RequestParam long customerId) {
        return jdbc.queryForList("""
                SELECT kind, about, messages.status, why, send_after, channel, text_version, deliveries.status AS delivery,
                       company_id
                FROM messages LEFT JOIN deliveries ON message_id = messages.id
                WHERE customer_id = ? ORDER BY send_after DESC, sent_at DESC LIMIT 100""", customerId);
    }

    @ExceptionHandler
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    Map<String, String> notPossible(IllegalArgumentException ex) {
        return Map.of("error", String.valueOf(ex.getMessage()));
    }
}
