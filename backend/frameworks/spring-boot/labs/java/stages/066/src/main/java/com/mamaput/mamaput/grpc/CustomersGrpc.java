package com.mamaput.mamaput.grpc;

import com.mamaput.contracts.customers.v1.ContactMessage;
import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.contracts.customers.v1.GetContactRequest;
import com.mamaput.mamaput.admin.UserNotFoundException;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import io.grpc.stub.StreamObserver;
import org.springframework.stereotype.Service;

/** Tells notifications how to write to a customer. These are private, so nobody else may reach this port. */
@Service
public class CustomersGrpc extends CustomerLookupGrpc.CustomerLookupImplBase {

    private final UsersRepository users;

    public CustomersGrpc(UsersRepository users) {
        this.users = users;
    }

    @Override
    public void getContact(GetContactRequest request, StreamObserver<ContactMessage> answer) {
        User user = users.findById(request.getId())
                .orElseThrow(() -> new UserNotFoundException(request.getId()));
        answer.onNext(ContactMessage.newBuilder().setName(user.name())
                .setEmail(user.email()).setPhone(user.phone() == null ? "" : user.phone()).build());
        answer.onCompleted();
    }
}
