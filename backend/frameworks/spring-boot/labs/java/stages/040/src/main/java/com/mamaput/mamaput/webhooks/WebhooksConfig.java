package com.mamaput.mamaput.webhooks;

import java.net.http.HttpClient;
import java.time.Duration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.client.JdkClientHttpRequestFactory;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.web.client.RestClient;

@Configuration
@EnableScheduling
public class WebhooksConfig {

    @Bean
    public RestClient partnerRestClient() {
        var connection = new JdkClientHttpRequestFactory(
                HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build());
        connection.setReadTimeout(Duration.ofSeconds(5));
        return RestClient.builder().requestFactory(connection).build();
    }
}
