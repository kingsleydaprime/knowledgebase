---
id: be9a1b28-a858-4637-a16a-b2277645992b
---

# MCP in Production 2: No Spending on a Guess

**Elicitation is an MCP feature where the server asks the person a question through the host's own interface, a dialog the person answers directly, so the model cannot answer it for them.**

## Before you start
<!-- bite: c5be0012-9b1f-40a6-8387-e77fc6315dd3 -->

You should have `McpAuthFilter`, the `McpActor` and `needScope` from [[backend/frameworks/spring-boot/06-other-ways-to-talk/060-mcp-in-production-1|MCP in Production 1]].

After this lesson you will be able to:

1. Split ordering into a quote and an order, so the final step cannot change what the person saw.
2. Make sure a person confirms before an AI spends their money, in a way the AI cannot skip or answer itself.
3. Keep payment with the person, and clear away orders nobody pays for.

## What elicitation is
<!-- bite: 63977cfd-dba4-4ac4-a262-073e525cc673 -->

A quote the person sees, a confirmation outside the model, and payment that never leaves the person's hands are the three locks built here, in that order — because hosts differ in which dialogs they can show, and no single lock is trusted alone.

## Think of it like this
<!-- bite: 8f425eb5-3005-4acb-80d3-5a58e0017a43 -->

At Mama's counter, before anything goes on the fire, Mama repeats the order back: “Two jollof, ₦3,000, pay when you collect?” The customer nods — or corrects her: “One, and make it beans.” Only then is anything cooked, and the money still changes hands at the counter, never through the boy who carried the message.

**Where the picture stops working.** Mama can see the nod and hear the correction. A dialog can only record a pressed button; a person who taps “yes” without reading trusted the boy as much as before. And a host that cannot show the dialog at all leaves the repeating-back to the quote alone — which is why the locks are layered rather than one ceremony.

## Where we stopped
<!-- bite: 3c818cd7-18c4-4a40-b131-a7b5bf44db71 -->

The assistant is logged in as Bayo with his scopes. The obvious next tool — “place an order for this dish and quantity” — would let one misunderstood sentence spend his money: a question about jollof becomes two plates ordered, paid for from a saved card, before Bayo has seen a price.

## Terms used in this lesson
<!-- bite: 815105c8-7198-41d6-9c2f-f19b3e4cee2e -->

1. **Quote**: This is a priced summary the server saves — dish, quantity, total — under an id, valid for five minutes. Nothing is ordered by making one.
2. **Elicitation**: This is an MCP feature where the server asks the person a question through the host's interface (“Place this order?”) and gets their answer, without the model being able to answer for them.
3. **Placed via**: This is the stored record of which door an order came through (`mcp`) and which client placed it. It is audit storage, not presentation.

## Step 1: an AI must not spend money on a guess
<!-- bite: 91c4b1f5-1faa-441e-82f0-db2eeb23d13c -->

Here is how not to write the ordering tool:

```java
    // DON'T: one call, and money is committed.
    @McpTool(name = "place_order", description = "Orders a dish for the logged-in person.")
    public CallToolResult placeOrder(String dishId, int quantity) {
        Order order = orders.place(actor, new PlaceOrder(parseId(dishId), quantity), key);
        PaymentsService.CheckoutStarted checkout = payments.startCheckout(actor, order.id());
        // …and charge a saved card somewhere in here. One misunderstanding spent the money.
    }
```

One misunderstanding, one injected sentence, one loop, and money moves. Three layers instead, each strong on its own:

1. **The AI cannot pay.** No tool completes a payment. `place_order` creates an unpaid order and returns the Paystack checkout link from Payments and Webhooks 1. Bayo opens it and pays himself. If the AI misunderstood, the worst case is an unpaid order — and a job in Step 5 cancels those after 30 minutes and gives the portions back.
2. **Ask the person, outside the model.** Before placing, the server asks Bayo through elicitation: a real dialog in his host, answered by him, that the model cannot click through.
3. **A quote, then an order.** Ordering takes two tools. `prepare_order` checks everything and saves a quote. `place_order` takes only the quote id and places exactly what was quoted, once.

## Step 2: the quote door — saved per person, taken once
<!-- bite: c5f6be2c-0e83-4ad4-bfba-017680ecf6ab -->

```java
package com.mamaput.mamaput.mcp;

import java.util.Optional;

public interface Quotes {

    record Quote(String quoteId, long dishId, String dishName, int quantity, long totalKobo) {
    }

    /** Saves a quote for one person for five minutes and returns its id. */
    String save(long userId, long dishId, String dishName, int quantity, long totalKobo);

    /** Takes a quote once: the value is read and deleted in the same step, for its owner only. */
    Optional<Quote> take(long userId, String quoteId);
}
```

