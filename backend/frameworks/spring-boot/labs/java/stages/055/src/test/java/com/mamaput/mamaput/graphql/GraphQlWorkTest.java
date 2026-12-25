package com.mamaput.mamaput.graphql;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.clearInvocations;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.verifyNoInteractions;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.menu.MenuRepository;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import java.util.Set;
import java.util.UUID;
import java.util.stream.Collectors;
import java.util.stream.IntStream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;
import tools.jackson.databind.JsonNode;

/** How much work is a query, and who says no? */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class GraphQlWorkTest {

    @LocalServerPort
    int port;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @MockitoSpyBean
    MenuRepository menu;

    Asker asker;
    AuthUser ada;

    @BeforeEach
    void someoneAsks() {
        asker = new Asker(port);
        ada = testUsers.add(Role.CUSTOMER);
    }

    /** The same field many times, each time with another name. */
    private static String many(int times, String field) {
        return IntStream.range(0, times).mapToObj(i -> "a" + i + ": " + field).collect(Collectors.joining(" ", "{ ", " }"));
    }

    @Test
    void sixOrdersAskForTheirDishesOnce() throws Exception {
        for (long dishId : new long[] {2, 1, 1, 2, 1, 1}) {
            orders.place(ada, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
        }
        clearInvocations(menu);
        JsonNode answer = asker.ask("{ me { orders { items { dish { name } } } } }", testUsers.bearer(ada));
        assertEquals("Beans and plantain, Jollof rice, Jollof rice, Beans and plantain, Jollof rice, Jollof rice",
                answer.at("/data/me/orders/items").valueStream()
                        .map(order -> order.at("/dish/name").asString()).collect(Collectors.joining(", ")));
        verify(menu).findByIds(Set.of(1L, 2L));
        verify(menu, never()).findById(anyLong());
    }

    @Test
    void aGreedyQueryIsRefusedBeforeItStarts() throws Exception {
        String dish = "menu(limit: 50) { name price { amount currency } }";   // 1 + 50 x (1 + 3) = 201
        assertTrue(asker.ask(many(4, dish), null).path("errors").isMissingNode());
        clearInvocations(menu);
        JsonNode answer = asker.ask(many(5, dish), null);
        assertEquals("This query costs 1005. The most is 1000.", answer.at("/errors/0/message").asString());
        assertTrue(answer.path("data").isMissingNode() || answer.path("data").isNull());
        verifyNoInteractions(menu);
    }

    @Test
    void writingItInAnotherWayMakesItNoCheaper() throws Exception {
        String line = "{ name price { amount currency } }";
        String fragment = " fragment D on Dish " + line;
        for (String query : new String[] {
                many(5, "menu(limit: 50) { ... on Dish " + line + " }"),
                many(5, "menu(limit: 50) { ...D }") + fragment,
                "{ ...Q } fragment Q on Query " + many(5, "menu(limit: 50) { ...D }") + fragment}) {
            assertEquals("This query costs 1005. The most is 1000.",
                    asker.ask(query, null).at("/errors/0/message").asString(), query);
        }
        String withoutLimit = many(13, "menu " + line);   // 13 x (1 + 20 x 4), because 20 is the usual limit
        assertEquals("This query costs 1053. The most is 1000.",
                asker.ask(withoutLimit, null).at("/errors/0/message").asString());
    }

    @Test
    void aLimitCountsAsWhatWeReallyGive() throws Exception {
        assertTrue(asker.ask("{ menu(limit: 1000000) { name } }", null).path("errors").isMissingNode());   // 1 + 50
        assertTrue(asker.ask(many(5, "menu(limit: -5) { name price { amount currency } }"), null)
                .path("errors").isMissingNode());
    }

    @Test
    void atMostNineOrdersInOneRequest() throws Exception {
        String order = "placeOrder(input: {dishId: 99, quantity: 1, idempotencyKey: \"a-long-key\"}) { id }";
        assertEquals("dish-not-found", Asker.code(asker.ask("mutation " + many(9, order), testUsers.bearer(ada))));
        clearInvocations(menu);
        assertEquals("This query costs 1010. The most is 1000.",
                asker.ask("mutation " + many(10, order), testUsers.bearer(ada)).at("/errors/0/message").asString());
        verify(menu, never()).findById(any(Long.class));
    }
}
