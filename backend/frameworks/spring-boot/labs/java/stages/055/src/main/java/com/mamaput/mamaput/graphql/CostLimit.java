package com.mamaput.mamaput.graphql;

import graphql.ExecutionResult;
import graphql.execution.AbortExecutionException;
import graphql.execution.instrumentation.InstrumentationContext;
import graphql.execution.instrumentation.InstrumentationState;
import graphql.execution.instrumentation.SimplePerformantInstrumentation;
import graphql.execution.instrumentation.parameters.InstrumentationExecuteOperationParameters;
import graphql.normalized.ExecutableNormalizedField;
import java.util.List;
import org.springframework.stereotype.Component;

/** One request can ask for anything. So we count what a query costs before we start with it. */
@Component
public class CostLimit extends SimplePerformantInstrumentation {

    static final long MOST = 1000;
    static final long A_NEW_ORDER = 100;

    /** GraphQL calls this when it has understood the query, and before the first of our methods runs. */
    @Override
    public InstrumentationContext<ExecutionResult> beginExecuteOperation(
            InstrumentationExecuteOperationParameters parameters, InstrumentationState state) {
        long cost = cost(parameters.getExecutionContext().getNormalizedQueryTree().get().getTopLevelFields());
        if (cost > MOST) {
            throw new AbortExecutionException("This query costs " + cost + ". The most is " + MOST + ".");
        }
        return super.beginExecuteOperation(parameters, state);
    }

    private static long cost(List<ExecutableNormalizedField> fields) {
        return fields.stream().mapToLong(CostLimit::cost).sum();
    }

    private static long cost(ExecutableNormalizedField field) {
        long inside = cost(field.getChildren());
        if (field.getName().equals("placeOrder")) {
            return A_NEW_ORDER + inside;
        }
        if (field.getResolvedArguments().get("limit") instanceof Integer limit) {
            return 1 + MenuGraphQl.atMost50(limit) * inside;   // a list: all of that for each line
        }
        return 1 + inside;
    }
}
