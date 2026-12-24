package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class WebhookJobTest {

    private static final String URL = "https://okada.test/hooks";
    private static final String BODY = "{\"event\":\"order.ready\"}";

    private final FakeClock clock = new FakeClock();
    private final InMemoryWebhookDeliveries deliveries = new InMemoryWebhookDeliveries();
    private final RestClient.Builder builder = RestClient.builder();
    private final MockRestServiceServer okada = MockRestServiceServer.bindTo(builder).build();
    private final WebhookJob job = new WebhookJob(deliveries, builder.build(), clock, "a-test-secret");

    /** What Okada must see now: the same body, signed with this moment. */
    private void expectOneTry(HttpStatus answer) {
        okada.reset();
        long now = clock.instant().getEpochSecond();
        String seal = Signatures.sign("HmacSHA256", "a-test-secret", (now + "." + BODY).getBytes(StandardCharsets.UTF_8));
        okada.expect(requestTo(URL)).andExpect(content().string(BODY))
                .andExpect(header("MamaPut-Signature", "t=" + now + ",v1=" + seal))
                .andRespond(withStatus(answer));
    }

    @Test
    void onlyAThankYouCounts() {
        UUID id = UUID.randomUUID();
        deliveries.add(id, URL, BODY);
        for (HttpStatus answer : new HttpStatus[]{HttpStatus.INTERNAL_SERVER_ERROR, HttpStatus.FOUND}) {
            expectOneTry(answer);
            assertThrows(RuntimeException.class, () -> job.run(id.toString()));
            assertFalse(deliveries.findById(id).orElseThrow().delivered());
        }
        expectOneTry(HttpStatus.OK);
        job.run(id.toString());
        job.run(id.toString());   // a job may run twice, but only one request was allowed
        okada.verify();
        assertTrue(deliveries.findById(id).orElseThrow().delivered());
    }
}
