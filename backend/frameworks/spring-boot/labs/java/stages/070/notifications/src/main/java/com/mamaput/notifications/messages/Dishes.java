package com.mamaput.notifications.messages;

import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc.MenuLookupBlockingStub;
import io.grpc.StatusRuntimeException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.grpc.client.GrpcChannelFactory;
import org.springframework.stereotype.Component;

/** The names of the dishes. They're nice to have, so without the app, a message goes out all the same. */
@Component
public class Dishes {

    static final String NO_NAME = "your food";

    private record Known(String name, Instant until) { }

    private static final Duration GOOD_FOR = Duration.ofMinutes(10);

    private final MenuLookupBlockingStub app;
    private final AppCalls calls;
    private final Clock clock;
    private final Breaker breaker;
    private final Map<Long, Known> known = new ConcurrentHashMap<>();   // a few dozen dishes, so it stays small

    public Dishes(GrpcChannelFactory channels, AppCalls calls, Clock clock, @Value("${notifications.breaker-rest}") Duration rest) {
        this.app = MenuLookupGrpc.newBlockingStub(channels.createChannel("app"));
        this.calls = calls;
        this.clock = clock;
        this.breaker = new Breaker("the app's menu", rest, clock, AppCalls::isIll);
    }

    public String nameOf(long id) {
        Instant now = clock.instant();
        Known old = known.get(id);
        if (old != null && now.isBefore(old.until())) {
            return old.name();
        }
        try {
            String name = breaker.ask(() -> calls.ask(app, stub -> stub.getDish(GetDishRequest.newBuilder().setId(id).build()))).getName();
            known.put(id, new Known(name, now.plus(GOOD_FOR)));
            return name;
        } catch (StatusRuntimeException | Breaker.OpenException ex) {
            return old == null ? NO_NAME : old.name();   // an old name is better than none
        }
    }
}
