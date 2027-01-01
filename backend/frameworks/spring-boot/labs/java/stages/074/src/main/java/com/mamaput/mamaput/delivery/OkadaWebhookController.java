package com.mamaput.mamaput.delivery;

import com.mamaput.mamaput.payments.BadSignatureException;
import com.mamaput.mamaput.payments.BadWebhookException;
import com.mamaput.mamaput.shared.Signatures;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.ObjectMapper;

/** Okada Riders tells us here what becomes of a booking. */
@Tag(name = "Orders")
@RestController
public class OkadaWebhookController {

    record Said(String event, String bookingId, String reference) {
    }

    private static final Pattern SIGNATURE = Pattern.compile("t=(\\d{1,12}),v1=([0-9a-f]{64})");
    private static final Pattern REFERENCE = Pattern.compile("(\\d{1,18}):(\\d{1,3})");

    private final DeliveriesService service;
    private final ObjectMapper json;
    private final Clock clock;
    private final String secret;

    public OkadaWebhookController(DeliveriesService service, ObjectMapper json, Clock clock,
                                  @Value("${mama.put.okada-api-key}") String secret) {
        this.service = service;
        this.json = json;
        this.clock = clock;
        this.secret = secret;
    }

    @Operation(summary = "Only for Okada Riders. Needs their signature, not a login.")
    @PostMapping("/webhooks/okada")
    public void receive(@RequestBody byte[] body, @RequestHeader(name = "Okada-Signature", required = false) String signature) {
        if (!isTheirs(body, signature)) {
            throw new BadSignatureException();
        }
        Said said;
        try {
            said = json.readValue(body, Said.class);
        } catch (JacksonException ex) {
            throw new BadWebhookException();
        }
        Matcher reference = REFERENCE.matcher(String.valueOf(said.reference()));
        if (!reference.matches() || said.bookingId() == null) {
            throw new BadWebhookException();
        }
        int attempt = Integer.parseInt(reference.group(2));
        News news = switch (String.valueOf(said.event())) {
            case "rider.found" -> new News.RiderFound(attempt, said.bookingId());
            case "rider.none" -> new News.NoRider(attempt);
            case "food.picked-up" -> new News.PickedUp(said.bookingId());
            case "food.arrived" -> new News.Arrived(said.bookingId());
            default -> null;   // other news that we don't need
        };
        if (news != null) {
            service.hear(Long.parseLong(reference.group(1)), news);   // only then we say 200, or they'd never tell us again
        }
    }

    private boolean isTheirs(byte[] body, String header) {
        Matcher parts = SIGNATURE.matcher(header == null ? "" : header);
        if (!parts.matches() || Math.abs(clock.instant().getEpochSecond() - Long.parseLong(parts.group(1))) > 300) {
            return false;   // over 5 minutes old: maybe somebody plays an old one again
        }
        byte[] signed = (parts.group(1) + "." + new String(body, StandardCharsets.ISO_8859_1)).getBytes(StandardCharsets.ISO_8859_1);
        return Signatures.same(Signatures.sign("HmacSHA256", secret, signed), parts.group(2));
    }
}
