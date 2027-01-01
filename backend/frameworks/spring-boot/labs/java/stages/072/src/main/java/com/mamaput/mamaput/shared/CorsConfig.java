package com.mamaput.mamaput.shared;

import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.servlet.FilterRegistrationBean;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.web.cors.CorsConfiguration;
import org.springframework.web.cors.UrlBasedCorsConfigurationSource;
import org.springframework.web.filter.CorsFilter;

@Configuration
@Profile("!behind-gateway")   // there, the gateway does this
public class CorsConfig {

    @Bean
    public FilterRegistrationBean<CorsFilter> corsFilter(
            @Value("${mama.put.allowed-origins}") List<String> allowedOrigins) {
        CorsConfiguration rules = new CorsConfiguration();
        rules.setAllowedOrigins(allowedOrigins);
        rules.setAllowedMethods(List.of("GET", "POST", "PATCH", "DELETE"));
        rules.setAllowedHeaders(List.of("Authorization", "Content-Type", "Api-Version", "Idempotency-Key"));
        rules.setExposedHeaders(List.of("Location", "Retry-After", "X-Request-Id", "Deprecation", "Sunset"));
        rules.setMaxAge(600L);

        UrlBasedCorsConfigurationSource everyPath = new UrlBasedCorsConfigurationSource();
        everyPath.registerCorsConfiguration("/**", rules);
        FilterRegistrationBean<CorsFilter> filter = new FilterRegistrationBean<>(new CorsFilter(everyPath));
        filter.setOrder(3);
        return filter;
    }
}
