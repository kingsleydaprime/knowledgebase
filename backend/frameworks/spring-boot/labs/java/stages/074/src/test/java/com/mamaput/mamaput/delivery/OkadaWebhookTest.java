package com.mamaput.mamaput.delivery;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;
import static org.mockito.Mockito.verifyNoMoreInteractions;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

import com.mamaput.mamaput.shared.Signatures;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
class OkadaWebhookTest {

    private static final String FOUND = "{\"event\": \"rider.found\", \"bookingId\": \"ok-1\", \"reference\": \"42:1\", \"rider\": \"Sọlá\"}";

    @Autowired
    MockMvc mvc;

    @MockitoBean
    DeliveriesService service;

    private int send(String body, long at, String secret) throws Exception {
        String signature = Signatures.sign("HmacSHA256", secret, (at + "." + body).getBytes(StandardCharsets.UTF_8));
        return mvc.perform(post("/webhooks/okada").contentType("application/json").content(body)
                .header("Okada-Signature", "t=" + at + ",v1=" + signature)).andReturn().getResponse().getStatus();
    }

    private int send(String body) throws Exception {
        return send(body, Instant.now().getEpochSecond(), "only-for-tests-too");
    }

    @Test
    void whatTheySayIsHeard() throws Exception {
        assertEquals(200, send(FOUND));
        verify(service).hear(42, new News.RiderFound(1, "ok-1"));
        assertEquals(200, send(FOUND.replace("rider.found", "rider.none")));
        verify(service).hear(42, new News.NoRider(1));
        assertEquals(200, send(FOUND.replace("rider.found", "food.picked-up")));
        verify(service).hear(42, new News.PickedUp("ok-1"));
        assertEquals(200, send(FOUND.replace("rider.found", "food.arrived")));
        verify(service).hear(42, new News.Arrived("ok-1"));
        assertEquals(200, send(FOUND.replace("rider.found", "rider.is-hungry")));
        verifyNoMoreInteractions(service);
    }

    /** okada-secret is the one that we sign with. With it, our own webhook could be sent back to us. */
    @Test
    void nobodyElseIsHeard() throws Exception {
        long now = Instant.now().getEpochSecond();
        assertEquals(401, send(FOUND, now, "only-for-tests"));
        assertEquals(401, send(FOUND, now - 301, "only-for-tests-too"));
        assertEquals(401, mvc.perform(post("/webhooks/okada").contentType("application/json").content(FOUND))
                .andReturn().getResponse().getStatus());
        assertEquals(400, send("{\"event\": \"rider.found\", \"bookingId\": \"ok-1\", \"reference\": \"42\"}"));
        assertEquals(400, send("{\"event\": \"rider.found\", \"reference\": \"42:1\"}"));
        assertEquals(400, send("rice"));
        verifyNoInteractions(service);
    }
}
