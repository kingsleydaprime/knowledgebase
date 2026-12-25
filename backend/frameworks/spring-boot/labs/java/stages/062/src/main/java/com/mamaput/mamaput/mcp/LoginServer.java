package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.InvalidTokenException;
import com.nimbusds.jose.jwk.source.JWKSourceBuilder;
import com.nimbusds.jose.proc.SecurityContext;
import com.nimbusds.jose.util.DefaultResourceRetriever;
import java.net.MalformedURLException;
import java.net.URI;
import java.time.Duration;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.jwt.BadJwtException;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimValidator;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.security.oauth2.jwt.JwtIssuerValidator;
import org.springframework.security.oauth2.jwt.JwtTimestampValidator;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.stereotype.Component;

/** Checks the tokens that the login server hands out. We never ask it about a token: its public keys are enough. */
@Component
public class LoginServer {

    private static final int TWO_SECONDS = 2_000;
    private static final int BIGGEST_ANSWER = 50_000;

    private final NimbusJwtDecoder decoder;

    public LoginServer(McpAddress address, @Value("${mama.put.login-server-keys}") String keysUrl)
            throws MalformedURLException {
        decoder = NimbusJwtDecoder.withJwkSource(JWKSourceBuilder.<SecurityContext>create(
                        URI.create(keysUrl).toURL(),
                        new DefaultResourceRetriever(TWO_SECONDS, TWO_SECONDS, BIGGEST_ANSWER))
                .outageTolerant(Duration.ofHours(1).toMillis())   // it's down? The old keys are still good
                .build()).build();

        JwtTimestampValidator time = new JwtTimestampValidator();
        time.setAllowEmptyExpiryClaim(false);   // a token without an end would be good for ever
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
                time,
                new JwtIssuerValidator(address.loginServer()),
                new JwtClaimValidator<List<String>>("aud", names -> names != null && names.contains(address.url())),
                new JwtClaimValidator<String>("sub", subject -> subject != null && !subject.isBlank())));
    }

    public Jwt check(String token) {
        try {
            return decoder.decode(token);
        } catch (BadJwtException ex) {
            throw new InvalidTokenException();
        } catch (JwtException ex) {   // the token may be fine, but we can't get the keys
            throw new LoginServerDownException(ex);
        }
    }

    /** The login server wrote this name, so the app can't lie here. */
    static String appOf(Jwt token) {
        String app = token.getClaimAsString("client_id");
        return app == null ? "unknown" : app;
    }

    static List<String> scopesOf(Jwt token) {
        String scopes = token.getClaimAsString("scope");
        return scopes == null ? List.of() : List.of(scopes.split(" "));
    }
}
