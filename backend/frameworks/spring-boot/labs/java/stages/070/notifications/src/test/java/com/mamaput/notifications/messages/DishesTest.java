package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.mamaput.mamaput.grpc.menu.v1.DishMessage;
import com.mamaput.mamaput.grpc.menu.v1.GetDishRequest;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Server;
import io.grpc.ServerBuilder;
import io.grpc.Status;
import io.grpc.stub.StreamObserver;
import java.io.IOException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.grpc.client.GrpcChannelFactory;

class DishesTest {

    private final AtomicInteger asked = new AtomicInteger();
    private final Clock clock = mock(Clock.class);
    private volatile String name = "Jollof rice";   // null: the app is in trouble
    private Server app;
    private ManagedChannel channel;
    private Dishes dishes;

    @BeforeEach
    void startTheApp() throws IOException {
        app = ServerBuilder.forPort(0).addService(new MenuLookupGrpc.MenuLookupImplBase() {
            @Override
            public void getDish(GetDishRequest request, StreamObserver<DishMessage> answer) {
                asked.incrementAndGet();
                if (request.getId() == 999) {
                    answer.onError(Status.NOT_FOUND.asException());
                } else if (name == null) {
                    answer.onError(Status.INTERNAL.asException());
                } else {
                    answer.onNext(DishMessage.newBuilder().setId(request.getId()).setName(name).build());
                    answer.onCompleted();
                }
            }
        }).build().start();
        channel = ManagedChannelBuilder.forAddress("127.0.0.1", app.getPort()).usePlaintext().build();
        GrpcChannelFactory channels = mock(GrpcChannelFactory.class);
        when(channels.createChannel(anyString())).thenReturn(channel);
        at("12:00:00");
        dishes = new Dishes(channels, new AppCalls(Duration.ofSeconds(5)), clock, Duration.ofSeconds(15));
    }

    @AfterEach
    void stop() {
        channel.shutdownNow();
        app.shutdownNow();
    }

    private void at(String time) {
        when(clock.instant()).thenReturn(Instant.parse("2026-12-25T" + time + "Z"));
    }

    @Test
    void askedOnceInTenMinutes() {
        assertEquals("Jollof rice", dishes.nameOf(1));
        name = "Party jollof";
        at("12:09:59");
        assertEquals("Jollof rice", dishes.nameOf(1));
        assertEquals(1, asked.get());
        at("12:10:00");
        assertEquals("Party jollof", dishes.nameOf(1));
        assertEquals(2, asked.get());
    }

    @Test
    void anOldNameIsBetterThanNone() {
        dishes.nameOf(1);
        name = null;
        at("13:00:00");
        assertEquals("Jollof rice", dishes.nameOf(1));
        assertEquals("your food", dishes.nameOf(2));
        assertEquals("your food", dishes.nameOf(999));
    }

    @Test
    void afterFiveErrorsItIsLeftInPeace() {
        name = null;
        for (int i = 0; i < 9; i++) {
            assertEquals("your food", dishes.nameOf(2));
        }
        assertEquals(5, asked.get());
        name = "Beans";
        at("12:00:15");
        assertEquals("Beans", dishes.nameOf(2));
    }
}
