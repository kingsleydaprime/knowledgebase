package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertInstanceOf;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class PasswordConfigTest {

    private final PasswordEncoder encoder = new PasswordConfig().passwordEncoder();

    @Test
    void storesASlowSaltedHash() {
        assertInstanceOf(LimitedPasswordEncoder.class, encoder);
        String stored = encoder.encode("jollof-is-life");

        assertTrue(stored.startsWith("{argon2}$argon2id$v=19$m=65536,t=3,p=4$"));
        assertNotEquals(stored, encoder.encode("jollof-is-life"));
        assertTrue(encoder.matches("jollof-is-life", stored));
        assertFalse(encoder.matches("jollof-is-lyf", stored));
        assertFalse(encoder.upgradeEncoding(stored));
    }
}
