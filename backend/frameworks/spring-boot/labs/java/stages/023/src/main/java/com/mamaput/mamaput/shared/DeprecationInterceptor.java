package com.mamaput.mamaput.shared;

import tools.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class DeprecationInterceptor implements HandlerInterceptor {

    private static final Instant DEPRECATED_AT = Instant.parse("2026-12-01T00:00:00Z");
    private static final String GUIDE = "https://mamaput.example/docs/moving-to-v2";

    // The day needs two digits. Java's own RFC_1123_DATE_TIME writes "Tue, 1 Jun 2027".
    private static final DateTimeFormatter SUNSET_FORMAT =
            DateTimeFormatter.ofPattern("EEE, dd MMM yyyy HH:mm:ss 'GMT'", Locale.ENGLISH)
                    .withZone(ZoneOffset.UTC);

    private final ObjectMapper objectMapper;
    private final Instant sunsetAt;

    public DeprecationInterceptor(ObjectMapper objectMapper,
                                  @Value("${mamaput.v1.sunset}") Instant sunsetAt) {
        this.objectMapper = objectMapper;
        this.sunsetAt = sunsetAt;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {
        if (!Instant.now().isBefore(sunsetAt)) {
            Object id = request.getAttribute("requestId");
            Problem body = new Problem(
                    "https://mamaput.example/problems/version-retired",
                    "Version retired",
                    HttpStatus.GONE.value(),
                    "This API version has been switched off. See " + GUIDE,
                    "version-retired",
                    id == null ? null : id.toString(),
                    null);
            response.setStatus(HttpStatus.GONE.value());
            response.setContentType("application/problem+json");
            objectMapper.writeValue(response.getOutputStream(), body);
            return false;
        }
        response.setHeader("Deprecation", "@" + DEPRECATED_AT.getEpochSecond());
        response.setHeader("Sunset", SUNSET_FORMAT.format(sunsetAt));
        response.setHeader("Link", "<" + GUIDE + ">; rel=\"deprecation\"");
        System.out.println("deprecated-version-used v1 " + request.getRequestURI());
        return true;
    }
}
