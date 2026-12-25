package com.mamaput.mamaput.mcp;

import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JOSEObjectType;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.jwk.gen.RSAKeyGenerator;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.time.Duration;
import java.time.Instant;
import java.util.Date;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;

/** A login server for tests. It shows its public keys, and signs whatever a test asks for. */
class TestLogin {

    static final String US = "http://localhost:8080/mcp";
    static final String ISSUER = "http://localhost:9092";

    final AtomicInteger asked = new AtomicInteger();   // how often somebody fetched the keys
    final HttpServer server;
    final RSAKey key = newKey("first");

    TestLogin() {
        try {
            server = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        } catch (IOException ex) {
            throw new IllegalStateException(ex);
        }
        server.createContext("/keys", call -> {
            asked.incrementAndGet();
            byte[] body = new JWKSet(key.toPublicJWK()).toString().getBytes();
            call.sendResponseHeaders(200, body.length);
            call.getResponseBody().write(body);
            call.close();
        });
        server.start();
    }

    String keysUrl() {
        return "http://127.0.0.1:" + server.getAddress().getPort() + "/keys";
    }

    String token(String subject, String scope) {
        return token(subject, scope, claims -> { });
    }

    /** A good token, but with something changed. */
    String token(String subject, String scope, Consumer<JWTClaimsSet.Builder> change) {
        return sign(key, "at+jwt", subject, scope, change);
    }

    static String sign(RSAKey key, String type, String subject, String scope, Consumer<JWTClaimsSet.Builder> change) {
        JWTClaimsSet.Builder claims = new JWTClaimsSet.Builder().issuer(ISSUER).audience(US).subject(subject)
                .claim("scope", scope).claim("client_id", "bayos-assistant").expirationTime(Date.from(Instant.now().plus(Duration.ofHours(1))));
        change.accept(claims);
        try {
            SignedJWT token = new SignedJWT(new JWSHeader.Builder(JWSAlgorithm.RS256)
                    .type(new JOSEObjectType(type)).keyID(key.getKeyID()).build(), claims.build());
            token.sign(new RSASSASigner(key));
            return token.serialize();
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static RSAKey newKey(String name) {
        try {
            return new RSAKeyGenerator(2048).keyID(name).generate();
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
    }
}
