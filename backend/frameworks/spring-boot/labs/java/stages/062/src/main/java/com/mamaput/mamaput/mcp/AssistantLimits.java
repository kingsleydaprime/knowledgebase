package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.shared.Buckets;
import com.mamaput.mamaput.shared.TokenBucket;
import com.mamaput.mamaput.shared.TokenBuckets;
import com.mamaput.mamaput.shared.TooManyRequestsException;
import java.time.Duration;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** How often assistants may come, and how often they may bother somebody. */
@Component
public class AssistantLimits {

    private static final int REQUESTS = 60;
    private static final int QUESTIONS = 5;

    private final Buckets people;                                // all copies of the app count together
    private final Buckets strangers = new TokenBuckets();        // this one protects this copy
    private final int perAddress;

    public AssistantLimits(Buckets people, @Value("${mama.put.requests-per-address}") int perAddress) {
        this.people = people;
        this.perAddress = perAddress;
    }

    /** A request with a good token. The address doesn't matter: thousands of people may share it. */
    void countRequest(long userId) {
        check(people.take("assistant:" + userId, REQUESTS, Duration.ofMinutes(1)),
                "Your assistant is too fast. Wait a little and try again.");
    }

    /** A request without a token, or with a bad one. All we know is where it comes from. */
    void countStranger(String address) {
        check(strangers.take(address, perAddress, Duration.ofMinutes(15)),
                "You're sending requests too quickly. Wait a little and try again.");
    }

    /** One question on somebody's screen. */
    void countQuestion(long userId) {
        TokenBucket.Take take = people.take("question:" + userId, QUESTIONS, Duration.ofHours(1));
        check(take, "We've asked this person too often. Try again in "
                + Math.ceilDiv(take.retryAfterSeconds(), 60L) + " minutes.");
    }

    private static void check(TokenBucket.Take take, String message) {
        if (!take.allowed()) {
            throw new TooManyRequestsException(message, take.retryAfterSeconds());
        }
    }
}
