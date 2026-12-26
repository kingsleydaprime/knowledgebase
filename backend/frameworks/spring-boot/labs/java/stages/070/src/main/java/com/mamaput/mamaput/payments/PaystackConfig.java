package com.mamaput.mamaput.payments;

import com.mamaput.mamaput.shared.Breaker;
import java.net.http.HttpClient;
import java.time.Clock;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.web.client.RestClient;

@Configuration
public class PaystackConfig {

    @Bean
    public Breaker paystackBreaker(Clock clock, @Value("${mama.put.breaker-rest}") Duration rest) {
        return new Breaker("Paystack", rest, clock, PaystackClient::isIll);
    }

    @Bean
    public RestClient paystackRestClient(@Value("${mama.put.paystack-url}") String url,
                                         @Value("${mama.put.paystack-secret}") String secret) {
        if (secret.isBlank()) {
            throw new IllegalStateException("PAYSTACK_SECRET_KEY must be set");
        }
        var connection = new JdkClientHttpRequestFactory(
                HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build());
        connection.setReadTimeout(Duration.ofSeconds(10));
        return RestClient.builder()
                .baseUrl(url)
                .defaultHeader("Authorization", "Bearer " + secret)
                .requestFactory(connection)
                .build();
    }
}
