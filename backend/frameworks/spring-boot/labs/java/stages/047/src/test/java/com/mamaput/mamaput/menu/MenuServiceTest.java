package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.Cache;
import java.time.Duration;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;
import org.junit.jupiter.api.Test;
import tools.jackson.core.type.TypeReference;

class MenuServiceTest {

    /** Forgets only when somebody says that something changed. */
    private static class PatientCache implements Cache {
        private final Map<String, Object> copies = new HashMap<>();

        @Override
        @SuppressWarnings("unchecked")
        public <T> T get(String group, String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
            return (T) copies.computeIfAbsent(key, missing -> load.get());
        }

        @Override
        public void changed(String group) {
            copies.clear();
        }
    }

    @Test
    void aNewPriceDoesNotBringSoldPlatesBack() {
        InMemoryMenuRepository repository = new InMemoryMenuRepository();
        MenuService service = new MenuService(repository, new PatientCache());
        long id = service.add(new NewDish("Cache test rice", 1500, 20)).id();
        assertEquals(20, service.show(id).portionsLeft());   // now there's a copy that says 20
        repository.restock(id, -15);                          // 15 plates are sold

        service.change(id, new DishChanges(null, 2000, null, null));
        assertEquals(5, repository.findById(id).orElseThrow().portionsLeft());
    }

    @Test
    void everyChangeShowsAtOnce() {
        PatientCache cache = new PatientCache();
        MenuService service = new MenuService(new InMemoryMenuRepository(), cache);
        long id = service.add(new NewDish("Cache test rice", 1500, 20)).id();
        Map<String, Runnable> changes = Map.of(
                "add", () -> service.add(new NewDish("Cache test beans", 900, 5)),
                "change", () -> service.change(id, new DishChanges(null, 2000, null, null)),
                "restock", () -> service.restock(id, 5),
                "restock many", () -> service.restockMany(List.of(new RestockItem(id, 5))),
                "remove", () -> service.remove(id));
        for (String name : List.of("add", "change", "restock", "restock many", "remove")) {
            service.show(1);
            assertEquals(1, cache.copies.size());
            changes.get(name).run();
            assertEquals(0, cache.copies.size(), name);
        }
    }
}
