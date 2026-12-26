package com.mamaput.mamaput.grpc;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import com.mamaput.mamaput.admin.UserNotFoundException;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import io.grpc.stub.StreamObserver;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/** Tells notifications how to write to a customer. These are private, so ServiceGate lets only a few programs in. */
@Service
public class CustomersGrpc extends CustomerLookupGrpc.CustomerLookupImplBase {

    private static final Logger LOG = LoggerFactory.getLogger(CustomersGrpc.class);

    private final UsersRepository users;

    public CustomersGrpc(UsersRepository users) {
        this.users = users;
    }

    @Override
    public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
        User user = users.findById(request.getId())
                .orElseThrow(() -> new UserNotFoundException(request.getId()));
        LOG.info("{} read the contact of customer {}", ServiceGate.CALLER.get(), user.id());   // who has seen it, but not what
        answer.onNext(ContactMessage.newBuilder().setName(user.name())
                .setEmail(user.email()).setPhone(user.phone() == null ? "" : user.phone()).build());
        answer.onCompleted();
    }
}
