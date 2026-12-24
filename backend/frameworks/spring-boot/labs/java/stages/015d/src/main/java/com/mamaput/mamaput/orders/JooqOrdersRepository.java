package com.mamaput.mamaput.orders;

import static com.mamaput.mamaput.generated.Tables.DISHES;
import static com.mamaput.mamaput.generated.Tables.ORDERS;

import java.util.List;
import java.util.Optional;
import org.jooq.DSLContext;
import org.jooq.Field;
import org.jooq.Record;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.support.TransactionTemplate;

@Repository
@Profile("jooq")
public class JooqOrdersRepository implements OrdersRepository {

    private static final List<Field<?>> COLUMNS = List.of(ORDERS.ID, ORDERS.DISH_ID,
            ORDERS.QUANTITY, ORDERS.TOTAL_NAIRA, ORDERS.STATUS, ORDERS.CREATED_AT);

    private final DSLContext dsl;
    private final TransactionTemplate transactions;

    public JooqOrdersRepository(DSLContext dsl, TransactionTemplate transactions) {
        this.dsl = dsl;
        this.transactions = transactions;
    }

    static Order toOrder(Record row) {
        return new Order(
                row.get(ORDERS.ID),
                row.get(ORDERS.DISH_ID),
                row.get(ORDERS.QUANTITY),
                row.get(ORDERS.TOTAL_NAIRA),
                row.get(ORDERS.STATUS),
                row.get(ORDERS.CREATED_AT));
    }

    @Override
    public Optional<Order> placeTakingPortions(long dishId, int quantity) {
        return transactions.execute(status -> {
            Integer priceNaira = dsl.update(DISHES)
                    .set(DISHES.PORTIONS_LEFT, DISHES.PORTIONS_LEFT.minus(quantity))
                    .where(DISHES.ID.eq(dishId)
                            .and(DISHES.AVAILABLE)
                            .and(DISHES.PORTIONS_LEFT.ge(quantity)))
                    .returning(DISHES.PRICE_NAIRA)
                    .fetchOne(DISHES.PRICE_NAIRA);
            if (priceNaira == null) {
                return Optional.<Order>empty();
            }
            return dsl.insertInto(ORDERS)
                    .set(ORDERS.DISH_ID, dishId)
                    .set(ORDERS.QUANTITY, quantity)
                    .set(ORDERS.TOTAL_NAIRA, priceNaira * quantity)
                    .returning(COLUMNS)
                    .fetchOptional(row -> toOrder(row));
        });
    }

    @Override
    public Optional<Order> findById(long orderId) {
        return dsl.select(COLUMNS)
                .from(ORDERS)
                .where(ORDERS.ID.eq(orderId))
                .fetchOptional(row -> toOrder(row));
    }

    @Override
    public Optional<Order> updateStatus(long orderId, String status) {
        return dsl.update(ORDERS)
                .set(ORDERS.STATUS, status)
                .where(ORDERS.ID.eq(orderId))
                .returning(COLUMNS)
                .fetchOptional(row -> toOrder(row));
    }
}
