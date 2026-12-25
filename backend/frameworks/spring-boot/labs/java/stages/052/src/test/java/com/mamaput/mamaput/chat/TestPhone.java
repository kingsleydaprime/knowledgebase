package com.mamaput.mamaput.chat;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.WebSocket;
import java.net.http.WebSocketHandshakeException;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.CompletionException;
import java.util.concurrent.CompletionStage;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

/** A phone for tests: it connects, writes, and collects what comes in. */
class TestPhone implements AutoCloseable {

    private static final JsonMapper JSON = new JsonMapper();

    private final BlockingQueue<String> heard = new LinkedBlockingQueue<>();
    private final HttpClient client = HttpClient.newHttpClient();
    private final boolean frozen;
    private WebSocket socket;
    int refused;   // the status, if we didn't get in

    TestPhone(int port, String path, String header, String value) {
        this(port, path, header, value, false);
    }

    /** A frozen phone is connected, but it never reads anything. So it never answers a ping either. */
    TestPhone(int port, String path, String header, String value, boolean frozen) {
        this.frozen = frozen;
        try {
            socket = client.newWebSocketBuilder().header(header, value)
                    .buildAsync(URI.create("ws://localhost:" + port + path), new Ear()).join();
        } catch (CompletionException ex) {
            refused = ((WebSocketHandshakeException) ex.getCause()).getResponse().statusCode();
        }
    }

    private class Ear implements WebSocket.Listener {

        private final StringBuilder soFar = new StringBuilder();

        @Override
        public void onOpen(WebSocket webSocket) {
            if (!frozen) {
                webSocket.request(Long.MAX_VALUE);
            }
        }

        @Override
        public CompletionStage<?> onText(WebSocket webSocket, CharSequence data, boolean last) {
            soFar.append(data);
            if (last) {
                heard.add(soFar.toString());
                soFar.setLength(0);
            }
            return null;
        }

        @Override
        public CompletionStage<?> onClose(WebSocket webSocket, int code, String reason) {
            heard.add("closed " + code);
            return null;
        }

        @Override
        public void onError(WebSocket webSocket, Throwable error) {
            heard.add("cut off");
        }
    }

    void raw(String text) {
        socket.sendText(text, true).join();
    }

    void send(String clientId, String text) {
        raw(JSON.writeValueAsString(Map.of("type", "send", "clientId", clientId, "text", text)));
    }

    /** What came in next, or "nothing" after two seconds. */
    String next() throws InterruptedException {
        long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(2);
        while (true) {
            String text = heard.poll(end - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (text == null) {
                return "nothing";
            }
            if (!text.equals("{\"type\":\"ping\"}")) {
                return text;
            }
        }
    }

    /** The next message in short: its number, who wrote it, and the text. */
    String message() throws InterruptedException {
        String text = next();
        if (!text.startsWith("{")) {
            return text;
        }
        JsonNode message = JSON.readTree(text);
        return message.path("number").asInt() + (message.path("mine").asBoolean() ? " me: " : " other: ")
                + message.path("text").asString();
    }

    @Override
    public void close() {
        client.shutdownNow();
    }
}
