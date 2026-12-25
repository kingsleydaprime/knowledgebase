package com.mamaput.mamaput.menu;

import java.util.Comparator;
import com.mamaput.mamaput.shared.Page;
import org.springframework.context.annotation.Profile;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryMenuRepository implements MenuRepository {

    private final List<Dish> dishes = new ArrayList<>();
    private long nextId = 4;

    public InMemoryMenuRepository() {
        dishes.add(new Dish(1, "Jollof rice", 1500, true, 40, null));
        dishes.add(new Dish(2, "Beans and plantain", 1200, true, 25, null));
        dishes.add(new Dish(3, "Pounded yam and egusi", 2500, false, 0, null));
    }

    public synchronized List<Dish> list() {
        return List.copyOf(dishes);
    }

    public synchronized Optional<Dish> findById(long dishId) {
        return dishes.stream().filter(dish -> dish.id() == dishId).findFirst();
    }

    public synchronized List<Dish> findByIds(Set<Long> dishIds) {
        return dishes.stream().filter(dish -> dishIds.contains(dish.id())).toList();
    }

    public synchronized Dish create(String name, int priceNaira, int portionsLeft) {
        Dish dish = new Dish(nextId++, name, priceNaira, true, portionsLeft, null);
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

    public synchronized Optional<Dish> restock(long dishId, int add) {
        Optional<Dish> found = findById(dishId);
        if (found.isEmpty()) {
            return Optional.empty();
        }
        Dish dish = found.get();
        if (dish.portionsLeft() + add < 0) {
            throw new RestockBelowZeroException();
        }
        Dish updated = new Dish(dish.id(), dish.name(), dish.priceNaira(),
                dish.available(), dish.portionsLeft() + add, dish.photo());
        replace(updated);
        return Optional.of(updated);
    }

    public synchronized Optional<Dish> setPhoto(long dishId, String photo) {
        return findById(dishId).map(dish -> {
            Dish updated = new Dish(dish.id(), dish.name(), dish.priceNaira(),
                    dish.available(), dish.portionsLeft(), photo);
            replace(updated);
            return updated;
        });
    }

    public synchronized void swapPhoto(String oldPhoto, String newPhoto) {
        List.copyOf(dishes).stream().filter(dish -> oldPhoto.equals(dish.photo()))
                .forEach(dish -> setPhoto(dish.id(), newPhoto));
    }

    public synchronized List<Dish> restockMany(List<RestockItem> items) {
        List<Dish> before = List.copyOf(dishes);
        try {
            List<Dish> updated = new ArrayList<>();
            for (RestockItem item : items) {
                updated.add(restock(item.dishId(), item.add())
                        .orElseThrow(() -> new DishNotFoundException(item.dishId())));
            }
            return updated;
        } catch (RuntimeException ex) {
            dishes.clear();
            dishes.addAll(before);
            throw ex;
        }
    }

    public synchronized Page<Dish> list(ListMenuQuery query) {
        List<Dish> matching = dishes.stream()
                .filter(dish -> query.available() == null || dish.available() == query.available())
                .filter(dish -> query.minPrice() == null || dish.priceNaira() >= query.minPrice())
                .filter(dish -> query.maxPrice() == null || dish.priceNaira() <= query.maxPrice())
                .filter(dish -> query.q() == null
                        || dish.name().toLowerCase().contains(query.q().toLowerCase()))
                .sorted(orderOf(query.sort()))
                .toList();
        List<Dish> items = matching.stream()
                .skip((long) (query.page() - 1) * query.limit())
                .limit(query.limit())
                .toList();
        return new Page<>(items, matching.size());
    }

    private static Comparator<Dish> orderOf(List<SortSpec> sort) {
        Comparator<Dish> order = null;
        for (SortSpec step : sort) {
            Comparator<Dish> next = switch (step.field()) {
                case "name" -> Comparator.comparing(Dish::name);
                case "priceNaira" -> Comparator.comparing(Dish::priceNaira);
                default -> Comparator.comparing(Dish::id);   // createdAt: dishes are added in id order
            };
            if (step.descending()) {
                next = next.reversed();
            }
            order = order == null ? next : order.thenComparing(next);
        }
        return order.thenComparing(Dish::id);
    }
}
