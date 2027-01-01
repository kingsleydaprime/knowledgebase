package com.mamaput.mamaput.grpc;

import com.mamaput.mamaput.shared.Trail;
import io.grpc.ForwardingServerCall.SimpleForwardingServerCall;
import io.grpc.ForwardingServerCallListener.SimpleForwardingServerCallListener;
import io.grpc.Metadata;
import io.grpc.ServerCall;
import io.grpc.ServerCallHandler;
import io.grpc.ServerInterceptor;
import io.grpc.Status;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.core.annotation.Order;
import org.springframework.grpc.server.GlobalServerInterceptor;
import org.springframework.stereotype.Component;

/** What LogRequestsFilter does for HTTP: one line for each call, with the number that the other program sent us. */
@Component
@GlobalServerInterceptor
@Order(0)   // around the gate, so that we also see who was refused
public class CallLog implements ServerInterceptor {

    private static final Logger LOG = LoggerFactory.getLogger(CallLog.class);
    private static final Metadata.Key<String> REQUEST_ID = Metadata.Key.of("x-request-id", Metadata.ASCII_STRING_MARSHALLER);

    @Override
    public <Q, A> ServerCall.Listener<Q> interceptCall(ServerCall<Q, A> call, Metadata headers, ServerCallHandler<Q, A> next) {
        long started = System.nanoTime();
        String id = Trail.checked(headers.get(REQUEST_ID));
        String method = call.getMethodDescriptor().getFullMethodName();
        ServerCall<Q, A> logged = new SimpleForwardingServerCall<>(call) {
            @Override
            public void close(Status status, Metadata trailers) {
                try (var step = Trail.follow(id)) {
                    LOG.atInfo().addKeyValue("call", method).addKeyValue("result", status.getCode())
                            .addKeyValue("ms", (System.nanoTime() - started) / 1_000_000).log("{} -> {}", method, status.getCode());
                }
                super.close(status, trailers);
            }
        };
        try (var step = Trail.follow(id)) {
            // gRPC calls these one after the other, but maybe on different threads. The method itself runs in onHalfClose.
            return new SimpleForwardingServerCallListener<>(next.startCall(logged, headers)) {
                @Override
                public void onHalfClose() {
                    try (var step = Trail.follow(id)) {
                        super.onHalfClose();
                    }
                }
            };
        }
    }
}
