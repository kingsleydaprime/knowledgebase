package com.mamaput.mamaput.grpc;

import com.nimbusds.jose.jwk.Curve;
import com.nimbusds.jose.jwk.ECKey;
import com.nimbusds.jose.jwk.JWK;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.source.ImmutableJWKSet;
import com.nimbusds.jwt.JWTParser;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.GeneralSecurityException;
import java.security.KeyFactory;
import java.security.interfaces.ECPublicKey;
import java.security.spec.X509EncodedKeySpec;
import java.text.ParseException;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Base64;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.stream.Stream;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.JwtClaimValidator;
import org.springframework.security.oauth2.jwt.JwtException;
import org.springframework.security.oauth2.jwt.JwtTimestampValidator;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.stereotype.Component;

/** The programs that we know, by their public keys. With a public key, we can check a signature, but not make one. */
@Component
public class Callers {

    static final String US = "mama-put-api";

    private static final Logger LOG = LoggerFactory.getLogger(Callers.class);
    private static final Duration LONGEST = Duration.ofMinutes(5);

    private final Map<String, NimbusJwtDecoder> decoders = new HashMap<>();

    /** The key of notifications is in notifications.pem. While it changes, there may be a notifications.2.pem, too. */
    public Callers(@Value("${mama.put.callers-folder}") Path folder) throws IOException, GeneralSecurityException {
        Map<String, List<JWK>> keys = new HashMap<>();
        if (Files.isDirectory(folder)) {
            try (Stream<Path> files = Files.list(folder)) {
                for (Path file : files.filter(one -> one.toString().endsWith(".pem")).toList()) {
                    keys.computeIfAbsent(file.getFileName().toString().split("\\.")[0], name -> new ArrayList<>()).add(read(file));
                }
            }
        }
        keys.forEach((name, all) -> decoders.put(name, decoderFor(all)));
        LOG.info("these programs may call us over gRPC, if their token is good: {}", decoders.keySet());
    }

    /** The name of the caller, or nothing if the token is no good. */
    public Optional<String> whoSent(String token) {
        try {
            String name = JWTParser.parse(token).getJWTClaimsSet().getIssuer();   // only a claim until now
            NimbusJwtDecoder decoder = decoders.get(name);
            if (decoder == null) {
                return Optional.empty();
            }
            decoder.decode(token);   // and here, the key of that program must fit
            return Optional.of(name);
        } catch (ParseException | JwtException ex) {
            LOG.warn("a gRPC call with a bad token: {}", ex.getMessage());
            return Optional.empty();
        }
    }

    private static NimbusJwtDecoder decoderFor(List<JWK> keys) {
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSource(new ImmutableJWKSet<>(new JWKSet(keys)))
                .jwsAlgorithm(SignatureAlgorithm.ES256).build();
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(
                new JwtTimestampValidator(),
                new JwtClaimValidator<Instant>("exp", end -> end != null && end.isBefore(Instant.now().plus(LONGEST))),
                new JwtClaimValidator<List<String>>("aud", names -> names != null && names.contains(US))));
        return decoder;
    }

    private static JWK read(Path file) throws IOException, GeneralSecurityException {
        String text = Files.readString(file).replaceAll("-----.*?-----|\\s", "");
        ECPublicKey key = (ECPublicKey) KeyFactory.getInstance("EC")
                .generatePublic(new X509EncodedKeySpec(Base64.getDecoder().decode(text)));
        return new ECKey.Builder(Curve.P_256, key).build();
    }
}
