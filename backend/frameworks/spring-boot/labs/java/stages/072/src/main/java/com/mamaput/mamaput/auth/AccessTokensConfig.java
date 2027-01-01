package com.mamaput.mamaput.auth;

import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.jwk.Curve;
import com.nimbusds.jose.jwk.ECKey;
import com.nimbusds.jose.jwk.JWK;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.KeyUse;
import com.nimbusds.jose.jwk.gen.ECKeyGenerator;
import com.nimbusds.jose.jwk.source.ImmutableJWKSet;
import com.nimbusds.jose.jwk.source.JWKSource;
import com.nimbusds.jose.proc.SecurityContext;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Optional;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.oauth2.jose.jws.MacAlgorithm;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.oauth2.jwt.NimbusJwtEncoder;

@Configuration
public class AccessTokensConfig {

    /** The key pair for our customers' tokens. Without a file (only in tests), it's a new one at each start. */
    @Bean
    public ECKey usersKey(@Value("${mama.put.users-key-file}") String file) throws IOException, JOSEException {
        ECKey pair = file.isBlank() ? new ECKeyGenerator(Curve.P_256).generate()
                : JWK.parseFromPEMEncodedObjects(Files.readString(Path.of(file))).toECKey();
        return new ECKey.Builder(pair).keyUse(KeyUse.SIGNATURE).algorithm(JWSAlgorithm.ES256).keyIDFromThumbprint().build();
    }

    /** The old secret is only here while old tokens are still around. Without it, nobody can use one. */
    @Bean
    public AccessTokens accessTokens(ECKey usersKey, @Value("${mama.put.jwt-secret}") String oldSecret) {
        JWKSource<SecurityContext> keys = new ImmutableJWKSet<>(new JWKSet(usersKey));
        return new AccessTokens(new NimbusJwtEncoder(keys),
                NimbusJwtDecoder.withJwkSource(keys).jwsAlgorithm(SignatureAlgorithm.ES256).build(), old(oldSecret));
    }

    private static Optional<JwtDecoder> old(String secret) {
        if (secret.isBlank()) {
            return Optional.empty();
        }
        if (secret.length() < 32) {
            throw new IllegalStateException("JWT_SECRET must be at least 32 characters long, or not be there at all");
        }
        return Optional.of(NimbusJwtDecoder.withSecretKey(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"))
                .macAlgorithm(MacAlgorithm.HS256).build());
    }
}
