package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** Calls the service directly. So this is what we still have if the filter and its table fail us. */
@SpringBootTest
@ActiveProfiles("postgres")
class RepeatedOrderTest {

    @Autowired
    OrdersService orders;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    long dishId;

    @BeforeEach
    void addAdaAndADish() {
        ada = new AuthUser(jdbc.queryForObject("INSERT INTO users (email, name, password_hash) "
                + "VALUES ('ada@repeat.test', 'Ada', 'x') RETURNING id", Long.class), Role.CUSTOMER);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Repeat test rice', 1000, 10) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE id = ?", ada.id());
    }

    private int portionsLeft() {
        return jdbc.queryForObject("SELECT portions_left FROM dishes WHERE id = ?", Integer.class, dishId);
    }

    @Test
    void theSameKeyGivesTheSameOrder() {
        Order first = orders.place(ada, new PlaceOrder(dishId, 2), "slip-0007");
        jdbc.update("UPDATE dishes SET available = false WHERE id = ?", dishId);   // sold out since then
        assertEquals(first, orders.place(ada, new PlaceOrder(dishId, 2), "slip-0007"));
        assertEquals(8, portionsLeft());
    }

    @Test
    void eightAtOnceMakeOneOrder() throws Exception {
        List<Future<Order>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(8)) {
            for (int i = 0; i < 8; i++) {
                answers.add(threads.submit(() -> orders.place(ada, new PlaceOrder(dishId, 1), "slip-0008")));
            }
        }
        Set<Long> ids = new HashSet<>();
        for (Future<Order> answer : answers) {
            try {
                ids.add(answer.get().id());
            } catch (ExecutionException ex) {
                assertEquals(BusyTryAgainException.class, ex.getCause().getClass());   // tried three times, then gave up
            }
        }
        assertEquals(1, ids.size());
        assertEquals(9, portionsLeft());
    }
}
