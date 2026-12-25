package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.DishUnavailableException;
import com.mamaput.mamaput.orders.NotEnoughPortionsException;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.payments.PaymentCompanyException;
import com.mamaput.mamaput.payments.PaymentsService;
import io.modelcontextprotocol.modern.McpSchema.CallToolOutcome;
import io.modelcontextprotocol.modern.McpSchema.CallToolResult;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.stream.Collectors;
import org.springframework.ai.mcp.annotation.McpTool;
import org.springframework.ai.mcp.annotation.McpToolParam;
import org.springframework.ai.mcp.annotation.context.McpModernSyncRequestContext;
import org.springframework.stereotype.Component;

/** Orders for AI assistants. Each tool here acts for the person who connected the assistant. */
@Component
public class OrderTools {

    private static final int MOST = 10;
    private static final int MOST_PLATES = 5;

    private final OrdersService orders;
    private final MenuService menu;
    private final ToolAnswers answers;
    private final Quotes quotes;
    private final PaymentsService payments;
    private final Diary diary;
    private final AssistantLimits limits;

    public OrderTools(OrdersService orders, MenuService menu, ToolAnswers answers,
                      Quotes quotes, PaymentsService payments, Diary diary, AssistantLimits limits) {
        this.orders = orders;
        this.menu = menu;
        this.answers = answers;
        this.quotes = quotes;
        this.payments = payments;
        this.diary = diary;
        this.limits = limits;
    }

    @McpTool(name = "my_orders", title = "Look at my orders",
            description = """
                    Shows the person's own last 10 orders at Mama Put, the newest first: what it was, \
                    what it costs, how far the kitchen is, and whether it's paid.""",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, openWorldHint = false))
    public CallToolResult myOrders() {
        return answers.answer("my_orders", "Ask the person to connect Mama Put again.", () -> {
            AuthUser person = Assistant.personFor("my_orders");
            List<Order> newest = orders.newestOf(person, MOST);
            Map<Long, Dish> dishes = menu.showAll(newest.stream().map(Order::dishId).collect(Collectors.toSet()));
            return Map.of("orders", newest.stream()
                    .map(order -> OrderForAi.of(order, dishes.get(order.dishId()).name())).toList());
        });
    }

    @McpTool(name = "prepare_order", title = "Get a price for an order",
            description = """
                    Says what an order would cost. It orders nothing. Show the person the dish, the plates \
                    and the total. Call place_order only when they clearly want it.""",
            annotations = @McpTool.McpAnnotations(readOnlyHint = true, openWorldHint = false))
    public CallToolResult prepareOrder(
            @McpToolParam(description = "The dish's id from search_menu, like 1.") long dishId,
            @McpToolParam(description = "How many plates, from 1 to 5.") int plates) {
        return answers.answer("prepare_order", "Tell the person. They can order more in our app.", () -> {
            AuthUser person = Assistant.personFor("prepare_order");
            if (plates < 1 || plates > MOST_PLATES) {
                throw new TooManyPlatesException();
            }
            Dish dish = menu.getOrThrow(dishId);
            if (!dish.available()) {
                throw new DishUnavailableException();
            }
            if (dish.portionsLeft() < plates) {
                throw new NotEnoughPortionsException(dish.name(), plates);
            }
            Quote quote = new Quote(UUID.randomUUID().toString(), dishId, PlainText.of(dish.name()), plates,
                    dish.priceNaira() * plates);
            if (!diary.hasRoom(person.id(), quote.totalNaira())) {
                throw new DayFullException();   // now, and not after the person said yes
            }
            quotes.keep(person.id(), quote);
            return QuoteForAi.of(quote);
        });
    }

    @McpTool(name = "place_order", title = "Order this quote",
            description = """
                    Orders what is in a quote from prepare_order. The person is asked once more. It returns \
                    a link: only the person can pay there, and the kitchen starts after that. If no answer \
                    came, call it again with the same quoteId. It never orders twice.""",
            annotations = @McpTool.McpAnnotations(readOnlyHint = false, destructiveHint = false,
                    idempotentHint = true, openWorldHint = false))
    public CallToolOutcome placeOrder(McpModernSyncRequestContext call,
            @McpToolParam(description = "The quoteId from prepare_order.") String quoteId) {
        return answers.answerOrAsk("place_order", "Tell the person. If they still want it, start again with prepare_order.", () -> {
            AuthUser person = Assistant.personFor("place_order");
            String key = "quote-" + quoteId;
            Optional<Order> before = orders.findByKey(person, key);
            if (before.isPresent()) {
                return withPaymentLink(person, before.get());   // the answer got lost, so here it is again
            }
            Quote quote = quotes.find(person.id(), quoteId).orElseThrow(QuoteGoneException::new);
            switch (AskPerson.answerAbout(quote, call)) {
                case NOT_ASKED -> {
                    limits.countQuestion(person.id());
                    return AskPerson.about(quote);
                }
                case NO -> {
                    quotes.forget(person.id(), quoteId);   // asking again needs a new quote
                    throw new SaidNoException();
                }
                case YES, CANNOT_ASK -> { }   // it can't show a question? Then the payment is the question
            }
            if (!diary.keepRoom(Assistant.connected().orElseThrow(), quote)) {
                throw new DayFullException();
            }
            Order order = orders.placeFor(person, new PlaceOrder(quote.dishId(), quote.plates()), key,
                    quote.totalNaira());
            return withPaymentLink(person, order);
        });
    }

    private PlacedForAi withPaymentLink(AuthUser person, Order order) {
        OrderForAi placed = OrderForAi.of(order, menu.show(order.dishId()).name());
        try {
            return new PlacedForAi(placed, payments.startCheckout(person, order.id()).checkoutUrl(),
                    "Give the person this link. Without payment, the order is cancelled after 30 minutes.");
        } catch (PaymentCompanyException ex) {
            return new PlacedForAi(placed, null,
                    "It's ordered, but the payment page is down. Call place_order again in a minute to get the link.");
        }
    }
}
