package com.mamaput.mamaput.chat;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.AuthenticateFilter;
import com.mamaput.mamaput.orders.OrderNotFoundException;
import jakarta.servlet.http.HttpServletRequest;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.http.HttpStatus;
import org.springframework.http.server.ServerHttpRequest;
import org.springframework.http.server.ServerHttpResponse;
import org.springframework.http.server.ServletServerHttpRequest;
import org.springframework.stereotype.Component;
import org.springframework.web.socket.WebSocketHandler;
import org.springframework.web.socket.server.HandshakeInterceptor;

/** Decides who may connect, while it's still an ordinary request. Our gate doesn't look at WebSockets. */
@Component
public class ChatDoor implements HandshakeInterceptor {

    private static final Pattern PATH = Pattern.compile("/orders/(\\d{1,18})/chat");

    private final ChatService chat;

    public ChatDoor(ChatService chat) {
        this.chat = chat;
    }

    @Override
    public boolean beforeHandshake(ServerHttpRequest request, ServerHttpResponse response,
                                   WebSocketHandler handler, Map<String, Object> attributes) {
        HttpServletRequest http = ((ServletServerHttpRequest) request).getServletRequest();
        Object user = http.getAttribute(AuthenticateFilter.CURRENT_USER);   // our login filter put it there
        if (user == null) {
            return refuse(response, HttpStatus.UNAUTHORIZED);
        }
        Matcher path = PATH.matcher(http.getRequestURI());
        String after = http.getParameter("after");
        if (!path.matches() || (after != null && !after.matches("\\d{1,9}"))) {
            return refuse(response, HttpStatus.BAD_REQUEST);
        }
        long orderId = Long.parseLong(path.group(1));
        try {
            chat.check((AuthUser) user, orderId);
        } catch (OrderNotFoundException ex) {
            return refuse(response, HttpStatus.NOT_FOUND);
        }
        attributes.put("user", user);
        attributes.put("orderId", orderId);
        attributes.put("after", after == null ? 0 : Integer.parseInt(after));
        return true;
    }

    private static boolean refuse(ServerHttpResponse response, HttpStatus status) {
        response.setStatusCode(status);
        return false;
    }

    @Override
    public void afterHandshake(ServerHttpRequest request, ServerHttpResponse response,
                               WebSocketHandler handler, Exception exception) {
        // nothing to do
    }
}
