package com.mamaput.notifications.messages;

import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.ECDSASigner;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import io.grpc.ClientInterceptor;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.interfaces.ECPrivateKey;
import java.time.Clock;
import java.time.Instant;
import java.util.Date;
import java.util.function.Supplier;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ssl.pem.PemContent;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.grpc.client.GlobalClientInterceptor;
import org.springframework.grpc.client.interceptor.security.BearerTokenAuthenticationInterceptor;

/** Puts a token on each call to the app. It says who we are, and it's only good for one minute. */
@Configuration
public class WhoWeAre {

    static final int SECONDS = 60;

    @Bean
    @GlobalClientInterceptor
    ClientInterceptor ourToken(@Value("${notifications.private-key-file}") Path file, Clock clock) throws IOException, JOSEException {
        ECDSASigner signer = new ECDSASigner((ECPrivateKey) PemContent.of(Files.readString(file)).getPrivateKey());
        Supplier<String> token = () -> sign(signer, clock.instant());
        return new BearerTokenAuthenticationInterceptor(token);   // it asks for a new one each time
    }

    static String sign(ECDSASigner signer, Instant now) {
        SignedJWT token = new SignedJWT(new JWSHeader(JWSAlgorithm.ES256), new JWTClaimsSet.Builder()
                .issuer("notifications").audience("mama-put-api")
                .issueTime(Date.from(now)).expirationTime(Date.from(now.plusSeconds(SECONDS))).build());
        try {
            token.sign(signer);
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
        return token.serialize();
    }
}
