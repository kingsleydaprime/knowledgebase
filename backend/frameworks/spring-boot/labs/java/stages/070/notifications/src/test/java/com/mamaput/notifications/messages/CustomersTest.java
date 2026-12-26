package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Server;
import io.grpc.ServerBuilder;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import io.grpc.stub.StreamObserver;
import java.io.IOException;
import java.time.Clock;
import java.time.Duration;
import java.util.Optional;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.grpc.client.GrpcChannelFactory;

/** A small server plays the app, over a real connection. */
class CustomersTest {

    private volatile boolean saidHello;
    private Server app;
    private ManagedChannel channel;
    private Customers customers;

    @BeforeEach
    void startTheApp() throws IOException {
        app = ServerBuilder.forPort(0).addService(new CustomerLookupGrpc.CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() == 7) {
                    answer.onNext(ContactMessage.newBuilder().setName("Bayo").setEmail("bayo@test.example")
                            .setPhone("+2348031234567").build());
                    answer.onCompleted();
                } else if (request.getId() == 8) {
                    answer.onError(Status.NOT_FOUND.asException());
                } else if (request.getId() == 0) {
                    pause(600);   // like a program that has just started
                    saidHello = true;
                    answer.onError(Status.NOT_FOUND.asException());
                }   // for all others it never answers
            }
        }).build().start();
        channel = ManagedChannelBuilder.forAddress("127.0.0.1", app.getPort()).usePlaintext().build();
        assertThrows(StatusRuntimeException.class, () -> CustomerLookupGrpc.newBlockingStub(channel)
                .getContact(GetContactRequest.newBuilder().setId(8).build()));   // the first call connects, and that takes longer
        GrpcChannelFactory channels = mock(GrpcChannelFactory.class);
        when(channels.createChannel(anyString())).thenReturn(channel);
        customers = new Customers(channels, new AppCalls(Duration.ofMillis(200)), Clock.systemUTC(), Duration.ofSeconds(15));
    }

    private static void pause(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException ex) {
            throw new AssertionError(ex);
        }
    }

    @AfterEach
    void stop() {
        channel.shutdownNow();
        app.shutdownNow();
    }

    @Test
    void foundAndGone() {
        assertEquals(Optional.of(new Contact("Bayo", "bayo@test.example", "+2348031234567")), customers.find(7));
        assertEquals(Optional.empty(), customers.find(8));
    }

    @Test
    void weDontWaitForEver() {
        assertTimeoutPreemptively(Duration.ofSeconds(2),
                () -> assertThrows(StatusRuntimeException.class, () -> customers.find(9)));
    }

    @Test
    void afterFiveInARowWeDoNotAsk() {
        for (int i = 0; i < 20; i++) {
            assertEquals(Optional.empty(), customers.find(8));   // that's an answer
        }
        for (int i = 0; i < 5; i++) {
            assertThrows(StatusRuntimeException.class, () -> customers.find(9));
        }
        assertThrows(Breaker.OpenException.class, () -> customers.find(7));
    }

    @Test
    void awayIsNotTheSameAsGone() {
        app.shutdownNow();
        assertThrows(StatusRuntimeException.class, () -> customers.find(7));
    }

    @Test
    void theHelloMayTakeLongerThanOtherCalls() {
        customers.sayHello();
        assertTrue(saidHello);
    }

    @Test
    void weStartEvenIfTheAppIsAway() {
        app.shutdownNow();
        assertDoesNotThrow(() -> customers.sayHello());
    }

    @Test
    void threeTriesAreOneFailure() {
        app.shutdownNow();
        for (int i = 0; i < 5; i++) {
            assertThrows(StatusRuntimeException.class, () -> customers.find(7));   // the app is away, so each one is asked three times
        }
        assertThrows(Breaker.OpenException.class, () -> customers.find(7));
    }
}
