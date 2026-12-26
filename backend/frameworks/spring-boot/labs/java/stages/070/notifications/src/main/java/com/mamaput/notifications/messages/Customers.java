package com.mamaput.notifications.messages;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc.CustomerLookupBlockingStub;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import io.grpc.Status;
import io.grpc.StatusRuntimeException;
import jakarta.annotation.PostConstruct;
import java.time.Clock;
import java.time.Duration;
import java.util.Optional;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.grpc.client.GrpcChannelFactory;
import org.springframework.stereotype.Component;

/** Asks the app about its customers. */
@Component
public class Customers {

    private static final Logger LOG = LoggerFactory.getLogger(Customers.class);

    private final CustomerLookupBlockingStub app;
    private final AppCalls calls;
    private final Breaker breaker;

    public Customers(GrpcChannelFactory channels, AppCalls calls, Clock clock, @Value("${notifications.breaker-rest}") Duration rest) {
        this.breaker = new Breaker("the app", rest, clock, AppCalls::isIll);
        this.calls = calls;
        this.app = CustomerLookupGrpc.newBlockingStub(channels.createChannel("app"));
    }

    /** The first call makes the connection and warms up both programs. That takes longer than our deadline, so we do it before there's work. */
    @PostConstruct
    void sayHello() {
        try {
            app.withDeadlineAfter(Duration.ofSeconds(5)).getContact(GetContactRequest.newBuilder().setId(0).build());
        } catch (StatusRuntimeException ex) {
            LOG.info("hello to the app: {}", ex.getStatus().getCode());   // NOT_FOUND is fine. If it's away, we start all the same
        }
    }

    /** Empty if there's no such customer any more. If the app doesn't answer, that's an exception. */
    public Optional<Contact> find(long id) {
        try {
            ContactMessage found = breaker.ask(() -> calls.ask(app,   // the breaker is outside: three tries are one failure
                    stub -> stub.getContact(GetContactRequest.newBuilder().setId(id).build())));
            return Optional.of(new Contact(found.getName(), found.getEmail(), found.getPhone()));
        } catch (StatusRuntimeException ex) {
            if (ex.getStatus().getCode() == Status.Code.NOT_FOUND) {
                return Optional.empty();
            }
            throw ex;
        }
    }
}
