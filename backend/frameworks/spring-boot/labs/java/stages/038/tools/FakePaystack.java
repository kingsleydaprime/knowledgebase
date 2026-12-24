import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** A toy Paystack for your own computer. No money, no internet. Start it with: java tools/FakePaystack.java */
public class FakePaystack {

    record Sale(String email, int amount, String status) {
    }

    static final int PORT = Integer.parseInt(setting("FAKE_PAYSTACK_PORT", "9090"));
    static final String SECRET = setting("PAYSTACK_SECRET_KEY", "demo-paystack-secret");
    static final Map<String, Sale> SALES = new ConcurrentHashMap<>();
    static volatile String mood = "normal";   // or "slow", or "broken"

    public static void main(String[] args) throws IOException {
        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", PORT), 0);
        server.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        server.createContext("/transaction/initialize", FakePaystack::initialize);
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
