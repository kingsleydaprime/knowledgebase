package com.mamaput.mamaput.grpc;

import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.ECDSASigner;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import io.grpc.ClientInterceptor;
import io.grpc.Metadata;
import io.grpc.stub.MetadataUtils;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.GeneralSecurityException;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.interfaces.ECPrivateKey;
import java.security.spec.ECGenParameterSpec;
import java.time.Instant;
import java.util.Base64;
import java.util.Date;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;

/** Plays the programs that call us, each with a key of its own. */
class TestCaller {

    static final Path FOLDER;

    private static final Map<String, KeyPair> KEYS = new HashMap<>();

    static {
        try {
            FOLDER = Files.createTempDirectory("callers");
            FOLDER.toFile().deleteOnExit();
            for (String file : new String[] {"notifications", "notifications.2", "kitchen-tv", "newcomer"}) {
                KeyPairGenerator generator = KeyPairGenerator.getInstance("EC");
                generator.initialize(new ECGenParameterSpec("secp256r1"));
                KEYS.put(file, generator.generateKeyPair());
                Path pem = FOLDER.resolve(file + ".pem");
                Files.writeString(pem, "-----BEGIN PUBLIC KEY-----\n"
                        + Base64.getMimeEncoder().encodeToString(KEYS.get(file).getPublic().getEncoded()) + "\n-----END PUBLIC KEY-----\n");
                pem.toFile().deleteOnExit();
            }
        } catch (IOException | GeneralSecurityException ex) {
            throw new IllegalStateException(ex);
        }
    }

    /** A good token of this program, signed with the key in this file, with something changed. */
    static String token(String name, String keyFile, Consumer<JWTClaimsSet.Builder> change) {
        JWTClaimsSet.Builder claims = new JWTClaimsSet.Builder().issuer(name).audience(Callers.US)
                .expirationTime(Date.from(Instant.now().plusSeconds(60)));
        change.accept(claims);
        SignedJWT token = new SignedJWT(new JWSHeader(JWSAlgorithm.ES256), claims.build());
        try {
            token.sign(new ECDSASigner((ECPrivateKey) KEYS.get(keyFile).getPrivate()));
        } catch (JOSEException ex) {
            throw new IllegalStateException(ex);
        }
        return token.serialize();
    }

    static ClientInterceptor with(String header) {
        Metadata headers = new Metadata();
        headers.put(Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER), header);
        return MetadataUtils.newAttachHeadersInterceptor(headers);
    }

    static ClientInterceptor as(String name) {
        return with("Bearer " + token(name, name, claims -> { }));
    }
}
