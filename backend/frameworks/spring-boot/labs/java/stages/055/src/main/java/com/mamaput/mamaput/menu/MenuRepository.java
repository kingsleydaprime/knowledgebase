package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.Page;
import java.util.List;
import java.util.Optional;
import java.util.Set;

public interface MenuRepository {

    List<Dish> list();

    Optional<Dish> findById(long dishId);

    /** Those of these dishes that exist, in any order. */
    List<Dish> findByIds(Set<Long> dishIds);

    Dish create(String name, int priceNaira, int portionsLeft);

    boolean replace(Dish dish);

    boolean remove(long dishId);

    Optional<Dish> restock(long dishId, int add);

    /** The dish with its new photo, or empty if there's no such dish. */
    Optional<Dish> setPhoto(long dishId, String photo);

    /** For the dish that still shows this photo. If it has a newer one by now, nothing changes. */
    void swapPhoto(String oldPhoto, String newPhoto);

    /** Every restock in the list, or none of them. */
    List<Dish> restockMany(List<RestockItem> items);

    Page<Dish> list(ListMenuQuery query);
}
