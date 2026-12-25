package com.mamaput.mamaput.graphql;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.doThrow;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import tools.jackson.databind.JsonNode;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class GraphQlTest {

    @LocalServerPort
    int port;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @MockitoSpyBean
    MenuService menu;

    Asker asker;
    AuthUser ada;
    String adas;
    String cooks;
    Order order;

    @BeforeEach
    void adaOrders() {
        asker = new Asker(port);
        ada = testUsers.add(Role.CUSTOMER);
        adas = testUsers.bearer(ada);
        cooks = testUsers.bearer(testUsers.add(Role.STAFF));
        order = orders.place(ada, new PlaceOrder(1, 1), UUID.randomUUID().toString());
    }

    @Test
    void oneQueryForTheWholeScreen() throws Exception {
        JsonNode answer = asker.ask("""
                query {
                  order(id: %d) { status total { amount } dish { name price { amount currency } } }
                  me { name orders(status: pending) { items { id dish { name } } nextCursor } }
                }""".formatted(order.id()), adas);
        assertEquals(Asker.json("""
                {"data": {
                  "order": {"status": "pending", "total": {"amount": 150000},
                            "dish": {"name": "Jollof rice", "price": {"amount": 150000, "currency": "NGN"}}},
                  "me": {"name": "Test", "orders": {"nextCursor": null,
                         "items": [{"id": "%d", "dish": {"name": "Jollof rice"}}]}}
                }}""".formatted(order.id())), answer);
    }

    @Test
    void theRulesAreTheSame() throws Exception {
        String place = "mutation { placeOrder(input: {dishId: 1, quantity: %d, idempotencyKey: \"%s\"}) { id quantity } }";
        assertEquals("bad-quantity", Asker.code(asker.ask(place.formatted(21, "a-long-key"), adas)));
        assertEquals("login-required", Asker.code(asker.ask(place.formatted(1, "a-long-key"), null)));
        JsonNode bad = asker.ask(place.formatted(0, "short"), adas);
        assertEquals("invalid-request", Asker.code(bad));
        assertEquals("idempotencyKey: must be 8 to 128 letters, digits, - or _, quantity: must be greater than 0",
                bad.at("/errors/0/message").asString());

        String key = UUID.randomUUID().toString();
        JsonNode first = asker.ask(place.formatted(2, key), adas);
        assertEquals(2, first.at("/data/placeOrder/quantity").asInt());
        assertEquals(first, asker.ask(place.formatted(2, key), adas));   // sent twice, ordered once
    }

    @Test
    void whatFailsIsNullAndTheRestStays() throws Exception {
        JsonNode answer = asker.ask("{ me { name orders(after: \"zz\") { nextCursor } } dish(id: \"abc\") { name } }", adas);
        assertEquals("{\"dish\":null,\"me\":{\"name\":\"Test\",\"orders\":null}}", answer.path("data").toString());
        assertEquals(Set.of("bad-cursor The cursor is not valid. Start again from the first page.",
                        "invalid-request An argument of dish has the wrong type."),
                answer.path("errors").valueStream().map(error -> error.at("/extensions/code").asString() + " "
                        + error.path("message").asString()).collect(Collectors.toSet()));
    }

    @Test
    void somebodyElsesOrderIsNotFound() throws Exception {
        String bayos = testUsers.bearer(testUsers.add(Role.CUSTOMER));
        String query = "{ order(id: %d) { id } menu(limit: 1) { name } }".formatted(order.id());
        JsonNode answer = asker.ask(query, bayos);
        assertEquals("order-not-found", Asker.code(answer));
        assertEquals("[\"order\"]", answer.at("/errors/0/path").toString());
        assertTrue(answer.at("/data/order").isNull());
        assertEquals(1, answer.at("/data/menu").size());   // the rest of the screen still works
        assertEquals("login-required", Asker.code(asker.ask(query, null)));
    }

    @Test
    void onlyTheKitchenSeesWhatIsLeft() throws Exception {
        String query = "{ dish(id: 1) { portionsLeft } menu { portionsLeft } order(id: %d) { dish { portionsLeft } } }"
                .formatted(order.id());
        for (String user : new String[] {adas, cooks}) {
            JsonNode data = asker.ask(query, user).path("data");
            boolean seen = user.equals(cooks);
            assertEquals(seen, data.at("/dish/portionsLeft").isNumber());
            assertEquals(seen, data.at("/menu/0/portionsLeft").isNumber());
            assertEquals(seen, data.at("/order/dish/portionsLeft").isNumber());
        }
    }

    @Test
    void strangersSeeTheMenuAndABadTokenSeesNothing() throws Exception {
        JsonNode answer = asker.ask("{ me { name } menu(search: \"jollof\") { name photo } }", null);
        assertEquals("{\"data\":{\"me\":null,\"menu\":[{\"name\":\"Jollof rice\",\"photo\":null}]}}", answer.toString());
        assertEquals(401, asker.send("{ menu { name } }", "Bearer wrong").statusCode());
    }

    @Test
    void ourOwnMistakesStayOurs() throws Exception {
        doThrow(new IllegalStateException("password of the database: jollof")).when(menu).show(anyLong());
        String answer = asker.send("{ dish(id: 1) { name } }", null).body();
        assertTrue(answer.contains("INTERNAL_ERROR"), answer);
        assertFalse(answer.contains("password"), answer);
    }
}
