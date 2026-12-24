package com.mamaput.mamaput.menu;

import java.util.List;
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

@RestController
@RequestMapping("/menu")
public class MenuController {

    private final MenuService menuService;

    public MenuController(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping
    public List<Dish> listMenu(@RequestParam(required = false) Boolean available) {
        return menuService.list(available);
    }

    @GetMapping("/specials")
    public List<Dish> specials() {
        return menuService.specials();
    }

    @GetMapping("/{dishId}")
    public Dish getDish(@PathVariable long dishId) {
        return menuService.getOrThrow(dishId);
    }

    @PostMapping
    public ResponseEntity<Dish> addDish(@RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(dish);
    }

    @PatchMapping("/{dishId}")
    public Dish changeDish(@PathVariable long dishId, @RequestBody DishChanges changes) {
        return menuService.change(dishId, changes);
    }

    @DeleteMapping("/{dishId}")
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }
}
