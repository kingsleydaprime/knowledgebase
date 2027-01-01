package com.mamaput.gateway;

import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.cloud.gateway.filter.GatewayFilter;
import org.springframework.cloud.gateway.filter.factory.AbstractGatewayFilterFactory;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.BadJwtException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimValidator;
import org.springframework.security.oauth2.jwt.JwtTimestampValidator;
import org.springframework.security.oauth2.jwt.NimbusReactiveJwtDecoder;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;
import reactor.core.publisher.Mono;

/** "Login=staff" in application.yml. A first look only: the program behind us looks at the same token again. */
@Component
public class LoginGatewayFilterFactory extends AbstractGatewayFilterFactory<LoginGatewayFilterFactory.Config> {

    public static class Config {
        private String who;

        public String getWho() {
            return who;
        }

        public void setWho(String who) {
            this.who = who;
        }
    }

    private final NimbusReactiveJwtDecoder decoder;

    public LoginGatewayFilterFactory(@Value("${gateway.keys}") String keys) {
        super(Config.class);
        decoder = NimbusReactiveJwtDecoder.withJwkSetUri(keys).jwsAlgorithm(SignatureAlgorithm.ES256).build();
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(new JwtTimestampValidator(),
                new JwtClaimValidator<Object>("iss", "mama-put-api"::equals),
                new JwtClaimValidator<List<String>>("aud", names -> names != null && names.contains("mama-put-app"))));
    }

    @Override
    public List<String> shortcutFieldOrder() {
        return List.of("who");
    }

    @Override
    public GatewayFilter apply(Config config) {
        boolean staffOnly = config.getWho().equals("staff");
        return (exchange, chain) -> {
            String header = exchange.getRequest().getHeaders().getFirst("Authorization");
            if (header == null || !header.startsWith("Bearer ")) {
                return Mono.error(new ResponseStatusException(HttpStatus.UNAUTHORIZED, "please log in"));
            }
            return decoder.decode(header.substring(7))
                    .onErrorMap(BadJwtException.class, ex -> new ResponseStatusException(HttpStatus.UNAUTHORIZED, "this token is no good"))
                    .onErrorMap(ex -> !(ex instanceof ResponseStatusException), ex -> new ResponseStatusException(HttpStatus.SERVICE_UNAVAILABLE, "we can't check your login right now", ex))
                    .filter(token -> !staffOnly || isStaff(token))
                    .switchIfEmpty(Mono.error(() -> new ResponseStatusException(HttpStatus.FORBIDDEN, "only for Mama's helpers")))
                    .flatMap(token -> chain.filter(exchange));   // the token goes on as it is, and we add nothing
        };
    }

    private static boolean isStaff(Jwt token) {
        return List.of("staff", "admin").contains(String.valueOf(token.getClaimAsString("role")));
    }
}
