package com.mamaput.mamaput.delivery;

import java.net.http.HttpClient;
import java.time.Duration;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.stereotype.Component;
import org.springframework.web.client.HttpClientErrorException;
import org.springframework.web.client.RestClient;

/** Asks Okada Riders for a rider. If anything goes wrong, it throws, and the job tries again. */
@Component
public class OkadaClient {

    record Booking(String bookingId) {
    }

    private final RestClient okada;

    public OkadaClient(@Value("${mama.put.okada-api}") String url, @Value("${mama.put.okada-api-key}") String key) {
        if (key.isBlank()) {
            throw new IllegalStateException("OKADA_API_KEY must be set");
        }
        var connection = new JdkClientHttpRequestFactory(HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(1)).build());
        connection.setReadTimeout(Duration.ofSeconds(5));
        this.okada = RestClient.builder().baseUrl(url).requestFactory(connection)
                .defaultHeader("Authorization", "Bearer " + key).build();
    }

    /** With the same reference, they give us the same booking again. So a second try doesn't bring a second rider. */
    public String book(String reference, String address) {
        Booking booking = okada.post().uri("/bookings").contentType(MediaType.APPLICATION_JSON)
                .header("Idempotency-Key", reference)
                .body(Map.of("reference", reference, "address", address))
                .retrieve().body(Booking.class);
        if (booking == null || booking.bookingId() == null) {
            throw new IllegalStateException("Okada Riders gave no number for " + reference);
        }
        return booking.bookingId();
    }

    /** We want that there's no rider. If they don't know this booking (any more), there's none, and that's fine. */
    public void cancel(String bookingId) {
        try {
            okada.delete().uri("/bookings/{id}", bookingId).retrieve().toBodilessEntity();
        } catch (HttpClientErrorException.NotFound ex) {
            // nothing to do
        }
    }
}
