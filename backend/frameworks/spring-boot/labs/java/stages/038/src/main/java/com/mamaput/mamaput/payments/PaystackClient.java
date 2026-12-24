package com.mamaput.mamaput.payments;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.Map;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@Component
public class PaystackClient implements PaymentProvider {

    private static final Logger LOG = LoggerFactory.getLogger(PaystackClient.class);

    private final RestClient paystack;
    private final String website;

    public PaystackClient(RestClient paystackRestClient, @Value("${mama.put.website}") String website) {
        this.paystack = paystackRestClient;
        this.website = website;
    }

    // Paystack puts every answer into the same envelope: {"status": true, "message": "…", "data": {…}}
    record StartAnswer(StartData data) {
    }

    record StartData(@JsonProperty("authorization_url") String authorizationUrl) {
    }

    @Override
    public String startCheckout(String email, int amountKobo, String reference) {
        StartAnswer answer = ask(() -> paystack.post()
                .uri("/transaction/initialize")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of("email", email, "amount", amountKobo, "currency", "NGN",
                        "reference", reference, "callback_url", website + "/payment-done"))
                .retrieve()
                .body(StartAnswer.class));
        if (answer == null || answer.data() == null || answer.data().authorizationUrl() == null) {
            LOG.warn("Paystack started {} without a link", reference);
            throw new PaymentCompanyException();
        }
        return answer.data().authorizationUrl();
    }

    /** Too slow, not there, an error, or not JSON: for our customer it's all the same problem. */
    private static <T> T ask(Supplier<T> question) {
        try {
            return question.get();
        } catch (RestClientException ex) {
            LOG.warn("Paystack call failed: {}", ex.getClass().getSimpleName());   // not their text, and never the key
            throw new PaymentCompanyException();
        }
    }
}
