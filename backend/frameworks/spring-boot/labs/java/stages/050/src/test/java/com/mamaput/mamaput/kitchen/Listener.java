package com.mamaput.mamaput.kitchen;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

/** A screen for tests: it opens a stream and collects the lines that come in. */
class Listener implements AutoCloseable {

    private final BlockingQueue<String> lines = new LinkedBlockingQueue<>();
    private final HttpClient client = HttpClient.newHttpClient();
    final HttpResponse<Stream<String>> response;

    Listener(int port, String path, String authorization) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://localhost:" + port + path))
                .header("Accept", "text/event-stream");
        if (authorization != null) {
            request.header("Authorization", authorization);
        }
        response = client.send(request.build(), HttpResponse.BodyHandlers.ofLines());
        Thread.startVirtualThread(() -> {
            try {
                response.body().forEach(lines::add);
            } catch (RuntimeException ex) {
                // the connection was cut
            }
            lines.add("(the end)");
        });
    }

    /** The next line that says something. "nothing" if none comes within a second. */
    String next() throws InterruptedException {
        long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
        while (true) {
            String line = lines.poll(end - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (line == null) {
                return "nothing";
            }
            if (line.equals("event:ping")) {
                lines.take();   // and what it says
            } else if (!line.isEmpty() && !line.startsWith("retry:")) {
                return line;
            }
        }
    }

    /** The next message: its name and its data. */
    String message() throws InterruptedException {
        String first = next();
        return first.startsWith("event:") ? first.substring(6) + " " + next().substring(5).trim() : first;
    }

    @Override
    public void close() {
        client.shutdownNow();
    }
}
