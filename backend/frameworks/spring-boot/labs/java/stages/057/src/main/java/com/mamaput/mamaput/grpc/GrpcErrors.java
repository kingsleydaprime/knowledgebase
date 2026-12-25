package com.mamaput.mamaput.grpc;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;
import io.grpc.Metadata;
import io.grpc.Status;
import io.grpc.StatusException;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.grpc.server.advice.GrpcAdvice;
import org.springframework.grpc.server.advice.GrpcExceptionHandler;

/** Our exceptions as gRPC answers. The code is the same one as in REST and GraphQL. */
@GrpcAdvice
public class GrpcErrors {

    static final Metadata.Key<String> CODE = Metadata.Key.of("error-code", Metadata.ASCII_STRING_MARSHALLER);

    private static final Logger LOG = LoggerFactory.getLogger(GrpcErrors.class);

    @GrpcExceptionHandler
    public StatusException ours(ApiException ex) {
        Metadata trailers = new Metadata();
        trailers.put(CODE, ex.code());
        return status(ex.kind()).withDescription(ex.getMessage()).asException(trailers);
    }

    /** Everything else is our mistake. The caller learns nothing about it, and we read it in the log. */
    @GrpcExceptionHandler
    public StatusException other(Exception ex) {
        LOG.error("a gRPC call failed", ex);
        return Status.INTERNAL.withDescription("Something went wrong on our side.").asException();
    }

    private static Status status(ErrorKind kind) {
        return switch (kind) {
            case INVALID -> Status.INVALID_ARGUMENT;
            case UNAUTHENTICATED -> Status.UNAUTHENTICATED;
            case FORBIDDEN -> Status.PERMISSION_DENIED;
            case NOT_FOUND -> Status.NOT_FOUND;
            case CONFLICT -> Status.ABORTED;
            case RULE_BROKEN -> Status.FAILED_PRECONDITION;
            case TOO_LARGE, TOO_MANY_REQUESTS -> Status.RESOURCE_EXHAUSTED;
            case BAD_GATEWAY, BUSY -> Status.UNAVAILABLE;
        };
    }
}
