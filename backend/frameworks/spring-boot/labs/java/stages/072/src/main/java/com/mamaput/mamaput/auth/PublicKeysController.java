package com.mamaput.mamaput.auth;

import com.nimbusds.jose.jwk.ECKey;
import com.nimbusds.jose.jwk.JWKSet;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.time.Duration;
import java.util.Map;
import org.springframework.http.CacheControl;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** With this key, everybody can check a token of ours, and nobody can make one. */
@Tag(name = "Auth")
@RestController
public class PublicKeysController {

    private final Map<String, Object> keys;

    public PublicKeysController(ECKey usersKey) {
        this.keys = new JWKSet(usersKey).toJSONObject();   // only the public half: that's what this method does
    }

    @GetMapping("/.well-known/jwks.json")
    public ResponseEntity<Map<String, Object>> keys() {
        return ResponseEntity.ok().cacheControl(CacheControl.maxAge(Duration.ofMinutes(5)).cachePublic()).body(keys);
    }
}
