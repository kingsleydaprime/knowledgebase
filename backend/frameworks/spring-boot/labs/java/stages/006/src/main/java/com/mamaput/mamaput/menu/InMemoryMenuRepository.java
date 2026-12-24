package com.mamaput.mamaput.menu;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Repository;

@Repository
public class InMemoryMenuRepository implements MenuRepository {

    private final List<Dish> dishes = new ArrayList<>();
    private long nextId = 4;

    public InMemoryMenuRepository() {
        dishes.add(new Dish(1, "Jollof rice", 1500, true));
        dishes.add(new Dish(2, "Beans and plantain", 1200, true));
        dishes.add(new Dish(3, "Pounded yam and egusi", 2500, false));
    }

    public synchronized List<Dish> list() {
        return List.copyOf(dishes);
    }

    public synchronized Optional<Dish> findById(long dishId) {
        return dishes.stream().filter(dish -> dish.id() == dishId).findFirst();
    }

    public synchronized Dish create(String name, int priceNaira) {
        Dish dish = new Dish(nextId++, name, priceNaira, true);
        dishes.add(dish);
        return dish;
    }

    public synchronized boolean replace(Dish dish) {
        for (int i = 0; i < dishes.size(); i++) {
            if (dishes.get(i).id() == dish.id()) {
                dishes.set(i, dish);
                return true;
            }
        }
        return false;
    }

    public synchronized boolean remove(long dishId) {
        return dishes.removeIf(dish -> dish.id() == dishId);
    }
}
