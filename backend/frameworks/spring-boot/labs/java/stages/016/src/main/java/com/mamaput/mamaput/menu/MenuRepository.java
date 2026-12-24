package com.mamaput.mamaput.menu;

import java.util.List;
import java.util.Optional;

public interface MenuRepository {

    List<Dish> list();

    Optional<Dish> findById(long dishId);

    Dish create(String name, int priceNaira, int portionsLeft);

    boolean replace(Dish dish);

    boolean remove(long dishId);

    Optional<Dish> restock(long dishId, int add);
}
