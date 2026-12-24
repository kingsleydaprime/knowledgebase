package com.mamaput.mamaput;

import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class MenuController {

    @GetMapping("/")
    public Map<String, String> openShop() {
        return Map.of("message", "Mama Put is open!");
    }

    @GetMapping("/menu")
    public List<Dish> listMenu() {
        return List.of(
                new Dish(1, "Jollof rice", 1500, true),
                new Dish(2, "Beans and plantain", 1200, true));
    }
}
