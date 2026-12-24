package com.mamaput.mamaput.webhooks;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.content;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.header;
import static org.springframework.test.web.client.match.MockRestRequestMatchers.requestTo;
import static org.springframework.test.web.client.response.MockRestResponseCreators.withStatus;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;
import org.springframework.test.web.client.ExpectedCount;
import org.springframework.test.web.client.MockRestServiceServer;
import org.springframework.web.client.RestClient;

class WebhookSenderTest {

    private static final String URL = "https://okada.test/hooks";
    private static final String BODY = "{\"event\":\"order.ready\"}";

    private final FakeClock clock = new FakeClock();
    private final InMemoryWebhookDeliveries deliveries = new InMemoryWebhookDeliveries(clock);
    private final RestClient.Builder builder = RestClient.builder();
    private final MockRestServiceServer okada = MockRestServiceServer.bindTo(builder).build();
    private final WebhookSender sender = new WebhookSender(deliveries, builder.build(), clock, "a-test-secret");

    @BeforeEach
    void oneWebhookWaits() {
        deliveries.add(UUID.randomUUID(), URL, BODY);
    }

    /** What Okada must see now: the same body, signed with this moment. */
    private void expectTry(HttpStatus answer) {
        long now = clock.instant().getEpochSecond();
        String seal = Signatures.sign("HmacSHA256", "a-test-secret", (now + "." + BODY).getBytes(StandardCharsets.UTF_8));
        okada.expect(requestTo(URL)).andExpect(content().string(BODY))
                .andExpect(header("MamaPut-Signature", "t=" + now + ",v1=" + seal))
                .andRespond(withStatus(answer));
    }

    @Test
    void triesAgainUntilTheySayThanks() {
        for (HttpStatus answer : new HttpStatus[]{HttpStatus.INTERNAL_SERVER_ERROR, HttpStatus.FOUND, HttpStatus.OK}) {
            okada.reset();
            expectTry(answer);
            sender.sendAllDue();
            sender.sendAllDue();   // nothing is due yet, so this sends nothing
            okada.verify();
            clock.forward(Duration.ofSeconds(72));   // the longest second wait: 60 and a fifth
        }
        clock.forward(Duration.ofDays(1));
        assertTrue(deliveries.claimNext().isEmpty());
    }

    @Test
    void givesUpAfterFifteenTries() {
        okada.expect(ExpectedCount.times(15), requestTo(URL)).andRespond(withStatus(HttpStatus.INTERNAL_SERVER_ERROR));
        for (int day = 0; day < 20; day++) {
            sender.sendAllDue();
            clock.forward(Duration.ofDays(1));
        }
        okada.verify();
    }

    @Test
    void aDeadSenderLosesItsClaimAfterAMinute() {
        assertEquals(1, deliveries.claimNext().orElseThrow().attempts());   // and then its computer dies
        assertTrue(deliveries.claimNext().isEmpty());
        clock.forward(WebhookDeliveries.LEASE);
        assertEquals(2, deliveries.claimNext().orElseThrow().attempts());
    }
}
