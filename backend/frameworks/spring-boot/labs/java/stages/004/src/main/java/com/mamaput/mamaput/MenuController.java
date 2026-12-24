package com.mamaput.mamaput;

import java.util.ArrayList;
import java.util.List;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

@RestController
@RequestMapping("/menu")
public class MenuController {

    public record NewDish(String name, int priceNaira) {
    }

    public record DishChanges(String name, Integer priceNaira, Boolean available) {
    }

    private final List<Dish> dishes = new ArrayList<>(List.of(
            new Dish(1, "Jollof rice", 1500, true),
            new Dish(2, "Beans and plantain", 1200, true),
            new Dish(3, "Pounded yam and egusi", 2500, false)));
    private long nextId = 4;

    private Dish findDish(long dishId) {
        return dishes.stream()
                .filter(dish -> dish.id() == dishId)
                .findFirst()
                .orElseThrow(() -> new ResponseStatusException(
                        HttpStatus.NOT_FOUND, "Dish not found"));
    }

    @GetMapping
    public synchronized List<Dish> listMenu(@RequestParam(required = false) Boolean available) {
        if (available == null) {
            return List.copyOf(dishes);
        }
        return dishes.stream()
                .filter(dish -> dish.available() == available)
                .toList();
    }

    @GetMapping("/{dishId}")
    public synchronized Dish getDish(@PathVariable long dishId) {
        return findDish(dishId);
    }

    @PostMapping
    public synchronized ResponseEntity<Dish> addDish(@RequestBody NewDish input) {
        Dish dish = new Dish(nextId++, input.name(), input.priceNaira(), true);
        dishes.add(dish);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(dish);
    }

    @PatchMapping("/{dishId}")
    public synchronized Dish changeDish(@PathVariable long dishId,
                                        @RequestBody DishChanges changes) {
        for (int i = 0; i < dishes.size(); i++) {
            Dish current = dishes.get(i);
            if (current.id() == dishId) {
                Dish updated = new Dish(
                        current.id(),
                        changes.name() != null ? changes.name() : current.name(),
                        changes.priceNaira() != null ? changes.priceNaira() : current.priceNaira(),
                        changes.available() != null ? changes.available() : current.available());
                dishes.set(i, updated);
                return updated;
            }
        }
        throw new ResponseStatusException(HttpStatus.NOT_FOUND, "Dish not found");
    }

    @DeleteMapping("/{dishId}")
    public synchronized ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        dishes.remove(findDish(dishId));
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/specials")
    public synchronized List<Dish> specials() {
        return dishes.stream()
                .filter(dish -> dish.priceNaira() < 1500)
                .toList();
    }
}