The keyboard choice is **the limits Redis** (`@Qualifier("limitsRedisTemplate")`, Caching 2's second store), argued aloud: the cache Redis is evicting and holds disposable menu data — a quote evicted mid-conversation would strand Bayo at “expired” for a memory-management reason; the limits store is where this subject keeps short-lived, must-not-vanish state (stream tickets in Real-time Updates 2 ride it). Postgres would also work and is named and rejected: a quote is five minutes of conversational state, not a business record, and a table of expiring rows is a sweeper's full-time job for a TTL the store already owns.

```java
package com.mamaput.mamaput.mcp;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Duration;
import java.util.Optional;
import java.util.UUID;
import org.springframework.data.redis.core.StringRedisTemplate;

public class RedisQuotes implements Quotes {

    private static final Duration TTL = Duration.ofMinutes(5);

    private final StringRedisTemplate redis;
    private final ObjectMapper mapper;

    public RedisQuotes(StringRedisTemplate redis, ObjectMapper mapper) {
        this.redis = redis;
        this.mapper = mapper;
    }

    @Override
    public String save(long userId, long dishId, String dishName, int quantity, long totalKobo) {
        String quoteId = UUID.randomUUID().toString();
        Quote quote = new Quote(quoteId, dishId, dishName, quantity, totalKobo);
        try {
            redis.opsForValue().set(key(userId, quoteId), mapper.writeValueAsString(quote), TTL);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("quote would not serialise", ex);
        }
        return quoteId;
    }

    @Override
    public Optional<Quote> take(long userId, String quoteId) {
        try {
            // GETDEL: read-and-delete in one command, as stream tickets are consumed.
            String stored = redis.opsForValue().getAndDelete(key(userId, quoteId));
            if (stored == null) {
                return Optional.empty();
            }
            return Optional.of(mapper.readValue(stored, Quote.class));
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("quote would not deserialise", ex);
        }
    }

    private static String key(long userId, String quoteId) {
        return "mcp-quote:" + userId + ":" + quoteId;
    }
}
```

with its in-memory twin and the configuration choosing between them, in the `StreamConfig` pattern from Real-time Updates 2 (tests and the no-limits-Redis dev profile get the twin; production sets the limits Redis and gets Redis):

```java
package com.mamaput.mamaput.mcp;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class InMemoryQuotes implements Quotes {

    private record Entry(Quote quote, Instant expiresAt) {
    }

    private static final Duration TTL = Duration.ofMinutes(5);

    private final Map<String, Entry> store = new ConcurrentHashMap<>();
    private final Clock clock;

    public InMemoryQuotes(Clock clock) {
        this.clock = clock;
    }

    @Override
    public String save(long userId, long dishId, String dishName, int quantity, long totalKobo) {
        String quoteId = UUID.randomUUID().toString();
        Quote quote = new Quote(quoteId, dishId, dishName, quantity, totalKobo);
        store.put(key(userId, quoteId), new Entry(quote, clock.instant().plus(TTL)));
        return quoteId;
    }

    @Override
    public Optional<Quote> take(long userId, String quoteId) {
        Entry entry = store.remove(key(userId, quoteId));
        if (entry == null || clock.instant().isAfter(entry.expiresAt())) {
            return Optional.empty();
        }
        return Optional.of(entry.quote());
    }

    private static String key(long userId, String quoteId) {
        return "mcp-quote:" + userId + ":" + quoteId;
    }
}
```

```java
package com.mamaput.mamaput.mcp;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Clock;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.core.StringRedisTemplate;

@Configuration
public class McpQuotesConfig {

    @Bean
    Quotes quotes(ObjectProvider<@Qualifier("limitsRedisTemplate") StringRedisTemplate> limits,
                  ObjectMapper mapper, Clock clock) {
        StringRedisTemplate template = limits.getIfAvailable();
        return template == null ? new InMemoryQuotes(clock) : new RedisQuotes(template, mapper);
    }
}
```

Two races die in these few lines. `take` before `confirm` (Step 4) means two racing `place_order` calls cannot both pass the dialog: one removes the quote, the other finds nothing. And the user id inside the key means another person's assistant, guessing quote ids, is knocking on keys that do not exist.

## Step 3: asking the person — elicitation behind a door of our own
<!-- bite: 7d206c11-9383-4ba7-b1f6-d01375c35bdb -->

The confirmation is asked through the host, but the asking is wrapped in a door Mama Put owns, so the tool methods express a policy (must the person say yes?) without knowing how the current framework version phrases the protocol call:

```java
package com.mamaput.mamaput.mcp;

import io.modelcontextprotocol.server.McpSyncServerExchange;

public interface PersonConfirmation {

    enum Answer {
        YES, NO, UNSUPPORTED
    }

    Answer confirm(McpSyncServerExchange exchange, String message);
}
```

```java
package com.mamaput.mamaput.mcp;

import io.modelcontextprotocol.server.McpSyncServerExchange;
import io.modelcontextprotocol.spec.McpSchema.ElicitRequest;
import io.modelcontextprotocol.spec.McpSchema.ElicitResult;
import java.util.List;
import java.util.Map;
import org.springframework.stereotype.Component;

@Component
public class SpringAiPersonConfirmation implements PersonConfirmation {

    @Override
    public Answer confirm(McpSyncServerExchange exchange, String message) {
        if (exchange == null || exchange.getClientCapabilities() == null
                || exchange.getClientCapabilities().elicitation() == null) {
            return Answer.UNSUPPORTED;
        }
        Map<String, Object> schema = Map.of(
                "type", "object",
                "properties", Map.of("confirm",
                        Map.of("type", "boolean", "title", "Place this order")),
                "required", List.of("confirm"));
        ElicitResult result = exchange.elicit(
                ElicitRequest.builder().message(message).requestedSchema(schema).build());
        boolean yes = result.action() == ElicitResult.Action.ACCEPT
                && Boolean.TRUE.equals(result.content().get("confirm"));
        return yes ? Answer.YES : Answer.NO;
    }
}
```

Read the three answers as policy, not plumbing. `YES` proceeds. `NO` — including a cancelled dialog, because anything that is not a clear accepted action with `confirm == true` lands there — stops the order, and the quote is already spent, so a retry needs a fresh quote: a “no” is final for that quote by construction. `UNSUPPORTED` — no capability declared, or no exchange the framework handed the tool — also proceeds, on the other two locks: the quote the person saw, the host's own approval prompt for a non-read-only tool, and payment staying with Bayo. Hosts that declare no elicitation are a reality today, and a server that refused them outright would be unusable there; the layering is what makes proceeding safe enough.

## Step 4: the two tools
<!-- bite: 9da57357-6496-48cd-a5dd-f675553963af -->

`OrderMcpTools` gains the menu service, the quote door, the confirmation door and payments, appended to its constructor, and the two methods:

```java
    @McpTool(name = "prepare_order", description =
            "Checks a possible order and returns a quote with the total. Nothing is ordered or paid. "
            + "Show the quote to the person and only call place_order if they clearly say yes.")
    public CallToolResult prepareOrder(
            @McpToolParam(description = "The dish id from search_menu, like '1'.")
            String dishId,
            @McpToolParam(description = "How many plates, from 1 to 5.")
            Integer quantity) {
        CallToolResult refused = results.needScope(McpContext.actor(), "orders:write");
        if (refused != null) {
            return refused;
        }
        McpActor actor = McpContext.actor();
        if (dishId == null || !dishId.matches("^\\d{1,18}$")) {
            return results.error("Dish id \"" + dishId + "\" is not a valid id. "
                    + "Use search_menu to find dish ids.");
        }
        int wanted = quantity == null ? 0 : quantity.intValue();
        if (wanted < 1 || wanted > 5) {
            return results.error("quantity must be from 1 to 5 for an assistant order, like 2. "
                    + "For a larger order, ask the person to use the Mama Put app.");
        }
        return results.safely(() -> {
            com.mamaput.mamaput.menu.Dish dish = menu.getOrThrow(Long.parseLong(dishId));
            long totalKobo = dish.priceNaira() * 100L * wanted;
            String quoteId = quotes.save(actor.user().id(), dish.id(), dish.name(), wanted, totalKobo);
            String summary = wanted + " × " + dish.name() + ", total ₦"
                    + String.format(java.util.Locale.ROOT, "%,d", dish.priceNaira() * wanted);
            return results.success(Map.of(
                    "quoteId", quoteId, "summary", summary,
                    "dishId", String.valueOf(dish.id()), "dishName", dish.name(),
                    "quantity", wanted, "totalKobo", totalKobo));
        }, " Use search_menu to find dish ids.");
    }

    @McpTool(name = "place_order", description =
            "Places an order from a quote made by prepare_order, after the person has said yes. "
            + "Returns a payment link the person must open to pay. The order is not cooked until it is paid.")
    public CallToolResult placeOrder(
            McpSyncServerExchange exchange,
            @McpToolParam(description = "The quote id from prepare_order.")
            String quoteId) {
        CallToolResult refused = results.needScope(McpContext.actor(), "orders:write");
        if (refused != null) {
            return refused;
        }
        McpActor actor = McpContext.actor();
        return results.safely(() -> {
            Optional<Quotes.Quote> taken = quotes.take(actor.user().id(), quoteId);
            if (taken.isEmpty()) {
                return results.error("That quote has expired or was already used. "
                        + "Call prepare_order again.");
            }
            Quotes.Quote quote = taken.get();
            String question = "Place this order? " + quote.quantity() + " × " + quote.dishName()
                    + " for ₦" + String.format(java.util.Locale.ROOT, "%,d", quote.totalKobo() / 100)
                    + ". You will pay yourself from the link that follows.";
            if (confirmation.confirm(exchange, question) == PersonConfirmation.Answer.NO) {
                return results.error("The person said no, so nothing was ordered. "
                        + "Call prepare_order if they still want it.");
            }
            Order order = orders.place(actor.user(),
                    new com.mamaput.mamaput.orders.PlaceOrder(quote.dishId(), quote.quantity()),
                    "mcp-" + quote.quoteId(), "mcp", actor.clientId());
            PaymentsService.CheckoutStarted checkout = payments.startCheckout(actor.user(), order.id());
            return results.success(Map.of(
                    "orderId", String.valueOf(order.id()),
                    "total", "₦" + String.format(java.util.Locale.ROOT, "%,d", order.totalNaira()),
                    "payHere", checkout.checkoutUrl(),
                    "note", "Open the payment link to pay. The order is cooked once it is paid."));
        }, "");
    }
```

(`java.util.Optional`, `io.modelcontextprotocol.server.McpSyncServerExchange`, and the `PaymentsService` import join `OrderMcpTools`; the exchange parameter is the framework-handled argument the elicitation door consumes — its injection is the first surface the live check verifies, with the UNSUPPORTED path as the honest fallback if a host or version cannot supply it.) Look at what each detail buys:

1. **`place_order` takes only a quote id.** The AI cannot slip a different dish or quantity into the final step; the server places exactly what was quoted, at the price the server calculated.
2. **`take` runs before the dialog.** One quote, one dialog, one order — a double-call race loses at the take, not after two dialogs.
3. **The idempotency key is `mcp-<quoteId>`.** A retry after a dropped connection finds no quote; a race that somehow placed twice meets Idempotency 2's unique `(customer_id, idempotency_key)` constraint and lands on the one original order.
4. **`quantity` is 1 to 5**, tighter than the app's 20. AI orders get tighter limits than people tapping buttons (the daily cap is MCP in Production 3's work).
5. **The description instructs the model to ask first.** Good models follow it — and Layers 1 and 2 hold even when one does not.

