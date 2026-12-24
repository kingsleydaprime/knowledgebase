package com.mamaput.mamaput.menu;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.tags.Tag;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.Page;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.Map;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@Deprecated
@Tag(name = "Menu")
@RestController
@RequestMapping("/menu")
@Validated
public class MenuController {

    private final MenuService menuService;

    public MenuController(MenuService menuService) {
        this.menuService = menuService;
    }

    private Object present(HttpServletRequest request, Dish dish) {
        return "2".equals(request.getAttribute("apiVersion")) ? DishV2View.of(dish) : DishV1View.of(dish);
    }

    @GetMapping
    public Envelope<List<?>> listMenu(HttpServletRequest request,
            @RequestParam(defaultValue = "1") @Min(1) @Max(10_000) int page,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @RequestParam(required = false) Boolean available,
            @RequestParam(required = false) @Min(0) Integer minPrice,
            @RequestParam(required = false) @Min(0) Integer maxPrice,
            @RequestParam(required = false) @Size(max = 50) String q,
            @RequestParam(defaultValue = "name") String sort,
            @RequestParam(required = false) String fields) {
        ListMenuQuery query = ListMenuQuery.of(page, limit, available, minPrice, maxPrice, q, sort, fields);
        Page<Dish> result = menuService.list(query);
        List<?> data = result.items().stream()
                .map(dish -> ViewPick.pick(present(request, dish), query.fields()))
                .toList();
        int totalPages = (int) ((result.total() + limit - 1) / limit);
        return new Envelope<>(data, Map.of(
                "page", page, "limit", limit,
                "total", result.total(), "totalPages", totalPages));
    }

    @GetMapping("/specials")
    public Envelope<List<Object>> specials(HttpServletRequest request) {
        List<Object> data = menuService.specials().stream().map(dish -> present(request, dish)).toList();
        return new Envelope<>(data, Map.of("count", data.size()));
    }

    @GetMapping("/{dishId}")
    public Envelope<Object> getDish(HttpServletRequest request, @PathVariable long dishId) {
        return new Envelope<>(present(request, menuService.getOrThrow(dishId)), null);
    }

    @PostMapping
    @RequiresPermission(Action.MENU_WRITE)
    public ResponseEntity<Envelope<Object>> addDish(HttpServletRequest request, @Valid @RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", "/menu/" + dish.id())
                .body(new Envelope<>(present(request, dish), null));
    }

    @PostMapping("/restock")
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<List<Object>> restockMany(HttpServletRequest request, @Valid @RequestBody RestockBatch input) {
        List<Object> updated = menuService.restockMany(input.items()).stream()
                .map(dish -> present(request, dish)).toList();
        return new Envelope<>(updated, Map.of("count", updated.size()));
    }

    @PostMapping("/{dishId}/restock")
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<Object> restock(HttpServletRequest request, @PathVariable long dishId, @Valid @RequestBody Restock input) {
        return new Envelope<>(present(request, menuService.restock(dishId, input.add())), null);
    }

    @PatchMapping("/{dishId}")
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<Object> changeDish(HttpServletRequest request, @PathVariable long dishId, @Valid @RequestBody DishChanges changes) {
        return new Envelope<>(present(request, menuService.change(dishId, changes)), null);
    }

    @DeleteMapping("/{dishId}")
    @RequiresPermission(Action.MENU_WRITE)
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }
}
