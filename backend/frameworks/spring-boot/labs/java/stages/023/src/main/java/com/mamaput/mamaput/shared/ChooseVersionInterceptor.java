package com.mamaput.mamaput.shared;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class ChooseVersionInterceptor implements HandlerInterceptor {

    private static final List<String> SUPPORTED = List.of("1", "2");
    private static final Pattern MEDIA =
            Pattern.compile("application/vnd\\.mamaput\\.v(\\d+)\\+json");

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) {
        String fromHeader = request.getHeader("Api-Version");
        String accept = request.getHeader("Accept");
        Matcher match = accept == null ? null : MEDIA.matcher(accept);
        String fromAccept = match != null && match.find() ? match.group(1) : null;
        String fromQuery = request.getParameter("api-version");
        String asked = fromHeader != null ? fromHeader
                : fromAccept != null ? fromAccept
                : fromQuery != null ? fromQuery : "1";

        if (!SUPPORTED.contains(asked)) {
            throw new UnsupportedVersionException(asked);
        }
        request.setAttribute("apiVersion", asked);
        response.addHeader("Vary", "Api-Version");
        response.addHeader("Vary", "Accept");
        return true;
    }
}
