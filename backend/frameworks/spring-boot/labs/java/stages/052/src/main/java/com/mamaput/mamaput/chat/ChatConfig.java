package com.mamaput.mamaput.chat;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.socket.config.annotation.EnableWebSocket;
import org.springframework.web.socket.config.annotation.WebSocketConfigurer;
import org.springframework.web.socket.config.annotation.WebSocketHandlerRegistry;

@Configuration
@EnableWebSocket
public class ChatConfig implements WebSocketConfigurer {

    private final ChatHandler handler;
    private final ChatDoor door;
    private final String[] websites;

    public ChatConfig(ChatHandler handler, ChatDoor door,
                      @Value("${mama.put.allowed-origins}") String[] websites) {
        this.handler = handler;
        this.door = door;
        this.websites = websites;
    }

    @Override
    public void registerWebSocketHandlers(WebSocketHandlerRegistry registry) {
        registry.addHandler(handler, "/orders/*/chat").addInterceptors(door).setAllowedOrigins(websites);
    }
}
