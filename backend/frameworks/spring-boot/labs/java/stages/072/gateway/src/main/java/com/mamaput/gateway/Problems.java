package com.mamaput.gateway;

import io.netty.channel.ConnectTimeoutException;
import java.net.ConnectException;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.webflux.error.ErrorWebExceptionHandler;
import org.springframework.core.annotation.Order;
import org.springframework.http.HttpStatus;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.MediaType;
import org.springframework.http.server.reactive.ServerHttpResponse;
import org.springframework.stereotype.Component;
import org.springframework.web.server.ResponseStatusException;
import org.springframework.web.server.ServerWebExchange;
import reactor.core.publisher.Mono;
import tools.jackson.databind.json.JsonMapper;

/** What the gateway itself refuses. It looks like the app's problems, so that a phone needs to know only one kind. */
@Component
@Order(-2)   // before Boot's own
public class Problems implements ErrorWebExceptionHandler {

    private static final Logger LOG = LoggerFactory.getLogger(Problems.class);

    private final JsonMapper json;

    public Problems(JsonMapper json) {
        this.json = json;
    }

    @Override
    public Mono<Void> handle(ServerWebExchange exchange, Throwable error) {
        ServerHttpResponse response = exchange.getResponse();
        if (response.isCommitted()) {
            return Mono.error(error);
        }
        HttpStatusCode status = HttpStatus.INTERNAL_SERVER_ERROR;
        String detail = "something went wrong";
        if (error instanceof ResponseStatusException known) {
            status = known.getStatusCode();
            detail = known.getReason() == null ? status.toString() : known.getReason();
        } else if (error instanceof ConnectException || error instanceof ConnectTimeoutException) {
            status = HttpStatus.SERVICE_UNAVAILABLE;
            detail = "this part of Mama Put is resting, please try again";
        }
        if (status.is5xxServerError()) {
            LOG.warn("{} {}: {}", exchange.getRequest().getMethod(), exchange.getRequest().getPath(), error.toString());
        }
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("title", detail);
        body.put("status", status.value());
        response.setStatusCode(status);
        response.getHeaders().setContentType(MediaType.APPLICATION_PROBLEM_JSON);
        if (status.value() == 429 || status.value() == 503) {
            response.getHeaders().set("Retry-After", "5");
        }
        if (status.value() == 401) {
            response.getHeaders().set("WWW-Authenticate", "Bearer");
        }
        return response.writeWith(Mono.just(response.bufferFactory()
                .wrap(json.writeValueAsString(body).getBytes(StandardCharsets.UTF_8))));
    }
}
