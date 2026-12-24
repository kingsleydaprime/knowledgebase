package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.Page;
import java.util.List;
import org.springframework.stereotype.Service;

@Service
public class MenuService {

    private final MenuRepository menuRepository;

    public MenuService(MenuRepository menuRepository) {
        this.menuRepository = menuRepository;
    }

    public Page<Dish> list(ListMenuQuery query) {
        return menuRepository.list(query);
    }

    public List<Dish> specials() {
        return menuRepository.list().stream()
                .filter(dish -> dish.priceNaira() < 1500)
                .toList();
    }

    public Dish getOrThrow(long dishId) {
        return menuRepository.findById(dishId)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }

    public Dish add(NewDish input) {
        return menuRepository.create(input.name(), input.priceNaira(), input.portionsLeft());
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
        return updated;
    }

    public void remove(long dishId) {
        getOrThrow(dishId);
        menuRepository.remove(dishId);
    }

    public Dish restock(long dishId, int add) {
        if (add == 0) {
            throw new BadRestockException();
        }
        return menuRepository.restock(dishId, add)
                .orElseThrow(() -> new DishNotFoundException(dishId));
    }

    public List<Dish> restockMany(List<RestockItem> items) {
        if (items.stream().anyMatch(item -> item.add() == 0)) {
            throw new BadRestockException();
        }
        return menuRepository.restockMany(items);
    }
}
