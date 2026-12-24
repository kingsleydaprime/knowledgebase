package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.Signatures;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RestController;
import tools.jackson.core.JacksonException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

@Tag(name = "Payments")
@RestController
public class PaystackWebhookController {

    record Charge(String reference, String status, int amount, String currency) {
    }

    private final PaymentsService paymentsService;
    private final ObjectMapper objectMapper;
    private final String secret;

    public PaystackWebhookController(PaymentsService paymentsService, ObjectMapper objectMapper,
                                     @Value("${mama.put.paystack-secret}") String secret) {
        this.paymentsService = paymentsService;
        this.objectMapper = objectMapper;
        this.secret = secret;
    }

    @Operation(summary = "Only for Paystack. Needs its signature, not a login.")
    @PostMapping("/webhooks/paystack")
    public void receive(@RequestBody byte[] body,
                        @RequestHeader(name = "x-paystack-signature", required = false) String signature) {
        // 1. Is it really from Paystack? Nothing else happens before we know.
        if (!Signatures.same(Signatures.sign("HmacSHA512", secret, body), signature)) {
            throw new BadSignatureException();
        }
        try {
            // 2. Only now do we read it. News we have no use for gets a 200 too, or Paystack sends it again.
            JsonNode event = objectMapper.readTree(body);
            if (!event.path("event").asString("").equals("charge.success")) {
                return;
            }
            // 3. Count the money.
            Charge charge = objectMapper.treeToValue(event.path("data"), Charge.class);
            if (charge == null || charge.reference() == null) {
                throw new BadWebhookException();
            }
            paymentsService.settle(charge.reference(),
                    new SeenPayment(charge.status(), charge.amount(), charge.currency()));
        } catch (JacksonException ex) {
            throw new BadWebhookException();
        }
    }
}
