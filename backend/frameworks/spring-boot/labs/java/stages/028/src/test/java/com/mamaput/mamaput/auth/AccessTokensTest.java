package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Base64;
import java.util.List;
import java.util.function.Consumer;
import javax.crypto.spec.SecretKeySpec;
import org.junit.jupiter.api.Test;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

class AccessTokensTest {

    private static final String SECRET = "a-test-secret-of-at-least-32-characters";

    private final AccessTokens tokens = new AccessTokensConfig().accessTokens(SECRET);

    @Test
    void readsBackWhatItSigned() {
        AuthUser ada = new AuthUser(42, Role.CUSTOMER);
        assertEquals(ada, tokens.verify(tokens.sign(ada)));
    }

    @Test
    void refusesAChangedToken() {
        String[] parts = tokens.sign(new AuthUser(42, Role.CUSTOMER)).split("\\.");
        String payload = new String(Base64.getUrlDecoder().decode(parts[1]), StandardCharsets.UTF_8);
        String asAdmin = base64(payload.replace("customer", "admin"));
        refused(parts[0] + "." + asAdmin + "." + parts[2]);
        refused(base64("{\"alg\":\"none\"}") + "." + asAdmin + ".");
        refused("jollof");
    }

    @Test
    void refusesOurSignatureWithTheWrongClaims() {
        assertEquals(42, tokens.verify(signed(claims -> { })).id());   // the claims below are the only difference
        refused(signed(claims -> claims.issuer("okada-riders")));
        refused(signed(claims -> claims.audience(List.of("okada-app"))));
        refused(signed(claims -> claims.claims(all -> all.remove("aud"))));
        refused(signed(claims -> claims.subject("ada")));
        refused(signed(claims -> claims.claim("role", "boss")));
        refused(signed(claims -> claims.issuedAt(Instant.now().minusSeconds(1000))
                .expiresAt(Instant.now().minusSeconds(100))));
    }

    @Test
    void refusesAShortSecret() {
        assertThrows(IllegalStateException.class, () -> new AccessTokensConfig().accessTokens("jollof123"));
    }

    private void refused(String token) {
        assertThrows(InvalidTokenException.class, () -> tokens.verify(token));
    }

    private static String base64(String text) {
        return Base64.getUrlEncoder().withoutPadding().encodeToString(text.getBytes(StandardCharsets.UTF_8));
    }

    /** A token signed with our own secret, with some of its claims changed. */
    private static String signed(Consumer<JwtClaimsSet.Builder> change) {
        JwtClaimsSet.Builder claims = JwtClaimsSet.builder()
                .issuer(AccessTokens.ISSUER).audience(List.of(AccessTokens.AUDIENCE))
                .subject("42").claim("role", "customer")
                .expiresAt(Instant.now().plusSeconds(900));
        change.accept(claims);
        var key = new SecretKeySpec(SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        return NimbusJwtEncoder.withSecretKey(key).build().encode(JwtEncoderParameters.from(
                JwsHeader.with(MacAlgorithm.HS256).build(), claims.build())).getTokenValue();
    }
}
