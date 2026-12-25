package com.mamaput.mamaput.grpc;

import com.mamaput.mamaput.grpc.menu.v1.PortionsMessage;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import io.grpc.Status;
import io.grpc.stub.ServerCallStreamObserver;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.event.ContextClosedEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;

/** Tells our own programs how many plates are left. Each caller has its own thread, and it looks once a second. */
@Component
public class PortionsWatch {

    private static final Logger LOG = LoggerFactory.getLogger(PortionsWatch.class);
    private static final int MOST = 20;

    private final Set<CountDownLatch> watching = ConcurrentHashMap.newKeySet();   // one for each caller
    private final MenuService menu;
    private final Duration pause;
    private volatile boolean stopping;

    public PortionsWatch(MenuService menu, @Value("${mama.put.watch-pause}") Duration pause) {
        this.menu = menu;
        this.pause = pause;
    }

    void start(Set<Long> ids, ServerCallStreamObserver<PortionsMessage> caller) {
        if (watching.size() >= MOST) {
            caller.onError(Status.RESOURCE_EXHAUSTED.withDescription("Too many programs are watching.").asException());
            return;
        }
        CountDownLatch end = new CountDownLatch(1);
        watching.add(end);
        if (stopping) {
            end.countDown();   // it came back too soon
        }
        caller.setOnCancelHandler(end::countDown);   // the caller hung up
        Thread.startVirtualThread(() -> watch(ids, caller, end));
    }

    private void watch(Set<Long> ids, ServerCallStreamObserver<PortionsMessage> caller, CountDownLatch end) {
        Map<Long, Integer> told = new HashMap<>();   // what this caller knows
        try {
            do {
                if (caller.isReady()) {   // if not, it's slow. Then it gets the newest number later
                    for (Dish dish : menu.showAll(ids).values()) {
                        Integer before = told.put(dish.id(), dish.portionsLeft());
                        if (before == null || before != dish.portionsLeft()) {
                            caller.onNext(PortionsMessage.newBuilder()
                                    .setDishId(dish.id()).setPortionsLeft(dish.portionsLeft()).build());
                        }
                    }
                }
            } while (!end.await(pause.toMillis(), TimeUnit.MILLISECONDS));
            if (stopping) {
                caller.onError(Status.UNAVAILABLE.withDescription("We're going away. Come back soon.").asException());
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        } catch (RuntimeException ex) {
            LOG.warn("this caller has to come back", ex);
            caller.onError(Status.UNAVAILABLE.withDescription("Come back soon.").asException());
        } finally {
            watching.remove(end);
        }
    }

    /** The app wants to stop. Without this, it would wait 30 seconds for the callers to hang up. */
    @EventListener(ContextClosedEvent.class)
    public void stop() {
        stopping = true;
        watching.forEach(CountDownLatch::countDown);
    }

    public int count() {
        return watching.size();
    }
}
