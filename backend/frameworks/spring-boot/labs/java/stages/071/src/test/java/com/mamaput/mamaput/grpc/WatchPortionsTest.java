package com.mamaput.mamaput.grpc;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.doAnswer;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import com.mamaput.mamaput.grpc.menu.v1.PortionsMessage;
import com.mamaput.mamaput.grpc.menu.v1.WatchPortionsRequest;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.menu.MenuService;
import io.grpc.Context;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import io.grpc.stub.StreamObserver;
import java.util.List;
import java.util.Set;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.stream.IntStream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.grpc.server.lifecycle.GrpcServerLifecycle;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.annotation.DirtiesContext;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

/** Errors, deadlines and the stream, over a real connection. */
@SpringBootTest(properties = "mama.put.watch-pause=100ms")
@DirtiesContext
class WatchPortionsTest {

    @DynamicPropertySource
    static void callers(DynamicPropertyRegistry settings) {
        settings.add("mama.put.callers-folder", TestCaller.FOLDER::toString);
    }

    @Autowired
    GrpcServerLifecycle server;

    @Autowired
    MenuService service;

    @Autowired
    PortionsWatch watch;

    @MockitoSpyBean
    MenuRepository repository;

    ManagedChannel channel;
    MenuLookupGrpc.MenuLookupBlockingStub menu;

    @BeforeEach
    void connect() {
        channel = ManagedChannelBuilder.forAddress("127.0.0.1", server.getPort()).usePlaintext()
                .intercept(TestCaller.as("notifications")).build();
        menu = MenuLookupGrpc.newBlockingStub(channel);
    }

    @AfterEach
    void hangUp() throws InterruptedException {
        channel.shutdownNow();
        waitForCallers(0);
    }

    private void waitForCallers(int count) throws InterruptedException {
        for (int i = 0; i < 100 && watch.count() != count; i++) {
            Thread.sleep(50);
        }
        assertEquals(count, watch.count());
    }

    /** Somebody who watches, and writes down what comes in. */
    private class Watcher implements StreamObserver<PortionsMessage> {

        final BlockingQueue<String> heard = new LinkedBlockingQueue<>();
        final Context.CancellableContext call = Context.current().withCancellation();

        Watcher(Long... ids) {
            call.run(() -> MenuLookupGrpc.newStub(channel).watchPortions(
                    WatchPortionsRequest.newBuilder().addAllIds(List.of(ids)).build(), this));
        }

        @Override
        public void onNext(PortionsMessage message) {
            heard.add(message.getDishId() + ": " + message.getPortionsLeft());
        }

        @Override
        public void onError(Throwable error) {
            heard.add(Status.fromThrowable(error).getCode().name());
        }

        @Override
        public void onCompleted() {
            heard.add("the end");
        }

        String next() throws InterruptedException {
            return heard.poll(5, TimeUnit.SECONDS);
        }
    }

    private StatusRuntimeException failure() {
        return assertThrows(StatusRuntimeException.class,
                () -> menu.getDish(GetDishRequest.newBuilder().setId(999).build()));
    }

    @Test
    void theCodeComesAlong() {
        StatusRuntimeException missing = failure();
        assertEquals(Status.Code.NOT_FOUND, missing.getStatus().getCode());
        assertEquals("dish-not-found", missing.getTrailers().get(GrpcErrors.CODE));
    }

    @Test
    void ourOwnMistakesStayOurs() {
        doThrow(new IllegalStateException("password of the database: jollof")).when(repository).findById(anyLong());
        StatusRuntimeException broken = failure();
        assertEquals("INTERNAL: Something went wrong on our side.", broken.getMessage());
        assertNull(broken.getTrailers().get(GrpcErrors.CODE));
    }

    @Test
    void nobodyWaitsLongerThanTheDeadline() {
        doAnswer(slow -> {
            Thread.sleep(2000);
            return slow.callRealMethod();
        }).when(repository).findById(anyLong());
        long began = System.nanoTime();
        Status status = assertThrows(StatusRuntimeException.class,
                () -> menu.withDeadlineAfter(300, TimeUnit.MILLISECONDS)
                        .getDish(GetDishRequest.newBuilder().setId(1).build())).getStatus();
        long millis = (System.nanoTime() - began) / 1_000_000;
        assertEquals(Status.Code.DEADLINE_EXCEEDED, status.getCode());
        assertTrue(millis < 1500, "it took " + millis + " ms");
    }

    @Test
    void firstAllAndThenTheChanges() throws Exception {
        Watcher watcher = new Watcher(1L, 2L, 999L);
        assertEquals(List.of("1: 40", "2: 25"), List.of(watcher.next(), watcher.next()).stream().sorted().toList());
        service.restock(2, 5);
        assertEquals("2: 30", watcher.next());
        service.restock(3, 7);   // nobody asked about this one
        Thread.sleep(500);
        assertTrue(watcher.heard.isEmpty());
        service.restock(2, -5);
        assertEquals("2: 25", watcher.next());
        watcher.call.cancel(null);
        waitForCallers(0);
    }

    @Test
    void placesAreCounted() throws Exception {
        List<Watcher> twenty = IntStream.range(0, 20).mapToObj(i -> new Watcher(1L)).toList();
        waitForCallers(20);
        assertEquals("RESOURCE_EXHAUSTED", new Watcher(1L).next());
        for (Watcher watcher : twenty) {
            assertEquals("1: 40", watcher.next());
        }
    }

    @Test
    void whoIsRefusedTakesNoPlace() throws Exception {
        assertEquals("INVALID_ARGUMENT", new Watcher(IntStream.range(0, 101).mapToObj(Long::valueOf)
                .toArray(Long[]::new)).next());
        assertEquals(0, watch.count());
    }

    @Test
    @DirtiesContext
    void whoComesDuringTheStopIsSentAway() throws Exception {
        Watcher before = new Watcher(1L);
        assertEquals("1: 40", before.next());
        watch.stop();
        assertEquals("UNAVAILABLE", before.next());
        Watcher during = new Watcher(1L);
        assertEquals("1: 40", during.next());
        assertEquals("UNAVAILABLE", during.next());
    }

    @Test
    void aBreakIsToldToTheCaller() throws Exception {
        Watcher watcher = new Watcher(1L);
        assertEquals("1: 40", watcher.next());
        doThrow(new IllegalStateException("the database is away")).when(repository).findByIds(Set.of(1L));
        assertEquals("UNAVAILABLE", watcher.next());
    }
}
