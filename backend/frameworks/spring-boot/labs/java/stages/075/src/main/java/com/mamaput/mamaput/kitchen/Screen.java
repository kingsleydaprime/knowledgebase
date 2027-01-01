package com.mamaput.mamaput.kitchen;

import java.io.IOException;
import java.time.Duration;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.function.LongFunction;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** One open screen. It has its own thread, so a slow screen makes nobody else wait. */
class Screen {

    private static final Logger LOG = LoggerFactory.getLogger(Screen.class);
    private static final long EVERYTHING = 0;   // no order has this number

    private final BlockingQueue<Long> news = new ArrayBlockingQueue<>(100);
    private final long ownerId;
    private final long onlyOrder;   // 0 is the kitchen, which sees all
    private final SseEmitter emitter;
    private final Duration ping;
    private final Supplier<Object> allOrders;
    private final LongFunction<Object> oneOrder;
    private volatile boolean open = true;

    Screen(long ownerId, long onlyOrder, SseEmitter emitter, Duration ping,
           Supplier<Object> allOrders, LongFunction<Object> oneOrder) {
        this.ownerId = ownerId;
        this.onlyOrder = onlyOrder;
        this.emitter = emitter;
        this.ping = ping;
        this.allOrders = allOrders;
        this.oneOrder = oneOrder;
        startOver();
    }

    long ownerId() {
        return ownerId;
    }

    long onlyOrder() {
        return onlyOrder;
    }

    boolean isKitchen() {
        return onlyOrder == 0;
    }

    /** Never waits. If this screen is far behind, it gets the whole list again instead. */
    synchronized void tell(long orderId) {
        if (!news.offer(orderId)) {
            startOver();
        }
    }

    synchronized void startOver() {
        news.clear();
        news.add(EVERYTHING);
    }

    void close() {
        open = false;
        startOver();   // wakes the thread up, so that it can stop
    }

    /** Runs as long as the screen is there. */
    void run() {
        try {
            while (true) {
                Long orderId = news.poll(ping.toMillis(), TimeUnit.MILLISECONDS);
                if (!open) {
                    emitter.complete();
                    return;
                }
                emitter.send(messageAbout(orderId));
            }
        } catch (IOException ex) {
            LOG.debug("a screen is gone: {}", ex.getMessage());   // Tomcat cleans up the connection
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        } catch (RuntimeException ex) {
            LOG.warn("this screen has to come back", ex);
            emitter.complete();
        }
    }

    private SseEmitter.SseEventBuilder messageAbout(Long orderId) {
        if (orderId == null) {
            return SseEmitter.event().name("ping").data("still here");   // nothing new
        }
        if (orderId == EVERYTHING) {
            return SseEmitter.event().name("all-orders").reconnectTime(3000)
                    .data(allOrders.get(), MediaType.APPLICATION_JSON);
        }
        return SseEmitter.event().name("order").data(oneOrder.apply(orderId), MediaType.APPLICATION_JSON);
    }
}
