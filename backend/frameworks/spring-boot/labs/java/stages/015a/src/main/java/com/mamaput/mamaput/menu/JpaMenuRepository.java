package com.mamaput.mamaput.menu;

import java.util.List;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Repository;

@Repository
@Profile("jpa")
public class JpaMenuRepository implements MenuRepository {

    private final JpaDishRepository dishes;

    public JpaMenuRepository(JpaDishRepository dishes) {
        this.dishes = dishes;
    }

    @Override
    public List<Dish> list() {
        return dishes.findAll(Sort.by("id")).stream()
                .map(DishEntity::toDish)
                .toList();
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        return dishes.findById(dishId).map(DishEntity::toDish);
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        DishEntity entity = new DishEntity(name, priceNaira, true, portionsLeft);
        return dishes.save(entity).toDish();
    }

    @Override
    public boolean replace(Dish dish) {
        return dishes.findById(dish.id()).map(entity -> {
            entity.setName(dish.name());
            entity.setPriceNaira(dish.priceNaira());
            entity.setAvailable(dish.available());
            entity.setPortionsLeft(dish.portionsLeft());
            return dishes.save(entity).toDish();
        }).isPresent();
    }

    @Override
    public boolean remove(long dishId) {
        if (!dishes.existsById(dishId)) {
            return false;
        }
        try {
            dishes.deleteById(dishId);
            return true;
        } catch (DataIntegrityViolationException ex) {
            throw new DishHasOrdersException();
        }
    }
}
