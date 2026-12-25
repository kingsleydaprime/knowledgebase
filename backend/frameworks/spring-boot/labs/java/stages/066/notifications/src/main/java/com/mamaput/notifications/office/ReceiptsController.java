package com.mamaput.notifications.office;

import com.mamaput.notifications.messages.Channel;
import com.mamaput.notifications.messages.DeliveryReceipts;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.HexFormat;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.databind.json.JsonMapper;

/** The companies call us here. Without the right signature, anybody could say that a message arrived. */
@RestController
public class ReceiptsController {

    record Receipt(String id, String status) { }

    private final DeliveryReceipts receipts;
    private final JsonMapper json;
    private final SecretKeySpec secret;

    public ReceiptsController(DeliveryReceipts receipts, JsonMapper json,
                              @Value("${notifications.receipts-secret}") String secret) {
        this.receipts = receipts;
        this.json = json;
        this.secret = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
    }

    @PostMapping("/receipts/{channel}")
    public ResponseEntity<Void> hear(@PathVariable Channel channel, @RequestBody byte[] body,
                                     @RequestHeader("X-Signature") String signature) {
        if (!MessageDigest.isEqual(sign(body).getBytes(StandardCharsets.UTF_8), signature.getBytes(StandardCharsets.UTF_8))) {
            return ResponseEntity.status(401).build();
        }
        Receipt receipt = json.readValue(body, Receipt.class);
        boolean known = switch (String.valueOf(receipt.status())) {
            case "delivered" -> receipts.hear(channel, receipt.id(), true);
            case "failed" -> receipts.hear(channel, receipt.id(), false);
            default -> true;   // "on its way" and other news that we don't need
        };
        // Unknown? Maybe they were faster than our own transaction. After a 404, they try again.
        return ResponseEntity.status(known ? 200 : 404).build();
    }

    private String sign(byte[] body) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(secret);
            return HexFormat.of().formatHex(mac.doFinal(body));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);   // every Java has it
        }
    }
}
