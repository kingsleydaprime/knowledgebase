package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.shared.ApiException;
import graphql.GraphQLError;
import graphql.GraphqlErrorBuilder;
import graphql.schema.DataFetchingEnvironment;
import jakarta.validation.ConstraintViolationException;
import java.util.Map;
import java.util.stream.Collectors;
import org.springframework.graphql.data.method.annotation.GraphQlExceptionHandler;
import org.springframework.validation.BindException;
import org.springframework.web.bind.annotation.ControllerAdvice;

/** The same codes as in our REST answers. Every other mistake says nothing but INTERNAL_ERROR and a number. */
@ControllerAdvice
public class GraphQlErrors {

    @GraphQlExceptionHandler
    public GraphQLError ours(ApiException ex, DataFetchingEnvironment field) {
        return error(field, ex.code(), ex.getMessage());
    }

    @GraphQlExceptionHandler
    public GraphQLError invalid(ConstraintViolationException ex, DataFetchingEnvironment field) {
        return error(field, "invalid-request", ex.getConstraintViolations().stream()
                .map(wrong -> wrong.getPropertyPath().toString().replaceAll(".*\\.", "") + ": " + wrong.getMessage())
                .sorted().collect(Collectors.joining(", ")));
    }

    /** An id that isn't a number, for example. */
    @GraphQlExceptionHandler
    public GraphQLError wrongType(BindException ex, DataFetchingEnvironment field) {
        return error(field, "invalid-request", "An argument of " + field.getField().getName() + " has the wrong type.");
    }

    private static GraphQLError error(DataFetchingEnvironment field, String code, String message) {
        return GraphqlErrorBuilder.newError(field).message("%s", message).extensions(Map.of("code", code)).build();
    }
}
