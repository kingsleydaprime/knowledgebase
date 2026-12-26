package com.mamaput.mamaput.grpc;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.grpc.server.lifecycle.GrpcServerLifecycle;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

@SpringBootTest
class CustomersGrpcTest {

    @DynamicPropertySource
    static void callers(DynamicPropertyRegistry settings) {
        settings.add("mama.put.callers-folder", TestCaller.FOLDER::toString);
    }

    @Autowired
    GrpcServerLifecycle server;

    @Autowired
    UsersRepository users;

    ManagedChannel channel;

    @BeforeEach
    void connect() {
        channel = ManagedChannelBuilder.forAddress("127.0.0.1", server.getPort()).usePlaintext()
                .intercept(TestCaller.as("notifications")).build();
    }

    @AfterEach
    void hangUp() {
        channel.shutdownNow();
    }

    private ContactMessage contactOf(long id) {
        return CustomerLookupGrpc.newBlockingStub(channel).getContact(GetContactRequest.newBuilder().setId(id).build());
    }

    /** The whole answer is compared, so a new field with something private in it can't slip in. */
    @Test
    void nameEmailPhoneAndNothingElse() {
        User bayo = users.create("bayo-grpc@test.example", "Bayo", "a-secret-hash");
        assertEquals(ContactMessage.newBuilder().setName("Bayo").setEmail("bayo-grpc@test.example").build(),
                contactOf(bayo.id()));
        users.updatePhone(bayo.id(), "+2348031234567");
        assertEquals("+2348031234567", contactOf(bayo.id()).getPhone());
    }

    @Test
    void nobodyThere() {
        Status status = assertThrows(StatusRuntimeException.class, () -> contactOf(999_999)).getStatus();
        assertEquals(Status.Code.NOT_FOUND, status.getCode());
    }
}
