package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.shared.Envelope;
import java.util.Map;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Min;
import org.springframework.validation.annotation.Validated;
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
@Validated
public class MenuController {

    private final MenuService menuService;

    public MenuController(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping
    public Envelope<List<Dish>> listMenu(@RequestParam(required = false) Boolean available,
                                         @RequestParam(required = false) @Min(1) Integer maxPrice) {
        List<Dish> dishes = menuService.list(available, maxPrice);
        return new Envelope<>(dishes, Map.of("count", dishes.size()));
    }

    @GetMapping("/specials")
    public Envelope<List<Dish>> specials() {
        List<Dish> dishes = menuService.specials();
        return new Envelope<>(dishes, Map.of("count", dishes.size()));
    }

    @GetMapping("/{dishId}")
    public Envelope<Dish> getDish(@PathVariable long dishId) {
        return new Envelope<>(menuService.getOrThrow(dishId), null);
    }

    @PostMapping
    public ResponseEntity<Envelope<Dish>> addDish(@Valid @RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(new Envelope<>(dish, null));
    }

    @PatchMapping("/{dishId}")
    public Envelope<Dish> changeDish(@PathVariable long dishId, @Valid @RequestBody DishChanges changes) {
        return new Envelope<>(menuService.change(dishId, changes), null);
    }

    @DeleteMapping("/{dishId}")
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }

    @PostMapping("/{dishId}/restock")
    public Envelope<Dish> restock(@PathVariable long dishId, @Valid @RequestBody Restock input) {
        return new Envelope<>(menuService.restock(dishId, input.add()), null);
    }

    @PostMapping("/restock")
    public Envelope<List<Dish>> restockMany(@Valid @RequestBody RestockBatch input) {
        List<Dish> dishes = menuService.restockMany(input.items());
        return new Envelope<>(dishes, Map.of("count", dishes.size()));
    }
}
