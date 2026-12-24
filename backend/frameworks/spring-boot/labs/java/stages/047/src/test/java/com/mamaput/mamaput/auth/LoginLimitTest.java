package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.TokenBuckets;
import java.util.List;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.security.crypto.password.PasswordEncoder;

class LoginLimitTest {

    private final AtomicInteger checked = new AtomicInteger();

    /** Counts the checks. It takes a moment for each one, like the real encoder. */
    private final PasswordEncoder encoder = new PasswordEncoder() {
        @Override
        public String encode(CharSequence password) {
            return "hash of " + password;
        }

        @Override
        public boolean matches(CharSequence password, String stored) {
            checked.incrementAndGet();
            try {
                Thread.sleep(50);
            } catch (InterruptedException ex) {
                throw new IllegalStateException(ex);
            }
            if (password.equals("busy")) {
                throw new LoginBusyException();
            }
            return stored.equals("hash of " + password);
        }
    };

    private final UsersRepository users = new InMemoryUsersRepository();
    private final AuthService auth = new AuthService(users, new InMemoryRefreshTokensRepository(),
            new AccessTokensConfig().accessTokens("a-test-secret-of-at-least-32-characters"), encoder,
            new PasswordLimits(60, new TokenBuckets()));

    private String loginCode(String password) {
        try {
            auth.login(new LoginRequest("ada@example.com", password));
            return "ok";
        } catch (ApiException ex) {
            return ex.code();
        }
    }

    @Test
    void twentyWrongPasswordsAtOnceCheckOnlyFive() {
        ConcurrentLinkedQueue<String> answers = new ConcurrentLinkedQueue<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                threads.submit(() -> answers.add(loginCode("wrong-password")));
            }
        }
        assertEquals(5, checked.get());
        assertEquals(15, answers.stream().filter("too-many-requests"::equals).count());
    }

    @Test
    void rightPasswordsAndBusyAnswersAreNotCounted() {
        users.create("ada@example.com", "Ada", "hash of jollof-is-life");
        for (int i = 0; i < 6; i++) {
            assertEquals("ok", loginCode("jollof-is-life"));
            assertEquals("login-busy", loginCode("busy"));
        }
        for (String expected : List.of("wrong-email-or-password", "wrong-email-or-password", "wrong-email-or-password",
                "wrong-email-or-password", "wrong-email-or-password", "too-many-requests")) {
            assertEquals(expected, loginCode("wrong-password"));
        }
        assertEquals("too-many-requests", loginCode("jollof-is-life"));   // now even the right one must wait
    }
}
