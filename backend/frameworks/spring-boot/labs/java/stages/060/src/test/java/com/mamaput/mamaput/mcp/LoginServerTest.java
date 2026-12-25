package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.auth.InvalidTokenException;
import com.nimbusds.jwt.JWTClaimsSet;
import java.net.MalformedURLException;
import java.time.Instant;
import java.util.Date;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class LoginServerTest {

    TestLogin login = new TestLogin();
    LoginServer ours;

    @BeforeEach
    void start() throws MalformedURLException {
        ours = new LoginServer(new McpAddress(TestLogin.US, TestLogin.ISSUER), login.keysUrl());
    }

    @AfterEach
    void stop() {
        login.server.stop(0);
    }

    @Test
    void aGoodToken() {
        assertEquals("bayo", ours.check(login.token("bayo", "orders:read")).getSubject());
        assertEquals("bayo", ours.check(TestLogin.sign(login.key, "JWT", "bayo", "", claims -> { })).getSubject());
        ours.check(login.token("bayo", "", claims -> claims.audience(List.of("something else", TestLogin.US))));
    }

    @Test
    void oneThingIsWrong() {
        Map<String, Consumer<JWTClaimsSet.Builder>> mistakes = Map.of(
                "for another app", claims -> claims.audience("https://jollof-news.example"),
                "for nobody", claims -> claims.audience((String) null),
                "from another login server", claims -> claims.issuer("https://login.example"),
                "too old", claims -> claims.expirationTime(Date.from(Instant.now().minusSeconds(120))),
                "good for ever", claims -> claims.expirationTime(null),
                "nobody's", claims -> claims.subject(null));
        mistakes.forEach((what, mistake) -> assertThrows(InvalidTokenException.class,
                () -> ours.check(login.token("bayo", "orders:read", mistake)), what));
    }

    @Test
    void signedBySomebodyElse() {
        String sameName = TestLogin.sign(TestLogin.newKey("first"), "at+jwt", "bayo", "", claims -> { });
        assertThrows(InvalidTokenException.class, () -> ours.check(sameName));
        assertThrows(InvalidTokenException.class, () -> ours.check("jollof"));
    }

    @Test
    void theLoginServerIsDown() {
        login.server.stop(0);
        assertThrows(LoginServerDownException.class, () -> ours.check(login.token("bayo", "")));
    }

    /** Anybody can send us tokens with keys that don't exist. The login server mustn't suffer for that. */
    @Test
    void strangeKeysDontMakeUsAskAgainAndAgain() {
        for (int i = 0; i < 50; i++) {
            String strange = TestLogin.sign(TestLogin.newKey("key-" + i), "at+jwt", "bayo", "", claims -> { });
            assertThrows(RuntimeException.class, () -> ours.check(strange));
        }
        assertTrue(login.asked.get() <= 3, () -> "asked " + login.asked);
        assertEquals("bayo", ours.check(login.token("bayo", "")).getSubject());
    }
}
