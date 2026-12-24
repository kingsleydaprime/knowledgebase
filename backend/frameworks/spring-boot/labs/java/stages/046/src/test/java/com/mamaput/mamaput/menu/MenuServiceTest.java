package com.mamaput.mamaput.menu;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.Cache;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;
import java.util.function.Supplier;
import org.junit.jupiter.api.Test;
import tools.jackson.core.type.TypeReference;

class MenuServiceTest {

    /** A cache that never forgets: every copy is as old as it can be. */
    private static class StaleCache implements Cache {
        private final Map<String, Object> copies = new HashMap<>();

        @Override
        @SuppressWarnings("unchecked")
        public <T> T get(String key, Duration keepFor, TypeReference<T> type, Supplier<T> load) {
            return (T) copies.computeIfAbsent(key, missing -> load.get());
        }
    }

    @Test
    void aNewPriceDoesNotBringSoldPlatesBack() {
        InMemoryMenuRepository repository = new InMemoryMenuRepository();
        MenuService service = new MenuService(repository, new StaleCache());
        long id = service.add(new NewDish("Cache test rice", 1500, 20)).id();
        assertEquals(20, service.show(id).portionsLeft());   // now there's a copy that says 20
        repository.restock(id, -15);                          // 15 plates are sold

        service.change(id, new DishChanges(null, 2000, null, null));
        assertEquals(5, repository.findById(id).orElseThrow().portionsLeft());
    }
}
