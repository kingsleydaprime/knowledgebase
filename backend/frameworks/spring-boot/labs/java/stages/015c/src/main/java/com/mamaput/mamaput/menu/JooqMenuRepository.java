package com.mamaput.mamaput.menu;

import static com.mamaput.mamaput.generated.Tables.DISHES;

import java.util.List;
import java.util.Optional;
import org.jooq.DSLContext;
import org.jooq.Field;
import org.jooq.Record;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.stereotype.Repository;

@Repository
@Profile("jooq")
public class JooqMenuRepository implements MenuRepository {

    private static final List<Field<?>> COLUMNS = List.of(DISHES.ID, DISHES.NAME,
            DISHES.PRICE_NAIRA, DISHES.AVAILABLE, DISHES.PORTIONS_LEFT);

    private final DSLContext dsl;

    public JooqMenuRepository(DSLContext dsl) {
        this.dsl = dsl;
    }

    static Dish toDish(Record row) {
        return new Dish(
                row.get(DISHES.ID),
                row.get(DISHES.NAME),
                row.get(DISHES.PRICE_NAIRA),
                row.get(DISHES.AVAILABLE),
                row.get(DISHES.PORTIONS_LEFT));
    }

    @Override
    public List<Dish> list() {
        return dsl.select(COLUMNS)
                .from(DISHES)
                .orderBy(DISHES.ID)
                .fetch(row -> toDish(row));
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        return dsl.select(COLUMNS)
                .from(DISHES)
                .where(DISHES.ID.eq(dishId))
                .fetchOptional(row -> toDish(row));
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        return dsl.insertInto(DISHES)
                .set(DISHES.NAME, name)
                .set(DISHES.PRICE_NAIRA, priceNaira)
                .set(DISHES.AVAILABLE, true)
                .set(DISHES.PORTIONS_LEFT, portionsLeft)
                .returning(COLUMNS)
                .fetchOne(row -> toDish(row));
    }

    @Override
    public boolean replace(Dish dish) {
        int changed = dsl.update(DISHES)
                .set(DISHES.NAME, dish.name())
                .set(DISHES.PRICE_NAIRA, dish.priceNaira())
                .set(DISHES.AVAILABLE, dish.available())
                .set(DISHES.PORTIONS_LEFT, dish.portionsLeft())
                .where(DISHES.ID.eq(dish.id()))
                .execute();
        return changed == 1;
    }

    @Override
    public boolean remove(long dishId) {
        try {
            int changed = dsl.deleteFrom(DISHES)
                    .where(DISHES.ID.eq(dishId))
                    .execute();
            return changed == 1;
        } catch (DataIntegrityViolationException ex) {
            throw new DishHasOrdersException();
        }
    }
}
