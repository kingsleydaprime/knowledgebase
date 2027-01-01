package com.mamaput.notifications.office;

import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.JwtClaimValidator;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtTimestampValidator;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class LoginConfig {

    /** Asks the app for its public keys, and keeps them for five minutes. */
    @Bean
    JwtDecoder customerTokens(@Value("${notifications.keys}") String keys) {
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSetUri(keys).jwsAlgorithm(SignatureAlgorithm.ES256).build();
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(new JwtTimestampValidator(),
                new JwtClaimValidator<Object>("iss", "mama-put-api"::equals),
                new JwtClaimValidator<List<String>>("aud", names -> names != null && names.contains("mama-put-app"))));
        return decoder;
    }

    /** Receipts have a signature instead, and /health is for machines. The gateway doesn't lead anybody there. */
    @Bean
    WebMvcConfigurer lock(JwtDecoder customerTokens) {
        return new WebMvcConfigurer() {
            @Override
            public void addInterceptors(InterceptorRegistry registry) {
                registry.addInterceptor(new Login(customerTokens)).excludePathPatterns("/receipts/**", "/health", "/error");
            }
        };
    }
}
