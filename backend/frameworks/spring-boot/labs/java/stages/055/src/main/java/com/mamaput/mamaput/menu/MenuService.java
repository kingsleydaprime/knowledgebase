package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.Cache;
import com.mamaput.mamaput.shared.Page;
import java.time.Duration;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;
import org.springframework.stereotype.Service;
import tools.jackson.core.type.TypeReference;

@Service
public class MenuService {

    private static final Duration KEEP_FOR = Duration.ofSeconds(10);
    private static final TypeReference<Page<Dish>> PAGE = new TypeReference<>() { };
    private static final TypeReference<Dish> DISH = new TypeReference<>() { };

    private final MenuRepository menuRepository;
    private final Cache cache;

    public MenuService(MenuRepository menuRepository, Cache cache) {
        this.menuRepository = menuRepository;
        this.cache = cache;
    }

    public Page<Dish> list(ListMenuQuery query) {
        return cache.get("menu", "list:" + query, KEEP_FOR, PAGE, () -> menuRepository.list(query));
    }

    public List<Dish> specials() {
        return menuRepository.list().stream()
                .filter(dish -> dish.priceNaira() < 1500)
                .toList();
    }

    /** For looking. The answer may be some seconds old. */
    public Dish show(long dishId) {
        return cache.get("menu", "dish:" + dishId, KEEP_FOR, DISH, () -> getOrThrow(dishId));
    }

    /** For looking at many at once: one question to the database, however many there are. */
    public Map<Long, Dish> showAll(Set<Long> dishIds) {
        return menuRepository.findByIds(dishIds).stream().collect(Collectors.toMap(Dish::id, dish -> dish));
    }

    /** For deciding. This one always asks the database. */
    public Dish getOrThrow(long dishId) {
        return menuRepository.findById(dishId)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }

    public Dish add(NewDish input) {
        Dish dish = menuRepository.create(input.name(), input.priceNaira(), input.portionsLeft());
        cache.changed("menu");
        return dish;
    }

    public Dish change(long dishId, DishChanges changes) {
        Dish current = getOrThrow(dishId);
        Dish updated = new Dish(
                current.id(),
                changes.name() != null ? changes.name() : current.name(),
                changes.priceNaira() != null ? changes.priceNaira() : current.priceNaira(),
                changes.available() != null ? changes.available() : current.available(),
                changes.portionsLeft() != null ? changes.portionsLeft() : current.portionsLeft(),
                current.photo());
        menuRepository.replace(updated);
        cache.changed("menu");
        return updated;
    }

    public void remove(long dishId) {
        getOrThrow(dishId);
        menuRepository.remove(dishId);
        cache.changed("menu");
    }

    public Dish restock(long dishId, int add) {
        if (add == 0) {
            throw new BadRestockException();
        }
        Dish dish = menuRepository.restock(dishId, add)
                .orElseThrow(() -> new DishNotFoundException(dishId));
        cache.changed("menu");
        return dish;
    }

    public List<Dish> restockMany(List<RestockItem> items) {
        if (items.stream().anyMatch(item -> item.add() == 0)) {
            throw new BadRestockException();
        }
        List<Dish> dishes = menuRepository.restockMany(items);
        cache.changed("menu");
        return dishes;
    }
}
