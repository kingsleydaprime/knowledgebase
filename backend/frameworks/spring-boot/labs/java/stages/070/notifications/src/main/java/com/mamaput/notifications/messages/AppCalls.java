package com.mamaput.notifications.messages;

import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import io.grpc.stub.AbstractStub;
import java.time.Duration;
import java.util.function.Function;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.retry.RetryPolicy;
import org.springframework.core.retry.RetryTemplate;
import org.springframework.stereotype.Component;

/** Each call to the app goes through here, so none of them can wait for ever. Only for calls that change nothing. */
@Component
public class AppCalls {

    private final Duration deadline;
    private final RetryTemplate retry = new RetryTemplate(RetryPolicy.builder()
            .maxRetries(2).delay(Duration.ofMillis(50)).multiplier(2).jitter(Duration.ofMillis(25))
            .predicate(AppCalls::maySoonBeOver).build());

    public AppCalls(@Value("${notifications.app-deadline}") Duration deadline) {
        this.deadline = deadline;
    }

    /** Like ask(stub, app -> app.getContact(request)). Each try gets a new deadline. */
    public <S extends AbstractStub<S>, A> A ask(S stub, Function<S, A> question) {
        return retry.invoke(() -> question.apply(stub.withDeadlineAfter(deadline)));
    }

    /** For the breaker: the app is in trouble. NOT_FOUND and the like come from an app that's well. */
    static boolean isIll(RuntimeException ex) {
        return !(ex instanceof StatusRuntimeException status) || switch (status.getStatus().getCode()) {
            case UNAVAILABLE, DEADLINE_EXCEEDED, INTERNAL, UNKNOWN, RESOURCE_EXHAUSTED -> true;
            default -> false;
        };
    }

    /** Not DEADLINE_EXCEEDED: it's slow, and more calls would make it slower. */
    private static boolean maySoonBeOver(Throwable ex) {
        return ex instanceof StatusRuntimeException status && status.getStatus().getCode() == Status.Code.UNAVAILABLE;
    }
}
