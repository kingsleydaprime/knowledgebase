package com.mamaput.notifications.messages;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc.CustomerLookupBlockingStub;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import java.util.Optional;
import java.util.concurrent.TimeUnit;
import org.springframework.grpc.client.GrpcChannelFactory;
import org.springframework.stereotype.Component;

/** Asks the app about its customers. */
@Component
public class Customers {

    private final CustomerLookupBlockingStub app;

    public Customers(GrpcChannelFactory channels) {
        this.app = CustomerLookupGrpc.newBlockingStub(channels.createChannel("app"));
    }

    /** Empty if there's no such customer any more. If the app doesn't answer, that's an exception. */
    public Optional<Contact> find(long id) {
        try {
            ContactMessage found = app.withDeadlineAfter(2, TimeUnit.SECONDS)
                    .getContact(GetContactRequest.newBuilder().setId(id).build());
            return Optional.of(new Contact(found.getName(), found.getEmail(), found.getPhone()));
        } catch (StatusRuntimeException ex) {
            if (ex.getStatus().getCode() == Status.Code.NOT_FOUND) {
                return Optional.empty();
            }
            throw ex;
        }
    }
}
