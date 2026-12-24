package com.mamaput.mamaput.orders;

import static com.mamaput.mamaput.generated.Tables.DISHES;
import static com.mamaput.mamaput.generated.Tables.ORDERS;
import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import org.jooq.DSLContext;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest
@ActiveProfiles("jooq")
@Transactional
class JooqOrdersTest {

    @Autowired
    private DSLContext dsl;
    @Autowired
    private OrdersRepository orders;

    private long dishId;

    @BeforeEach
    void oneDishWithFivePortions() {
        dsl.deleteFrom(ORDERS).execute();
        dsl.deleteFrom(DISHES).execute();
        dishId = dsl.insertInto(DISHES)
                .set(DISHES.NAME, "Jollof rice")
                .set(DISHES.PRICE_NAIRA, 1500)
                .set(DISHES.PORTIONS_LEFT, 5)
                .returning(DISHES.ID)
                .fetchOne(DISHES.ID);
    }

    @Test
    void theKitchenList() {
        long orderId = orders.placeTakingPortions(dishId, 2).orElseThrow().id();

        List<String> kitchenLines = dsl
                .select(ORDERS.ID, DISHES.NAME, ORDERS.QUANTITY, ORDERS.STATUS)
                .from(ORDERS)
                .join(DISHES).on(ORDERS.DISH_ID.eq(DISHES.ID))
                .orderBy(ORDERS.ID)
                .limit(50)
                .fetch(row -> row.get(ORDERS.ID) + " " + row.get(DISHES.NAME)
                        + " x" + row.get(ORDERS.QUANTITY) + " " + row.get(ORDERS.STATUS));

        assertEquals(List.of(orderId + " Jollof rice x2 pending"), kitchenLines);
    }

    @Test
    void plainSqlWithBoundValues() {
        long first = orders.placeTakingPortions(dishId, 1).orElseThrow().id();
        long second = orders.placeTakingPortions(dishId, 1).orElseThrow().id();

        List<Long> recentIds = dsl.fetch(
                        "SELECT id FROM orders WHERE dish_id = ? ORDER BY id DESC LIMIT 3", dishId)
                .map(row -> row.get(ORDERS.ID));

        assertEquals(List.of(second, first), recentIds);
    }
}
