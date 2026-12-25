package com.mamaput.mamaput.graphql;

import com.mamaput.mamaput.auth.AuthenticateFilter;
import java.util.Map;
import org.springframework.graphql.server.WebGraphQlInterceptor;
import org.springframework.graphql.server.WebGraphQlRequest;
import org.springframework.graphql.server.WebGraphQlResponse;
import org.springframework.stereotype.Component;
import reactor.core.publisher.Mono;

/** Our login filter knows who is asking. This passes it on to the methods that answer a query. */
@Component
public class CurrentUserInterceptor implements WebGraphQlInterceptor {

    @Override
    public Mono<WebGraphQlResponse> intercept(WebGraphQlRequest request, Chain chain) {
        Object user = request.getAttributes().get(AuthenticateFilter.CURRENT_USER);
        if (user != null) {
            request.configureExecutionInput((input, builder) ->
                    builder.graphQLContext(Map.of("currentUser", user)).build());
        }
        return chain.next(request);
    }
}
