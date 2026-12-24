package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.shared.Envelope;
import org.springframework.core.MethodParameter;
import org.springframework.http.MediaType;
import org.springframework.http.converter.HttpMessageConverter;
import org.springframework.http.server.ServerHttpRequest;
import org.springframework.http.server.ServerHttpResponse;
import org.springframework.http.server.ServletServerHttpRequest;
import org.springframework.http.server.ServletServerHttpResponse;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.servlet.mvc.method.annotation.ResponseBodyAdvice;

/** Says who may keep a copy of the menu, and for how long. Errors don't come through here. */
@RestControllerAdvice(basePackageClasses = MenuController.class)
public class MenuCopies implements ResponseBodyAdvice<Envelope<?>> {

    @Override
    public boolean supports(MethodParameter method, Class<? extends HttpMessageConverter<?>> converter) {
        return method.hasMethodAnnotation(GetMapping.class);
    }

    @Override
    public Envelope<?> beforeBodyWrite(Envelope<?> body, MethodParameter method, MediaType type,
                                       Class<? extends HttpMessageConverter<?>> converter,
                                       ServerHttpRequest request, ServerHttpResponse response) {
        boolean loggedIn = ((ServletServerHttpRequest) request).getServletRequest()
                .getAttribute(AuthenticateFilter.CURRENT_USER) != null;
        var answer = ((ServletServerHttpResponse) response).getServletResponse();
        answer.setHeader("Cache-Control", loggedIn ? "private, no-cache" : "public, max-age=10");
        answer.addHeader("Vary", "Authorization");
        return body;
    }
}