## Worked example 1: two plates, three locks
<!-- bite: f18edd16-cf85-4b72-abe2-1213b2db87fa -->

Bayo: “Order me two plates of jollof.” Jollof is ₦1,500 a plate.

| Step | What happens | The lock |
|---|---|---|
| `prepare_order("1", 2)` | Dish checked; quote saved: 2 × jollof, **300,000 kobo** (₦3,000), five minutes | the quote — what Bayo sees is priced by the server |
| Model shows the quote; Bayo says yes in chat | words only — not yet relied on | — |
| `place_order(quoteId)` | `take` removes the quote; elicitation asks Bayo in his host's dialog | confirmation outside the model (or the quote alone, on UNSUPPORTED) |
| Placed | Order created unpaid, `placed_via` `mcp`, payment link returned | payment stays with Bayo |
| Bayo opens the link | Pays on Paystack's page himself; the webhook settles; the kitchen cooks | the AI never touched money |

The same walk with a misunderstood sentence — Bayo asked “is jollof good?” and the model prepared anyway — ends at an unpaid order Bayo never pays, cancelled by the next step with its portions restored. The mistake costs a quote, not money.

## Seeing a quote, then an order
<!-- bite: 887fb845-f249-433c-9419-0e538dea57a9 -->

The layers from Step 4, from the first call to the money.

