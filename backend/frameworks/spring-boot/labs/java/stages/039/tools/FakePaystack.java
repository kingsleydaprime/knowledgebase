import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.HexFormat;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** A toy Paystack for your own computer. No money, no internet. Start it with: java tools/FakePaystack.java */
public class FakePaystack {

    record Sale(String email, int amount, String status) {
    }

    static final int PORT = Integer.parseInt(setting("FAKE_PAYSTACK_PORT", "9090"));
    static final String SECRET = setting("PAYSTACK_SECRET_KEY", "demo-paystack-secret");
    static final String SHOP = setting("SHOP_WEBHOOK_URL", "http://localhost:8080/webhooks/paystack");
    static final Map<String, Sale> SALES = new ConcurrentHashMap<>();
    static volatile String mood = "normal";   // or "slow", "broken", "silent" (no webhooks)

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.createContext("/transaction/initialize", FakePaystack::initialize);
        server.createContext("/transaction/verify/", FakePaystack::verify);
        server.createContext("/pay/", FakePaystack::pay);
        server.createContext("/mood/", call -> {
            mood = lastPart(call);
            answer(call, 200, "text/plain", "I'm " + mood + " now\n");
        });
        server.start();
        System.out.println("Fake Paystack listens on http://localhost:" + PORT);
    }

    static void initialize(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        String body = new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        String reference = field(body, "reference");
        Sale sale = new Sale(field(body, "email"), Integer.parseInt(field(body, "amount")), "abandoned");
        if (SALES.putIfAbsent(reference, sale) != null) {
            answer(call, 400, "application/json", "{\"status\":false,\"message\":\"Duplicate Transaction Reference\"}");
            return;
        }
        answer(call, 200, "application/json", """
                {"status":true,"message":"Authorization URL created","data":{
                "authorization_url":"http://localhost:%d/pay/%s","reference":"%s"}}""".formatted(PORT, reference, reference));
    }

    static void verify(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        String reference = lastPart(call);
        Sale sale = SALES.get(reference);
        if (sale == null) {
            answer(call, 404, "application/json", "{\"status\":false,\"message\":\"Transaction reference not found\"}");
            return;
        }
        answer(call, 200, "application/json", "{\"status\":true,\"data\":" + json(reference, sale) + "}");
    }

    static String json(String reference, Sale sale) {
        return "{\"reference\":\"%s\",\"status\":\"%s\",\"amount\":%d,\"currency\":\"NGN\"}"
                .formatted(reference, sale.status(), sale.amount());
    }

    /** Tells the shop about it, signed with the key we share. The real Paystack tries again if this fails. */
    static void sendWebhook(String reference) {
        String body = "{\"event\":\"charge.success\",\"data\":" + json(reference, SALES.get(reference)) + "}";
        try {
            Mac mac = Mac.getInstance("HmacSHA512");
            mac.init(new SecretKeySpec(SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA512"));
            String signature = HexFormat.of().formatHex(mac.doFinal(body.getBytes(StandardCharsets.UTF_8)));
            HttpRequest request = HttpRequest.newBuilder(URI.create(SHOP))
                    .header("Content-Type", "application/json")
                    .header("x-paystack-signature", signature)
                    .POST(HttpRequest.BodyPublishers.ofString(body)).build();
            int status = HttpClient.newHttpClient().send(request, HttpResponse.BodyHandlers.discarding()).statusCode();
            System.out.println("webhook for " + reference + " -> the shop said " + status);
        } catch (Exception ex) {
            System.out.println("webhook for " + reference + " -> the shop didn't answer");
        }
    }

    /** GET shows the page. POST is the customer pressing a button: ?card=good or ?card=bad. */
    static void pay(HttpExchange call) throws IOException {
        String reference = lastPart(call);
        Sale sale = SALES.get(reference);
        if (sale == null) {
            answer(call, 404, "text/plain", "I don't know this payment\n");
            return;
        }
        if (call.getRequestMethod().equals("POST")) {
            boolean good = "card=good".equals(call.getRequestURI().getQuery());
            SALES.put(reference, new Sale(sale.email(), sale.amount(), good ? "success" : "failed"));
            if (good && !mood.equals("silent")) {
                sendWebhook(reference);
            }
            answer(call, 200, "text/html", "<h1>Card " + (good ? "accepted" : "declined") + "</h1>\n");
            return;
        }
        answer(call, 200, "text/html", """
                <h1>Fake Paystack: no real money</h1>
                <p>%s pays %.2f naira</p>
                <form method="post" action="?card=good"><button>Pay with a good card</button></form>
                <form method="post" action="?card=bad"><button>Pay with a bad card</button></form>
                """.formatted(sale.email(), sale.amount() / 100.0));
    }

    /** True if we already answered: the key is wrong, or we're in a bad mood. */
    static boolean refused(HttpExchange call) throws IOException {
        if (mood.equals("slow")) {
            try {
                Thread.sleep(30_000);
            } catch (InterruptedException ex) {
                Thread.currentThread().interrupt();
            }
        }
        if (mood.equals("broken")) {
            answer(call, 500, "text/html", "<h1>Something broke at our side</h1>");
            return true;
        }
        if (!("Bearer " + SECRET).equals(call.getRequestHeaders().getFirst("Authorization"))) {
            answer(call, 401, "application/json", "{\"status\":false,\"message\":\"Invalid key\"}");
            return true;
        }
        return false;
    }

    /** Good enough for a toy: finds "name":"value" or "name":123. A real program uses a JSON library. */
    static String field(String json, String name) {
        Matcher found = Pattern.compile("\"" + name + "\"\\s*:\\s*\"?([^\",}]*)").matcher(json);
        return found.find() ? found.group(1) : "";
    }

    static String lastPart(HttpExchange call) {
        String path = call.getRequestURI().getPath();
        return path.substring(path.lastIndexOf('/') + 1);
    }

    static void answer(HttpExchange call, int status, String type, String text) throws IOException {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        call.getResponseHeaders().set("Content-Type", type + "; charset=utf-8");
        call.sendResponseHeaders(status, bytes.length);
        call.getResponseBody().write(bytes);
        call.close();
        System.out.println(call.getRequestMethod() + " " + call.getRequestURI() + " -> " + status);
    }

    static String setting(String name, String otherwise) {
        String value = System.getenv(name);
        return value == null || value.isBlank() ? otherwise : value;
    }
}
