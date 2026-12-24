package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.TokenBuckets;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.bcrypt.BCryptPasswordEncoder;
import org.springframework.security.crypto.password.PasswordEncoder;

class AuthServiceTest {

    private final PasswordEncoder encoder = new PasswordConfig().passwordEncoder();
    private final AccessTokens accessTokens =
            new AccessTokensConfig().accessTokens("a-test-secret-of-at-least-32-characters");
    private final UsersRepository users = new InMemoryUsersRepository();
    private final AuthService auth =
            new AuthService(users, new InMemoryRefreshTokensRepository(), accessTokens, encoder,
                    new PasswordLimits(60, new TokenBuckets()));

    private TokenPair signUpAda() {
        return auth.signup(new SignupRequest(" Ada@Example.com ", "Ada", "jollof-is-life"));
    }

    private void refused(String code, Runnable work) {
        assertEquals(code, assertThrows(ApiException.class, work::run).code());
    }

    @Test
    void signsUpAndLogsIn() {
        AuthUser ada = accessTokens.verify(signUpAda().accessToken());
        assertEquals(new AuthUser(1, Role.CUSTOMER), ada);
        assertEquals(ada, accessTokens.verify(
                auth.login(new LoginRequest("ADA@example.com", "jollof-is-life")).accessToken()));

        refused("email-taken", this::signUpAda);
        refused("wrong-email-or-password", () -> auth.login(new LoginRequest("ada@example.com", "wrong-password")));
        refused("wrong-email-or-password", () -> auth.login(new LoginRequest("bayo@example.com", "jollof-is-life")));
    }

    @Test
    void aRefreshTokenWorksOnce() {
        String first = signUpAda().refreshToken();
        String second = auth.refresh(first).refreshToken();
        assertNotEquals(first, second);

        refused("refresh-token-reused", () -> auth.refresh(first));
        refused("invalid-refresh-token", () -> auth.refresh(second));   // the theft alarm ended this one too
        refused("invalid-refresh-token", () -> auth.refresh("made-up"));
    }

    @Test
    void loggingOutEndsTheRefreshToken() {
        String token = signUpAda().refreshToken();
        auth.logout(token);
        refused("invalid-refresh-token", () -> auth.refresh(token));
    }

    @Test
    void loggingInUpgradesAnOldHash() {
        users.create("bayo@example.com", "Bayo", "{bcrypt}" + new BCryptPasswordEncoder().encode("amala-forever"));
        auth.login(new LoginRequest("bayo@example.com", "amala-forever"));
        assertTrue(users.findByEmail("bayo@example.com").orElseThrow().passwordHash().startsWith("{argon2}"));
        auth.login(new LoginRequest("bayo@example.com", "amala-forever"));
    }
}