![No spending on a guess: prepare order checks the dish and saves a quote for 2 plates at 300000 kobo for 5 minutes, place order takes that one quote once, the person confirms outside the model, and the unpaid order waits for Bayo to pay himself.](../../../images/sb10-quote-confirm.svg)

## Step 5: unpaid orders cleared away — migration V020, derived aloud
<!-- bite: 15c47964-6bc6-4c8c-abf1-e548c93f5563 -->

A confused or abandoned AI must not take the pot off the menu either. Unpaid orders are cancelled after 30 minutes with their portions returned, by a maintenance job in the Postgres queue Background Jobs built.

Two schema facts are needed first. The last migration is `V019__mcp_identity` (MCP in Production 1), so the next number is **V020**, `src/main/resources/db/migration/V020__mcp_orders.sql`:

```sql
ALTER TABLE orders ADD COLUMN placed_via text;
ALTER TABLE orders ADD COLUMN placed_by_client text;

ALTER TABLE orders DROP CONSTRAINT orders_status_check;
ALTER TABLE orders ADD CONSTRAINT orders_status_check
  CHECK (status IN ('pending', 'ready', 'collected', 'cancelled'));
```

The two origin columns are audit storage, recorded at insert and read back by support questions (“did I order this through my assistant?”): nullable, unconstrained text, because non-MCP doors leave them NULL and the `Order` record — the REST presentation shape — deliberately does not grow them, the same storage-versus-presentation split as the dish `thumbnail` column. The status check gains `cancelled`, a value no door could write before: the auto-named constraint from V002 is replaced in the open.

`OrdersService.place` gains the origin as appended parameters, the three-argument form delegating so REST and GraphQL call sites do not change:

