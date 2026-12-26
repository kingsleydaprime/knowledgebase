package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.nimbusds.jose.crypto.ECDSAVerifier;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import io.grpc.Metadata;
import io.grpc.Server;
import io.grpc.ServerBuilder;
import io.grpc.ServerCall;
import io.grpc.ServerCallHandler;
import io.grpc.ServerInterceptor;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.interfaces.ECPublicKey;
import java.time.Instant;
import java.util.Base64;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

/** The whole program with a key of its own, and a small server that plays the app and writes down the headers. */
@SpringBootTest(properties = "notifications.app-deadline=10s")
@DirtiesContext
class WhoWeAreTest {

    private static final List<String> HEADERS = new CopyOnWriteArrayList<>();
    private static KeyPair keys;
    private static Server app;

    @DynamicPropertySource
    static void ours(DynamicPropertyRegistry settings) throws Exception {
        KeyPairGenerator generator = KeyPairGenerator.getInstance("EC");
        generator.initialize(256);
        keys = generator.generateKeyPair();
        Path file = Files.createTempFile("private", ".pem");
        Files.writeString(file, "-----BEGIN PRIVATE KEY-----\n"
                + Base64.getMimeEncoder().encodeToString(keys.getPrivate().getEncoded()) + "\n-----END PRIVATE KEY-----\n");
        file.toFile().deleteOnExit();
        app = ServerBuilder.forPort(0).addService(new CustomerLookupGrpc.CustomerLookupImplBase() { })
                .intercept(new ServerInterceptor() {
                    @Override
                    public <Q, A> ServerCall.Listener<Q> interceptCall(ServerCall<Q, A> call, Metadata headers, ServerCallHandler<Q, A> next) {
                        HEADERS.add(headers.get(Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER)));
                        return next.startCall(call, headers);
                    }
                }).build().start();
        settings.add("notifications.private-key-file", file::toString);
        settings.add("spring.grpc.client.channel.app.target", () -> "static://127.0.0.1:" + app.getPort());
    }

    @AfterAll
    static void stop() {
        app.shutdownNow();
    }

    @Autowired
    Customers customers;

    @Test
    void eachCallCarriesANewTokenThatEndsSoon() throws Exception {
        HEADERS.clear();   // the hello at the start
        for (int i = 0; i < 2; i++) {
            assertThrows(RuntimeException.class, () -> customers.find(7));   // our server has no answer
            Thread.sleep(1_100);
        }
        assertEquals(2, HEADERS.stream().distinct().count());
        assertTrue(HEADERS.getFirst().startsWith("Bearer "));
        SignedJWT token = SignedJWT.parse(HEADERS.getFirst().substring(7));
        assertTrue(token.verify(new ECDSAVerifier((ECPublicKey) keys.getPublic())));
        JWTClaimsSet claims = token.getJWTClaimsSet();
        assertEquals("notifications", claims.getIssuer());
        assertEquals(List.of("mama-put-api"), claims.getAudience());
        long left = claims.getExpirationTime().toInstant().getEpochSecond() - Instant.now().getEpochSecond();
        assertTrue(left > 45 && left <= 60, "seconds left: " + left);
    }
}
