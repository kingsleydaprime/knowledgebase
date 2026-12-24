package com.mamaput.mamaput.menu.v2;

import java.io.IOException;
import org.springframework.http.MediaType;
import org.springframework.web.multipart.MultipartFile;
import com.mamaput.mamaput.menu.PhotoService;
import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.DishChanges;
import com.mamaput.mamaput.menu.DishV2View;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.menu.NewDishV2;
import com.mamaput.mamaput.menu.Restock;
import com.mamaput.mamaput.menu.RestockBatch;
import com.mamaput.mamaput.menu.ViewPick;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.Page;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.Map;
import java.util.Optional;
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

@Tag(name = "Menu")
@RestController
@RequestMapping("/v2/menu")
@Validated
public class MenuV2Controller {

    private static final String MOUNT = "/v2/menu";

    private final MenuService menuService;
    private final PhotoService photoService;
    private final Policy policy;

    public MenuV2Controller(MenuService menuService, PhotoService photoService, Policy policy) {
        this.menuService = menuService;
        this.photoService = photoService;
        this.policy = policy;
    }

    @GetMapping
    public Envelope<List<?>> listMenu(Optional<AuthUser> currentUser,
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
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        List<?> data = result.items().stream()
                .map(dish -> ViewPick.pick(DishV2View.of(dish, forKitchen), query.fields()))
                .toList();
        int totalPages = (int) ((result.total() + limit - 1) / limit);
        return new Envelope<>(data, Map.of(
                "page", page, "limit", limit,
                "total", result.total(), "totalPages", totalPages));
    }

    @GetMapping("/specials")
    public Envelope<List<DishV2View>> specials(Optional<AuthUser> currentUser) {
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        List<DishV2View> data = menuService.specials().stream().map(dish -> DishV2View.of(dish, forKitchen)).toList();
        return new Envelope<>(data, Map.of("count", data.size()));
    }

    @Operation(summary = "Get one dish")
    @GetMapping("/{dishId}")
    public Envelope<DishV2View> getDish(Optional<AuthUser> currentUser, @PathVariable long dishId) {
        boolean forKitchen = policy.can(currentUser, Action.MENU_WRITE);
        return new Envelope<>(DishV2View.of(menuService.getOrThrow(dishId), forKitchen), null);
    }

    @PostMapping
    @RequiresPermission(Action.MENU_WRITE)
    public ResponseEntity<Envelope<DishV2View>> addDish(@Valid @RequestBody NewDishV2 input) {
        Dish dish = menuService.add(input.toNewDish());
        return ResponseEntity.status(201)
                .header("Location", MOUNT + "/" + dish.id())
                .body(new Envelope<>(DishV2View.of(dish, true), null));
    }

    @PostMapping("/restock")
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<List<DishV2View>> restockMany(@Valid @RequestBody RestockBatch input) {
        List<DishV2View> updated = menuService.restockMany(input.items()).stream()
                .map(dish -> DishV2View.of(dish, true)).toList();
        return new Envelope<>(updated, Map.of("count", updated.size()));
    }

    @PostMapping("/{dishId}/restock")
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<DishV2View> restock(@PathVariable long dishId, @Valid @RequestBody Restock input) {
        return new Envelope<>(DishV2View.of(menuService.restock(dishId, input.add()), true), null);
    }

    @PostMapping(path = "/{dishId}/photo", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<DishV2View> setPhoto(@PathVariable long dishId,
                                          @RequestParam MultipartFile photo) throws IOException {
        return new Envelope<>(DishV2View.of(photoService.setPhoto(dishId, photo.getBytes()), true), null);
    }

    @PatchMapping("/{dishId}")
    @RequiresPermission(Action.MENU_WRITE)
    public Envelope<DishV2View> changeDish(@PathVariable long dishId, @Valid @RequestBody DishChanges changes) {
        return new Envelope<>(DishV2View.of(menuService.change(dishId, changes), true), null);
    }

    @DeleteMapping("/{dishId}")
    @RequiresPermission(Action.MENU_WRITE)
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }
}