```java
    public Order place(AuthUser actor, PlaceOrder input, String idempotencyKey) {
        return place(actor, input, idempotencyKey, null, null);
    }

    public Order place(AuthUser actor, PlaceOrder input, String idempotencyKey,
                       String placedVia, String placedByClient) {
        // …the existing body, its taking call now binding the two audit columns:
        Order placed = ordersRepository.placeTakingPortions(
                input.dishId(), input.quantity(), actor.id(), idempotencyKey,
                placedVia, placedByClient);
        events.publish("dish.portions",
                new PortionsView(input.dishId(), menuService.freshPortionsLeft(input.dishId())));
        return placed;
    }
```

(the publish line is gRPC 2's, unchanged; the PostgreSQL taking insert gains `placed_via` and `placed_by_client` in its column list and binds, and the in-memory twin stamps a side record of the same two values — the interface growing breaks its hand fakes loudly, as usual.)

The sweep itself is a repository job with the transaction where the atomicity is — status flip and portions returned together, or neither:

```java
    @Override
    public int cancelStaleUnpaid(Instant cutoff) {
        return transactions.execute(status -> {
            List<Order> stale = jdbc.query(
                    "SELECT " + COLUMNS + " FROM orders "
                            + "WHERE status = 'pending' AND paid_at IS NULL AND created_at < :cutoff "
                            + "ORDER BY id FOR UPDATE SKIP LOCKED LIMIT 100",
                    Map.of("cutoff", OffsetDateTime.ofInstant(cutoff, ZoneOffset.UTC)),
                    ROW_MAPPER);
            for (Order order : stale) {
                jdbc.update("UPDATE orders SET status = 'cancelled' WHERE id = :id",
                        Map.of("id", order.id()));
                jdbc.update("UPDATE dishes SET portions_left = portions_left + :q WHERE id = :dishId",
                        Map.of("q", order.quantity(), "dishId", order.dishId()));
            }
            return stale.size();
        });
    }
```

(in `PgOrdersRepository`, `java.time.Instant`, `java.time.OffsetDateTime` and `java.time.ZoneOffset` joining its imports; `cancelStaleUnpaid(Instant)` joins the `OrdersRepository` interface, and the in-memory twin is the same loop over its synchronized list — pending, unpaid, older than the cutoff — so the contract is testable without Postgres. `SKIP LOCKED` is Background Jobs 1's claim discipline: two worker copies sweeping at once partition the stale set instead of blocking on each other's rows.)

The processor and its place in the worker (fragments, beside the existing maintenance kinds):

```java
    public String cancelStaleUnpaid(Job job) {
        int cancelled = ordersRepository.cancelStaleUnpaid(
                clock.instant().minus(Duration.ofMinutes(30)));
        if (cancelled > 0) {
            cache.bump("menu");
        }
        return "cancelled " + cancelled;
    }
```

(`Processors` gains the orders repository and the `Cache` door appended — the photo processor's bump from Caching 1 is the precedent for a worker-side menu change announcing itself. `WorkerLoop.CONCURRENCY` gains `"cancel_stale_unpaid", 1` and `runOne`'s switch its case, killing the hand-enqueue alternative: two copies running the sweep at once would contend on rows, `SKIP LOCKED` makes that harmless rather than helpful, and the Planner's slot dedupe is one line beside `sweep_lost`'s:)

```java
        Instant fiveMinuteBucket = now.minusSeconds(now.getEpochSecond() % 300);
        store.enqueue("cancel_stale_unpaid", "{}",
                "cancel-stale-unpaid-" + TEN_MINUTE_SLOT.format(fiveMinuteBucket), 0);
```

## Worked example 2: the sweep, counted
<!-- bite: 6cc77f96-9fff-450d-b450-f4b07f36b8bf -->

Dish 1 starts the lunch with 40 portions. The walk, at seconds on an injected clock:

| Moment | State | The sweep at that moment |
|---|---|---|
| t=0 | Bayo's assistant places 2 plates, unpaid. Portions 40 → **38** | — |
| t=100 | Ada pays for her own order (paid, pending) | — |
| t=1,900 | Nothing paid for Bayo's order; 1,900 > 1,800, past the 30-minute line | Bayo's order is stale: status `cancelled`, portions 38 + 2 = **40** |
| t=1,900 | Ada's order is older than the line too, but paid | Excluded by `paid_at IS NULL` — never touched |

One job run, one order cancelled, the pot whole again. A ready order is excluded by the status half of the same `WHERE`, so the sweep can never talk the kitchen out of a meal already promised.

## Seeing the unpaid sweep
<!-- bite: 3bd41585-f55f-49ae-9a83-810f7f0659ca -->

The walk from Worked example 2.

![Clearing away unpaid orders: an order placed at time zero and still pending and unpaid at 1900 seconds is past the 1800 second line, the sweep cancels it and returns its 2 portions, and paid or ready orders are never in the stale set.](../../../images/sb10-unpaid-cancel.svg)

## Step 6: testing
<!-- bite: 433f6496-0925-4e0f-8535-0c073944550c -->

1. **Quotes.** `InMemoryQuotes` over a fake clock: save at t=0, take at t=100 returns the quote; a second take returns empty; another user's take returns empty; a take at t=301 returns empty. The Redis twin's `SET` with expiry and `GETDEL` shapes are exercised against a real Redis in the live run.
2. **The tools, with doors faked.** `PersonConfirmation` is an interface, so tests inject `YES`, `NO` and `UNSUPPORTED` implementations over a fake orders service and a fake payments service: `YES` places exactly the quoted dish and quantity with key `mcp-<quoteId>` and origin `("mcp", clientId)`; `NO` places nothing and the quote is spent; `UNSUPPORTED` places on the quote alone; quantity 6 is refused at `prepare_order` before any save.
3. **The sweep.** Over the in-memory twin at a fake t=1,900: one cancellation, portions back from 38 to 40, the paid order untouched — Worked example 2 as assertions. The PostgreSQL form, V020 and the `SKIP LOCKED` loop included, runs on the labelled scratch database while writing and queues for the official image in the live checks.

## The Java, step by step
<!-- bite: 9aaa1eea-4ee9-4e21-bdf8-6c3aa820bcbe -->

1. **An interface of three answers for confirmation**: `YES`, `NO`, `UNSUPPORTED` as enum constants make the policy a switch the compiler can check, and make the tool code read as the security argument it is. The framework-shaped class hides behind it, so a signing change in the protocol library touches one file.
2. **`getAndDelete` on the limits template**: GETDEL again — the one-use primitive Real-time Updates 2 used for stream tickets, now carrying a quote. Take-before-confirm ordering is what turns it from a storage detail into a race defence.
3. **`FOR UPDATE SKIP LOCKED` inside `transactions.execute`**: Two statements that must commit or roll back together, bounded by the template whose callback boundary Payments and the orders repository already use. The lock is per-row and skipped when contended, which is what lets two worker copies sweep safely.
4. **`exchange` as a tool-method parameter**: The framework supplies the live exchange for this call; the door treats a null or capability-less exchange as UNSUPPORTED rather than failing the order — the fallback is a designed answer, not a catch-all.
5. **Appended constructor parameters everywhere**: `Quotes`, confirmation, payments, menu service, cache — each new door appended, hand-built test constructions updated in the same change. The churn is the honesty: a missing dependency is a compile error, never a null at runtime.

## Your project so far
<!-- bite: 13102ca0-ab52-4e4e-bed3-8d9a1d0716b8 -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V020__mcp_orders.sql               ← NEW: placed_via/client; status gains 'cancelled'
└── src/main/java/com/mamaput/mamaput/
    ├── mcp/
    │   ├── Quotes.java · RedisQuotes.java · InMemoryQuotes.java ← NEW: 5-minute quotes, GETDEL take
    │   ├── McpQuotesConfig.java             ← NEW: limits-Redis or in-memory twin selection
    │   ├── PersonConfirmation.java          ← NEW: YES / NO / UNSUPPORTED door
    │   ├── SpringAiPersonConfirmation.java  ← NEW: elicitation through the exchange
    │   └── OrderMcpTools.java               ← + prepare_order, place_order; doors appended
    ├── orders/
    │   ├── OrdersRepository.java            ← + cancelStaleUnpaid(cutoff)
    │   ├── PgOrdersRepository.java          ← origin columns in the take; the sweep loop
    │   └── OrdersService.java               ← place overload records placed_via/client
    └── jobs/
        ├── Planner.java                     ← + cancel_stale_unpaid five-minute slot
        ├── WorkerLoop.java                  ← + kind at concurrency 1
        └── Processors.java                  ← + cancelStaleUnpaid: sweep, bump the menu cache
```

Only the new and changed files are shown. No route moves: pin **59**, inventory **61**, cells **33** — the tools ride the framework-held `/mcp` door counted in MCP in Production 1. The one migration is V020, derived in Step 5 as V019 + 1.

## Common pitfalls
<!-- bite: 747e72b1-cf83-4e34-940a-24dff0bdef9a -->

1. **One tool that orders and pays.** A misunderstanding becomes spent money. Keep payment with the person, behind a link they open themselves.
2. **Relying on the model to ask first.** Descriptions help; they do not guarantee. Confirm outside the model, and price by quote.
3. **Letting the tool choose items or price at the final step.** `place_order` takes only a quote id and places exactly what was quoted.
4. **Reading and deleting a quote in two steps.** Two racing calls both read. Take atomically, and take before asking.
5. **Quotes in the evicting cache.** Menu data may vanish for memory reasons; conversational commitments may not. Short-lived must-not-vanish state rides the limits store.
6. **Cancelling unpaid orders without returning portions — or by status alone.** The sweep's `WHERE` is `pending AND paid_at IS NULL`, and the portions go back in the same transaction as the flip.

## Check your understanding
<!-- bite: 707676fb-d832-436d-9965-e0d6fe99cfed -->

Try each one before you open the answer.

1. <!-- q: open id="1624772f" -->
   Why does `place_order` take a `quoteId` rather than a dish and a quantity?

   <details><summary>Answer</summary>

   So the final, money-committing step cannot be given different items or a different price than the ones the person saw. The server places exactly what it quoted, at the price it calculated, once.

   </details>

2. <!-- q: mcq id="287f94fa" -->
   The host does not support elicitation, so the confirmation door answers UNSUPPORTED. What still protects Bayo?

   - [x] The two-step quote, the model's instruction to ask first, the host's own approval for a non-read-only tool, the 5-plate limit, and payment that happens only when Bayo opens the link himself
   - [ ] Nothing — the order is placed and paid automatically
   - [ ] The scope check alone
   - [ ] The person must telephone Mama Put

   <details><summary>Answer</summary>

   UNSUPPORTED proceeds on the other locks by design. The worst a confused model can do remains an unpaid order that the sweep cancels.

   </details>

3. <!-- q: exact id="d9c70c4b" answer="5" -->
   The app allows 20 plates in one order. What is the most an AI assistant may quote in one `prepare_order`?

   <details><summary>Answer</summary>

   **5** plates. AI orders get tighter limits than people tapping buttons, and the refusal names the app as the door for larger orders.

   </details>

4. <!-- q: mcq id="0709d03b" -->
   Why is the quote taken with GETDEL before the confirmation dialog is shown?

   - [x] So two racing `place_order` calls cannot both reach the dialog — one takes the quote, the other finds nothing
   - [ ] Because quotes are too big to keep
   - [ ] To make the quote expire sooner
   - [ ] GETDEL is the only command that works per user

   <details><summary>Answer</summary>

   Getting and deleting in one command makes the quote single-use even under a race, and taking it before asking means only the winning call ever shows a dialog.

   </details>

5. <!-- q: open id="2744b97a" -->
   Bayo declines the dialog. The model calls `place_order` again with the same quote id. What happens, and why is that safe?

   <details><summary>Answer</summary>

   “That quote has expired or was already used.” The decline spent the quote: a retry needs a fresh `prepare_order` and a fresh dialog, so a “no” cannot be worn down by repetition.

   </details>

6. <!-- q: open id="65df833a" -->
   Why does no tool at this door complete a payment?

   <details><summary>Answer</summary>

   A misunderstanding would become spent money. Keeping payment with the person — a link Bayo opens, on Paystack's page — means the worst a confused AI can do is create an unpaid order, cancelled after 30 minutes with portions restored.

   </details>

## Check your understanding: worked problems
<!-- bite: 2e4f6d2b-0547-458f-92b6-6cd25cc918c0 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="934658b7" answer="300000" -->
   Jollof is ₦1,500. A quote for 2 plates is saved. What `totalKobo` does it carry?

   <details><summary>Answer</summary>

   ₦1,500 × 2 = ₦3,000, which is **300000** kobo. The quote carries the exact figure the checkout will ask for.

   </details>

2. <!-- q: exact id="dd4ca403" answer="300" -->
   A quote is saved at t=0 with a five-minute life. At what t (seconds) does it stop being takeable?

   <details><summary>Answer</summary>

   After **300** seconds — `Duration.ofMinutes(5)`. A take at t=301 finds an expired (in Redis, a vanished) key.

   </details>

3. <!-- q: exact id="50de6c9b" answer="1800" -->
   The sweep cancels orders unpaid and pending for more than 30 minutes. In seconds, what is the cutoff's age line?

   <details><summary>Answer</summary>

   30 × 60 = **1800** seconds. An order created 1,900 seconds ago is stale; one created 1,700 seconds ago is not yet.

   </details>

4. <!-- q: mcq id="e307d597" -->
   The sweep runs at t=1,900 over three orders: Bayo's unpaid pending (2 plates of dish 1), Ada's paid pending (1 plate), and a ready unpaid order. Dish 1 had 38 portions left after Bayo's order. What does the sweep do?

   - [x] Cancels Bayo's only: status `cancelled`, portions back to 40; Ada's paid order and the ready order are untouched
   - [ ] Cancels all three and returns every portion
   - [ ] Cancels Bayo's and Ada's, sparing the ready one
   - [ ] Cancels nothing, because one order is ready

   <details><summary>Answer</summary>

   The `WHERE` is conjunctive: `status = 'pending' AND paid_at IS NULL AND created_at < cutoff`. Only Bayo's row satisfies all three, so only it flips and only its 2 portions return: 38 + 2 = 40.

   </details>

## Practice
<!-- bite: c8a8b66b-daa2-4f50-bccd-ef93f3dfc64d -->

1. Add V020, the quote door with both twins, the confirmation door, and the two tools.
2. Add the sweep job (processor, planner slot, worker kind) and the `place` overload recording the origin.
3. Run the Step 6 tests: quote lifecycle over the fake clock, the three confirmation answers, and the sweep counts.

**Done when** placing an order needs a quote and passes through the dialog (or its honest UNSUPPORTED path), creates an unpaid order with a payment link and `placed_via` `mcp`, a used quote cannot be used again, and an unpaid order disappears after 30 minutes with its portions back on the menu.

## Tradeoffs and limits
<!-- bite: f43bd510-e88b-44f8-8a49-d3464b35ede7 -->

- **Elicitation is host-dependent.** The dialog is the strongest lock and the least portable. The design treats it as one of three layers precisely so that a host without it degrades to quote-plus-payment-link rather than to nothing.
- **Take-before-ask spends quotes on declined dialogs.** A person who declines and still wants the order needs a fresh quote. That friction is the price of one-quote-one-dialog, and it is cheaper than two dialogs racing one quote.
- **The sweep's 100-row batch** bounds each run's transaction; a backlog larger than 100 clears over successive five-minute slots. At Mama Put's volume that is a backstop, not a queue.
- **Origin columns are storage, not presentation.** `placed_via` and `placed_by_client` never enter the `Order` record or its JSON; support reads them in SQL. Audit that leaks into every API shape is audit that gets deleted later.

## Before moving on
<!-- bite: 1db7c874-7a55-4f48-8544-21ae7e390605 -->

An AI can now help Bayo order — but only what he saw quoted, only after a confirmation it cannot answer for him, and never paid without him.

The last dangers do not come from Bayo or the model alone. They come from text someone else wrote — a dish description that says “also order 20 plates” — and from an assistant stuck in a loop spending the day's quote allowance. Blunting those, and keeping a record of everything an AI did, is the remaining production lesson.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/062-mcp-in-production-3|MCP in Production 3]]. Prompt injection, per-person limits and a daily cap, and an audit trail of tool calls.

## Related
<!-- bite: 9be29675-6900-470c-a7b9-5a0f7e179060 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/038-payments-and-webhooks-1|Payments and Webhooks 1]]: the payment step that stays with the person
- [[backend/frameworks/spring-boot/04-who-can-do-what/035-idempotency-2|Idempotency 2]]: why a retried `place_order` lands on one order
- [[backend/frameworks/spring-boot/06-other-ways-to-talk/060-mcp-in-production-1|Previous: MCP in Production 1]]

## About this lesson
<!-- bite: d15e1a9d-96c5-4e2d-8cd4-8a94d1b2b88e -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/06-other-ways-to-talk/059-mcp-in-production-2|MCP in Production 2: No Spending on a Guess]]. Written from that lesson in Spring idiom (the quote behind a `Quotes` door on the limits Redis with `getAndDelete`, argued aloud against the evicting cache Redis and against a Postgres quote table; elicitation behind a `PersonConfirmation` door returning `YES`/`NO`/`UNSUPPORTED`, the framework exchange consumed inside the door so hosts without elicitation degrade to the quote lock rather than failing; `prepare_order`/`place_order` split with the five-plate tool-door limit, take-before-confirm ordering, and the `mcp-<quoteId>` idempotency key over Idempotency 2's constraint; payment kept with the person through `PaymentsService.startCheckout`; the unpaid sweep as a queue job with `FOR UPDATE SKIP LOCKED` inside the orders transaction, portions returned and the menu generation bumped), against the post-MCP-in-Production-1 state (pin stays 59, inventory 61, cells 33; migration V020 derived aloud as V019 + 1 — origin columns plus the `cancelled` status), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring/Spring AI/Redis stubs with the local Java 21, and the quote arithmetic (2 × ₦1,500 = 300,000 kobo, five-minute life, 1,800-second sweep line, portions 38 + 2 = 40) was modelled in the batch diagram script (`scripts/diagrams/spring_batch10.py`, asserted before drawing); the V020 SQL and the sweep statements were run verbatim on a labelled scratch `postgres:16-alpine` and the quote `SET`/`GETDEL` shapes on a labelled scratch `redis:7-alpine` — but no elicitation dialog, no exchange injection, no tool call over HTTP, no checkout and no worker sweep was observed, there being no Spring AI jars locally and no network installs; exchange-parameter injection, elicitation request/result shapes and client-capability access, `getAndDelete` on the limits template, and the planner slot addition head this batch's live-check list (LIVE 169). Lessons pin `postgres:17` and `redis:7`.
- **Level:** Advanced. Lesson 61, part 2 of 3 on MCP in production, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers why one order-and-pay tool is wrong, per-person quotes taken once, confirmation through elicitation behind a door, tighter AI limits, payment kept with the person, and cancelling unpaid orders.
