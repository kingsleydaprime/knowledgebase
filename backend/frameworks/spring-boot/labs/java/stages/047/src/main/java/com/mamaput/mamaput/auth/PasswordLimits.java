package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.TokenBucket;
import com.mamaput.mamaput.shared.Buckets;
import com.mamaput.mamaput.shared.TooManyRequestsException;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class PasswordLimits {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private static final int GUESSES = 5;

    private final int perAddress;
    private final Buckets buckets;

    public PasswordLimits(@Value("${mama.put.passwords-per-address}") int perAddress, Buckets buckets) {
        this.perAddress = perAddress;
        this.buckets = buckets;
    }

    /** Every login and sign-up counts, because each one makes us hash a password. */
    public void countAttempt(String address) {
        take("address:" + address, perAddress, "Too many logins from your network. Wait a little and try again.");
    }

    /** Call this before checking the password, so guesses that arrive together are all counted. */
    public void countGuess(String email) {
        take("guess:" + email, GUESSES, "Too many wrong passwords. Wait a little and try again.");
    }

    /** The guess was right, or we never checked it. */
    public void forgetGuess(String email) {
        buckets.giveBack("guess:" + email, GUESSES, WINDOW);
    }

    private void take(String key, int capacity, String message) {
        TokenBucket.Take take = buckets.take(key, capacity, WINDOW);
        if (!take.allowed()) {
            throw new TooManyRequestsException(message, take.retryAfterSeconds());
        }
    }
}
