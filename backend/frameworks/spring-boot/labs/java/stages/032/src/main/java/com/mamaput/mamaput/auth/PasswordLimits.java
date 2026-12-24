package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.TokenBucket;
import com.mamaput.mamaput.shared.TokenBuckets;
import com.mamaput.mamaput.shared.TooManyRequestsException;
import java.time.Clock;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class PasswordLimits {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final TokenBuckets attempts;
    private final TokenBuckets guesses = new TokenBuckets(5, WINDOW, Clock.systemUTC());

    public PasswordLimits(@Value("${mama.put.passwords-per-address}") int perAddress) {
        this.attempts = new TokenBuckets(perAddress, WINDOW, Clock.systemUTC());
    }

    /** Every login and sign-up counts, because each one makes us hash a password. */
    public void countAttempt(String address) {
        take(attempts.of(address), "Too many logins from your network. Wait a little and try again.");
    }

    /** Call this before checking the password, so guesses that arrive together are all counted. */
    public void countGuess(String email) {
        take(guesses.of(email), "Too many wrong passwords. Wait a little and try again.");
    }

    /** The guess was right, or we never checked it. */
    public void forgetGuess(String email) {
        guesses.of(email).giveBack();
    }

    private static void take(TokenBucket bucket, String message) {
        TokenBucket.Take take = bucket.take();
        if (!take.allowed()) {
            throw new TooManyRequestsException(message, take.retryAfterSeconds());
        }
    }
}
