package com.mamaput.mamaput.grpc;

import com.mamaput.contracts.customers.v1.CustomerLookupGrpc;
import com.mamaput.mamaput.grpc.menu.v1.MenuLookupGrpc;
import io.grpc.Context;
import io.grpc.Contexts;
import io.grpc.Metadata;
import io.grpc.ServerCall;
import io.grpc.ServerCallHandler;
import io.grpc.ServerInterceptor;
import io.grpc.Status;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import org.springframework.grpc.server.GlobalServerInterceptor;
import org.springframework.stereotype.Component;

/** Stands in front of all our gRPC methods. Who are you, and may you do this? */
@Component
@GlobalServerInterceptor
public class ServiceGate implements ServerInterceptor {

    /** In a method: who is calling us? */
    public static final Context.Key<String> CALLER = Context.key("caller");

    static final String READ_MENU = "menu:read";
    static final String READ_CONTACT = "customers:read-contact";

    /** What each method needs. A method that isn't here is closed for everybody. */
    static final Map<String, String> NEEDS = Map.of(
            MenuLookupGrpc.getGetDishMethod().getFullMethodName(), READ_MENU,
            MenuLookupGrpc.getGetDishesMethod().getFullMethodName(), READ_MENU,
            MenuLookupGrpc.getWatchPortionsMethod().getFullMethodName(), READ_MENU,
            CustomerLookupGrpc.getGetContactMethod().getFullMethodName(), READ_CONTACT);

    /** What each program may do. We decide this here. A program can't give itself more. */
    private static final Map<String, Set<String>> MAY = Map.of(
            "notifications", Set.of(READ_MENU, READ_CONTACT),
            "kitchen-tv", Set.of(READ_MENU));

    private static final Metadata.Key<String> AUTHORIZATION = Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER);

    private final Callers callers;

    public ServiceGate(Callers callers) {
        this.callers = callers;
    }

    @Override
    public <Q, A> ServerCall.Listener<Q> interceptCall(ServerCall<Q, A> call, Metadata headers, ServerCallHandler<Q, A> next) {
        String header = headers.get(AUTHORIZATION);
        Optional<String> caller = header == null || !header.startsWith("Bearer ")
                ? Optional.empty() : callers.whoSent(header.substring(7));
        if (caller.isEmpty()) {
            return refuse(call, Status.UNAUTHENTICATED.withDescription("we need a good token of a program that we know"));
        }
        String needed = NEEDS.get(call.getMethodDescriptor().getFullMethodName());
        if (needed == null || !MAY.getOrDefault(caller.get(), Set.of()).contains(needed)) {
            return refuse(call, Status.PERMISSION_DENIED.withDescription(caller.get() + " may not do this"));
        }
        return Contexts.interceptCall(Context.current().withValue(CALLER, caller.get()), call, headers, next);
    }

    private static <Q, A> ServerCall.Listener<Q> refuse(ServerCall<Q, A> call, Status status) {
        call.close(status, new Metadata());
        return new ServerCall.Listener<>() { };   // nobody listens to the rest of this call
    }
}
