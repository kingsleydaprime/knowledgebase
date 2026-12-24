package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.menu.DishEntity;
import com.mamaput.mamaput.menu.JpaDishRepository;
import jakarta.persistence.EntityManager;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;
import org.hibernate.LazyInitializationException;
import org.hibernate.SessionFactory;
import org.hibernate.stat.Statistics;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.data.domain.Sort;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;

@SpringBootTest(properties = "spring.jpa.properties.hibernate.generate_statistics=true")
@ActiveProfiles("jpa")
@Transactional
class KitchenListCountTest {

    @Autowired
    private JpaOrderRepository orders;
    @Autowired
    private JpaDishRepository dishes;
    @Autowired
    private EntityManager entityManager;

    private Statistics statistics;

    @BeforeEach
    void fiftyOrdersForFiftyDishes() {
        orders.deleteAllInBatch();
        for (int i = 1; i <= 50; i++) {
            DishEntity dish = dishes.save(new DishEntity("Dish " + i, 1000, true, 10));
            orders.save(new OrderEntity(dish, 1, 1000));
        }
        startCounting();
    }

    private void startCounting() {
        entityManager.flush();
        entityManager.clear();
        statistics = entityManager.getEntityManagerFactory()
                .unwrap(SessionFactory.class).getStatistics();
        statistics.clear();
    }

    @Test
    void lazyInALoop() {
        lazyLoop();
        assertEquals(51, statistics.getPrepareStatementCount());
    }

    @Test
    void lazyInALoopWithOneDish() {
        DishEntity jollof = dishes.save(new DishEntity("Jollof", 1000, true, 10));
        orders.deleteAllInBatch();
        for (int i = 1; i <= 50; i++) {
            orders.save(new OrderEntity(jollof, 1, 1000));
        }
        startCounting();
        lazyLoop();
        assertEquals(2, statistics.getPrepareStatementCount());
    }

    private void lazyLoop() {
        for (OrderEntity order : orders.findAll(Sort.by("id"))) {
            order.getDish().getName();
        }
    }

    @Test
    void twoSteps() {
        List<OrderEntity> page = orders.findAll(Sort.by("id"));
        Map<Long, String> names = dishes.findAllById(
                        page.stream().map(order -> order.getDish().getId()).distinct().toList())
                .stream().collect(Collectors.toMap(DishEntity::getId, DishEntity::getName));
        assertEquals(50, names.size());
        assertEquals(2, statistics.getPrepareStatementCount());
    }

    @Test
    void joinFetch() {
        for (OrderEntity order : orders.findAllWithDish()) {
            order.getDish().getName();
        }
        assertEquals(1, statistics.getPrepareStatementCount());
    }

    @Test
    void lazyOutsideTheTransaction() {
        OrderEntity order = orders.findAll().getFirst();
        entityManager.clear();
        assertThrows(LazyInitializationException.class, () -> order.getDish().getName());
    }
}
