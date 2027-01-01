import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.HexFormat;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Plays Okada Riders on your own computer. Start it with: java tools/FakeOkada.java */
public class FakeOkada {

    static final int PORT = Integer.parseInt(System.getenv().getOrDefault("FAKE_OKADA_PORT", "9091"));
    static final String SECRET = System.getenv().getOrDefault("OKADA_WEBHOOK_SECRET", "demo-okada-secret");
    static final String API_KEY = System.getenv().getOrDefault("OKADA_API_KEY", "demo-okada-key");
    static final String MAMA_PUT = System.getenv().getOrDefault("OKADA_NEWS_URL", "http://localhost:8080/webhooks/okada");
    static final Map<String, String> BOOKINGS = new ConcurrentHashMap<>();   // our number, by their reference
    static final AtomicInteger NUMBER = new AtomicInteger();
    static final HttpClient PHONE = HttpClient.newHttpClient();
    static final Set<String> SEEN = ConcurrentHashMap.newKeySet();
    static volatile String mood = "normal";   // or "broken", "slow", "silent", "no-riders"

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.createContext("/hooks/mama-put", FakeOkada::receive);
        server.createContext("/bookings", FakeOkada::book);
        server.createContext("/say/", call -> {   // /say/food.arrived/42:1
            String[] path = call.getRequestURI().getPath().split("/");
            answer(call, 200, "Mama Put said " + tell(path[2], path[3]));
        });
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.createContext("/mood/", call -> {
            String path = call.getRequestURI().getPath();
            mood = path.substring("/mood/".length());
            answer(call, 200, "I'm " + mood + " now");
        });
        server.start();
        System.out.println("Fake Okada Riders listens on http://localhost:" + PORT);
    }

    /** Somebody wants a rider. In a good mood, we find one at once. */
    static void book(HttpExchange call) throws IOException {
        String body = new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        if (!("Bearer " + API_KEY).equals(call.getRequestHeaders().getFirst("Authorization"))) {
            answer(call, 401, "who are you?");
        } else if (call.getRequestMethod().equals("DELETE") && !mood.equals("broken")) {
            String number = call.getRequestURI().getPath().replaceAll(".*/", "");
            answer(call, BOOKINGS.containsValue(number) ? 200 : 404, "no rider for " + number);
        } else if (mood.equals("broken")) {
            answer(call, 500, "broken");
        } else {
            String reference = call.getRequestHeaders().getFirst("Idempotency-Key");
            boolean first = !BOOKINGS.containsKey(reference);
            String number = BOOKINGS.computeIfAbsent(reference, one -> "ok-" + NUMBER.incrementAndGet());
            System.out.println((first ? "a new wish: " : "the same wish again: ") + body);
            call.getResponseHeaders().set("Content-Type", "application/json");
            answer(call, 200, "{\"bookingId\": \"" + number + "\"}");
            if (first && !mood.equals("silent")) {
                tell(mood.equals("no-riders") ? "rider.none" : "rider.found", reference);
            }
        }
    }

    /** Signed, like every good webhook. */
    static int tell(String event, String reference) {
        byte[] body = "{\"event\": \"%s\", \"bookingId\": \"%s\", \"reference\": \"%s\"}"
                .formatted(event, BOOKINGS.get(reference), reference).getBytes(StandardCharsets.UTF_8);
        try {
            long now = Instant.now().getEpochSecond();
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(API_KEY.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            mac.update((now + ".").getBytes(StandardCharsets.UTF_8));
            String signature = "t=" + now + ",v1=" + HexFormat.of().formatHex(mac.doFinal(body));
            return PHONE.send(HttpRequest.newBuilder(URI.create(MAMA_PUT)).header("Content-Type", "application/json")
                    .header("Okada-Signature", signature).POST(HttpRequest.BodyPublishers.ofByteArray(body)).build(),
                    HttpResponse.BodyHandlers.discarding()).statusCode();
        } catch (Exception ex) {
            System.out.println("Mama Put doesn't answer: " + ex);
            return 0;
        }
    }

    static void receive(HttpExchange call) throws IOException {
        byte[] body = call.getRequestBody().readAllBytes();
        String header = call.getRequestHeaders().getFirst("MamaPut-Signature");
        if (mood.equals("slow")) {
            try {
                Thread.sleep(4000);   // Mama Put waits 5 seconds, so this is just in time
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        }
        if (mood.equals("broken")) {
            answer(call, 500, "broken");
        } else if (!isFromMamaPut(body, header)) {
            answer(call, 401, "that's not from Mama Put");
        } else {
            String text = new String(body, StandardCharsets.UTF_8);
            String id = text.replaceAll(".*\"id\":\"([^\"]+)\".*", "$1");
            answer(call, 200, SEEN.add(id) ? "send a rider: " + text : "I know " + id + " already");
        }
    }

    static boolean isFromMamaPut(byte[] body, String header) {
        Matcher parts = Pattern.compile("t=(\\d{1,12}),v1=([0-9a-f]{64})").matcher(header == null ? "" : header);
        if (!parts.matches()) {
            return false;
        }
        long age = Instant.now().getEpochSecond() - Long.parseLong(parts.group(1));
        if (Math.abs(age) > 300) {
            return false;   // over 5 minutes old: maybe somebody recorded it, and plays it again
        }
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            mac.update((parts.group(1) + ".").getBytes(StandardCharsets.UTF_8));
            return MessageDigest.isEqual(mac.doFinal(body), HexFormat.of().parseHex(parts.group(2)));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException(ex);
        }
    }

    static void answer(HttpExchange call, int status, String text) throws IOException {
        System.out.println(status + " " + text);
        byte[] bytes = (text + "\n").getBytes(StandardCharsets.UTF_8);
        call.sendResponseHeaders(status, bytes.length);
        call.getResponseBody().write(bytes);
        call.close();
    }
}
