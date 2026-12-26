package com.mamaput.notifications.messages;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc.CustomerLookupBlockingStub;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc.CustomerLookupImplBase;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import io.grpc.Context;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Server;
import io.grpc.ServerBuilder;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import io.grpc.stub.StreamObserver;
import java.io.IOException;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

/** Against a small server that fails as we like. */
class AppCallsTest {

    private final AppCalls calls = new AppCalls(Duration.ofMillis(200));
    private final List<Long> askedAt = new CopyOnWriteArrayList<>();
    private final List<Server> servers = new ArrayList<>();
    private final List<ManagedChannel> channels = new ArrayList<>();

    private CustomerLookupBlockingStub serverThat(CustomerLookupImplBase does) throws IOException {
        Server server = ServerBuilder.forPort(0).addService(does).build().start();
        ManagedChannel channel = ManagedChannelBuilder.forAddress("127.0.0.1", server.getPort()).usePlaintext().build();
        servers.add(server);
        channels.add(channel);
        CustomerLookupBlockingStub stub = CustomerLookupGrpc.newBlockingStub(channel);
        assertThrows(StatusRuntimeException.class, () -> stub.getContact(GetContactRequest.newBuilder().setId(-1).build()));
        return stub;   // the connection is there now, so the times below are only those of our calls
    }

    private CustomerLookupBlockingStub serverThatFails(int times, Status status) throws IOException {
        return serverThat(new CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() < 0) {
                    answer.onError(Status.NOT_FOUND.asException());
                    return;
                }
                askedAt.add(System.nanoTime() / 1_000_000);
                if (askedAt.size() <= times) {
                    answer.onError(status.asException());
                } else {
                    answer.onNext(ContactMessage.newBuilder().setName("Bayo").build());
                    answer.onCompleted();
                }
            }
        });
    }

    private ContactMessage ask(CustomerLookupBlockingStub stub) {
        return calls.ask(stub, app -> app.getContact(GetContactRequest.newBuilder().setId(7).build()));
    }

    @AfterEach
    void stop() {
        channels.forEach(ManagedChannel::shutdownNow);
        servers.forEach(Server::shutdownNow);
    }

    @Test
    void aShortTroubleIsOverAtTheThirdTry() throws IOException {
        assertEquals("Bayo", ask(serverThatFails(2, Status.UNAVAILABLE)).getName());
        assertEquals(3, askedAt.size());
        long first = askedAt.get(1) - askedAt.get(0);
        long second = askedAt.get(2) - askedAt.get(1);
        assertTrue(first >= 24 && first < 200, "50 ms, and up to 25 more or less: " + first);
        assertTrue(second >= 49 && second < 300, "100 ms, and a bit more or less: " + second);
    }

    @Test
    void threeTriesAndNoMore() throws IOException {
        CustomerLookupBlockingStub stub = serverThatFails(100, Status.UNAVAILABLE);
        assertEquals(Status.Code.UNAVAILABLE, assertThrows(StatusRuntimeException.class, () -> ask(stub)).getStatus().getCode());
        assertEquals(3, askedAt.size());
    }

    @ParameterizedTest
    @EnumSource(value = Status.Code.class, names = {"NOT_FOUND", "INVALID_ARGUMENT", "PERMISSION_DENIED", "UNAUTHENTICATED",
        "INTERNAL", "DEADLINE_EXCEEDED"})
    void whatWillNotGetBetterIsAskedOnce(Status.Code code) throws IOException {
        CustomerLookupBlockingStub stub = serverThatFails(100, code.toStatus());
        assertEquals(code, assertThrows(StatusRuntimeException.class, () -> ask(stub)).getStatus().getCode());
        assertEquals(1, askedAt.size());
    }

    @Test
    void weHangUpAtTheDeadlineAndDoNotAskAgain() throws IOException {
        CustomerLookupBlockingStub stub = serverThat(new CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() < 0) {
                    answer.onError(Status.NOT_FOUND.asException());
                }
                askedAt.add(0L);   // and it never says a word
            }
        });
        askedAt.clear();
        long start = System.nanoTime();
        assertEquals(Status.Code.DEADLINE_EXCEEDED, assertThrows(StatusRuntimeException.class, () -> ask(stub)).getStatus().getCode());
        long took = (System.nanoTime() - start) / 1_000_000;
        assertTrue(took >= 190 && took < 450, "took " + took);
        assertEquals(1, askedAt.size());
    }

    /** We ask the app, and the app asks a third program. It wants to give it 5 seconds, but we only gave it 200 ms. */
    @Test
    void theTimeThatIsLeftTravelsOn() throws IOException {
        List<Long> left = new CopyOnWriteArrayList<>();
        CustomerLookupBlockingStub third = serverThat(new CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() < 0) {
                    answer.onError(Status.NOT_FOUND.asException());
                    return;
                }
                left.add(Context.current().getDeadline().timeRemaining(TimeUnit.MILLISECONDS));
                answer.onNext(ContactMessage.newBuilder().setName("Bayo").build());
                answer.onCompleted();
            }
        });
        CustomerLookupBlockingStub app = serverThat(new CustomerLookupImplBase() {
            @Override
            public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
                if (request.getId() < 0) {
                    answer.onError(Status.NOT_FOUND.asException());
                    return;
                }
                answer.onNext(third.withDeadlineAfter(Duration.ofSeconds(5)).getContact(request));
                answer.onCompleted();
            }
        });
        assertEquals("Bayo", ask(app).getName());
        assertTrue(left.getFirst() <= 200, "left: " + left);
    }
}
