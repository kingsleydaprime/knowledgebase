import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Collectors;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** A toy Paystack for your own computer. No money, no internet. Start it with: java tools/FakePaystack.java */
public class FakePaystack {

    record Sale(String email, int amount, String status, Instant paidAt) {

        /** 1.5 % and 100 naira on top, but no 100 naira below 2,500, and never more than 2,000. */
        int fees() {
            return Math.min(200_000, amount * 15 / 1000 + (amount < 250_000 ? 0 : 10_000));
        }
    }

    record Refund(int id, String reference, int amount, String status) {
    }

    static final int PORT = Integer.parseInt(setting("FAKE_PAYSTACK_PORT", "9090"));
    static final String SECRET = setting("PAYSTACK_SECRET_KEY", "demo-paystack-secret");
    static final String SHOP = setting("SHOP_WEBHOOK_URL", "http://localhost:8080/webhooks/paystack");
    static final Map<String, Sale> SALES = new ConcurrentHashMap<>();
    static final Map<Integer, Refund> REFUNDS = new ConcurrentHashMap<>();
    static volatile String mood = "normal";   // or "slow", "broken", "silent" (no webhooks), "bank-says-no" (refunds fail),
    // or "lost-yesterday" (cards were charged a day ago, and the webhook got lost)

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.createContext("/transaction", FakePaystack::list);
        server.createContext("/transaction/initialize", FakePaystack::initialize);
        server.createContext("/transaction/verify/", FakePaystack::verify);
        server.createContext("/refund", FakePaystack::refund);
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
        Sale sale = new Sale(field(body, "email"), Integer.parseInt(field(body, "amount")), "abandoned", null);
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
        return "{\"reference\":\"%s\",\"status\":\"%s\",\"amount\":%d,\"currency\":\"NGN\",\"fees\":%s,\"paid_at\":%s}"
                .formatted(reference, sale.status(), sale.amount(), sale.paidAt() == null ? null : sale.fees(),
                        sale.paidAt() == null ? null : "\"" + sale.paidAt() + "\"");
    }

    /** All payments, 100 on a page. They count days in UTC. Payments that never happened come from today. */
    static void list(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        Map<String, String> asked = Arrays.stream(call.getRequestURI().getQuery().split("&"))
                .map(one -> one.split("=")).collect(Collectors.toMap(one -> one[0], one -> one[1]));
        List<String> found = SALES.entrySet().stream().filter(sale -> {
            Instant when = sale.getValue().paidAt() == null ? Instant.now() : sale.getValue().paidAt();
            String day = when.toString().substring(0, 10);
            return day.compareTo(asked.get("from")) >= 0 && day.compareTo(asked.get("to")) <= 0;
        }).map(sale -> json(sale.getKey(), sale.getValue())).toList();
        int perPage = Integer.parseInt(asked.get("perPage"));
        int page = Integer.parseInt(asked.get("page"));
        answer(call, 200, "application/json", found.stream().skip((page - 1L) * perPage).limit(perPage)
                .collect(Collectors.joining(",", "{\"status\":true,\"data\":[", "],\"meta\":{\"page\":%d,\"pageCount\":%d}}"
                        .formatted(page, (found.size() + perPage - 1) / perPage))));
    }

    /** POST asks for a refund. GET ?reference=… lists the refunds of one payment. */
    static void refund(HttpExchange call) throws IOException {
        if (refused(call)) {
            return;
        }
        if (call.getRequestMethod().equals("GET")) {
            String reference = call.getRequestURI().getQuery().replace("reference=", "");
            answer(call, 200, "application/json", REFUNDS.values().stream().filter(one -> one.reference().equals(reference))
                    .map(FakePaystack::json).collect(Collectors.joining(",", "{\"status\":true,\"data\":[", "]}")));
            return;
        }
        String body = new String(call.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        Refund refund = accept(field(body, "transaction"), Integer.parseInt(field(body, "amount")));
        if (refund == null) {
            answer(call, 400, "application/json", "{\"status\":false,\"message\":\"This can't be refunded\"}");
            return;
        }
        Thread.startVirtualThread(() -> finish(refund));   // even if the shop has stopped waiting for our answer
        answer(call, 200, "application/json", "{\"status\":true,\"data\":" + json(refund) + "}");
    }

    static synchronized Refund accept(String reference, int amount) {
        Sale sale = SALES.get(reference);
        int given = REFUNDS.values().stream().filter(one -> one.reference().equals(reference)
                && !one.status().equals("failed")).mapToInt(Refund::amount).sum();
        if (sale == null || !sale.status().equals("success") || given + amount > sale.amount()) {
            return null;
        }
        Refund refund = new Refund(3_018_284 + REFUNDS.size(), reference, amount, "pending");
        REFUNDS.put(refund.id(), refund);
        return refund;
    }

    /** The bank needs a second. In real life it's days. */
    static void finish(Refund refund) {
        try {
            Thread.sleep(1000);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        }
        String status = mood.equals("bank-says-no") ? "failed" : "processed";
        REFUNDS.put(refund.id(), new Refund(refund.id(), refund.reference(), refund.amount(), status));
        System.out.println("refund " + refund.id() + " of " + refund.reference() + " is " + status);
        if (!mood.equals("silent")) {   // like the real news: no id, and the amount is a text
            sendWebhook(refund.reference(), "refund." + status, """
                    {"status":"%s","transaction_reference":"%s","refund_reference":null,"amount":"%d","currency":"NGN"}"""
                    .formatted(status, refund.reference(), refund.amount()));
        }
    }

    static String json(Refund refund) {
        return "{\"id\":%d,\"amount\":%d,\"status\":\"%s\",\"currency\":\"NGN\"}"
                .formatted(refund.id(), refund.amount(), refund.status());
    }

    /** Tells the shop about it, signed with the key we share. The real Paystack tries again if this fails. */
    static void sendWebhook(String reference, String event, String data) {
        String body = "{\"event\":\"" + event + "\",\"data\":" + data + "}";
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
            boolean lost = mood.equals("lost-yesterday");
            Instant paidAt = Instant.now().minus(lost ? 1 : 0, ChronoUnit.DAYS);
            SALES.put(reference, new Sale(sale.email(), sale.amount(), good ? "success" : "failed", good ? paidAt : null));
            if (good && !lost && !mood.equals("silent")) {
                sendWebhook(reference, "charge.success", json(reference, SALES.get(reference)));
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
