package com.mamaput.mamaput.auth;

import java.time.Instant;
import java.util.List;
import java.util.Optional;
import org.springframework.security.oauth2.jose.jws.SignatureAlgorithm;
import org.springframework.security.oauth2.jwt.JwsHeader;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtClaimsSet;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtEncoder;
import org.springframework.security.oauth2.jwt.JwtEncoderParameters;
import org.springframework.security.oauth2.jwt.JwtException;

public class AccessTokens {

    public static final String ISSUER = "mama-put-api";
    public static final String AUDIENCE = "mama-put-app";
    public static final int ACCESS_TOKEN_SECONDS = 900;

    private final JwtEncoder encoder;
    private final JwtDecoder decoder;
    private final Optional<JwtDecoder> oldDecoder;

    public AccessTokens(JwtEncoder encoder, JwtDecoder decoder, Optional<JwtDecoder> oldDecoder) {
        this.encoder = encoder;
        this.decoder = decoder;
        this.oldDecoder = oldDecoder;
    }

    public String sign(AuthUser user) {
        Instant now = Instant.now();
        JwtClaimsSet claims = JwtClaimsSet.builder()
                .issuer(ISSUER)
                .audience(List.of(AUDIENCE))
                .subject(Long.toString(user.id()))
                .claim("role", user.role().wire())
                .issuedAt(now)
                .expiresAt(now.plusSeconds(ACCESS_TOKEN_SECONDS))
                .build();
        JwsHeader header = JwsHeader.with(SignatureAlgorithm.ES256).build();
        return encoder.encode(JwtEncoderParameters.from(header, claims)).getTokenValue();
    }

    public AuthUser verify(String token) {
        try {
            Jwt jwt = decode(token);   // checks the algorithm, the signature and the expiry
            // Not jwt.getIssuer(): that one only accepts a web address, and ours is a plain name.
            if (!ISSUER.equals(jwt.getClaimAsString("iss")) || !jwt.getAudience().contains(AUDIENCE)) {
                throw new InvalidTokenException();
            }
            return new AuthUser(Long.parseLong(jwt.getSubject()), Role.of(jwt.getClaimAsString("role")));
        } catch (JwtException | IllegalArgumentException | NullPointerException ex) {
            throw new InvalidTokenException();   // refused, or a claim is missing or has the wrong shape
        }
    }

    private Jwt decode(String token) {
        try {
            return decoder.decode(token);
        } catch (JwtException ex) {
            return oldDecoder.orElseThrow(() -> ex).decode(token);   // maybe it's from before we changed to a key pair
        }
    }
}
