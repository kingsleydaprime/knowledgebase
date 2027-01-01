package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.nimbusds.jose.jwk.ECKey;
import com.nimbusds.jwt.JWTParser;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Base64;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.Consumer;
import javax.crypto.spec.SecretKeySpec;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

class AccessTokensTest {

    private static final String SECRET = "a-test-secret-of-at-least-32-characters";

    private final AccessTokens tokens = with(SECRET);

    private static final ECKey KEY = newKey();

    static AccessTokens forTests() {
        return with("");
    }

    private static AccessTokens with(String oldSecret) {
        return new AccessTokensConfig().accessTokens(KEY, oldSecret);
    }

    private static ECKey newKey() {
        try {
            return new AccessTokensConfig().usersKey("");
        } catch (Exception ex) {
            throw new IllegalStateException(ex);
        }
    }

    /** The three states of the change: old and new, and then only new. */
    @Test
    void anOldTokenIsGoodAsLongAsTheOldSecretIsThere() throws Exception {
        String old = signed(claims -> { });
        assertEquals(42, with(SECRET).verify(old).id());
        assertThrows(InvalidTokenException.class, () -> with("").verify(old));
        assertThrows(InvalidTokenException.class, () -> with("another-secret-of-at-least-32-characters").verify(old));
        assertEquals("ES256", JWTParser.parse(with(SECRET).sign(new AuthUser(42, Role.CUSTOMER))).getHeader().getAlgorithm().getName());
    }

    /** The oldest trick: use our public key, which everybody knows, as if it were the shared secret. */
    @Test
    void thePublicKeyIsNotASecret() throws Exception {
        for (String known : List.of(KEY.toPublicJWK().toJSONString(), Base64.getEncoder().encodeToString(KEY.toECPublicKey().getEncoded()))) {
            refused(signedWith(known, claims -> { }));
        }
    }

    /** As scripts/make-keys.sh writes it: both halves, one after the other. */
    @Test
    void readsTheKeyFromItsFile(@TempDir Path folder) throws Exception {
        Path file = folder.resolve("users-private.pem");
        Files.writeString(file, "-----BEGIN PRIVATE KEY-----\n" + Base64.getMimeEncoder().encodeToString(KEY.toECPrivateKey().getEncoded())
                + "\n-----END PRIVATE KEY-----\n-----BEGIN PUBLIC KEY-----\n"
                + Base64.getMimeEncoder().encodeToString(KEY.toECPublicKey().getEncoded()) + "\n-----END PUBLIC KEY-----\n");
        ECKey read = new AccessTokensConfig().usersKey(file.toString());
        assertEquals(KEY.toPublicJWK(), read.toPublicJWK());
        assertThrows(NoSuchFileException.class, () -> new AccessTokensConfig().usersKey(folder.resolve("nothing.pem").toString()));
    }

    @Test
    void theKeysForEverybodyHaveNoPrivatePart() {
        Map<?, ?> shown = (Map<?, ?>) ((List<?>) new PublicKeysController(KEY).keys().getBody().get("keys")).getFirst();
        assertEquals(Set.of("kty", "crv", "x", "y", "use", "alg", "kid"), shown.keySet());
        assertTrue(KEY.toJSONObject().containsKey("d"));   // or this test would say nothing
    }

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
        assertThrows(IllegalStateException.class, () -> with("jollof123"));
    }

    private void refused(String token) {
        assertThrows(InvalidTokenException.class, () -> tokens.verify(token));
    }

    private static String base64(String text) {
        return Base64.getUrlEncoder().withoutPadding().encodeToString(text.getBytes(StandardCharsets.UTF_8));
    }

    /** A token signed with our own secret, with some of its claims changed. */
    private static String signed(Consumer<JwtClaimsSet.Builder> change) {
        return signedWith(SECRET, change);
    }

    private static String signedWith(String secret, Consumer<JwtClaimsSet.Builder> change) {
        JwtClaimsSet.Builder claims = JwtClaimsSet.builder()
                .issuer(AccessTokens.ISSUER).audience(List.of(AccessTokens.AUDIENCE))
                .subject("42").claim("role", "customer")
                .expiresAt(Instant.now().plusSeconds(900));
        change.accept(claims);
        var key = new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256");
        return NimbusJwtEncoder.withSecretKey(key).build().encode(JwtEncoderParameters.from(
                JwsHeader.with(MacAlgorithm.HS256).build(), claims.build())).getTokenValue();
    }
}
