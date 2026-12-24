package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class LastPlatesTest {

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    long dishId;

    @BeforeEach
    void cookFivePlates() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Last plates rice', 1000, 5) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    /** One customer who doesn't give up when the kitchen says "busy, try again". */
    private String orderOnePlate(AuthUser customer) {
        while (true) {
            try {
                orders.place(customer, new PlaceOrder(dishId, 1), UUID.randomUUID().toString());
                return "got it";
            } catch (BusyTryAgainException ex) {
                // try again
            } catch (RuntimeException ex) {
                return ex.getClass().getSimpleName();
            }
        }
    }

    @Test
    void twentyCustomersShareFivePlates() throws Exception {
        List<Future<String>> answers = new ArrayList<>();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                AuthUser customer = testUsers.add(Role.CUSTOMER);
                answers.add(threads.submit(() -> orderOnePlate(customer)));
            }
        }
        List<String> sorted = new ArrayList<>();
        for (Future<String> answer : answers) {
            sorted.add(answer.get());
        }
        sorted.sort(null);

        List<String> expected = new ArrayList<>();
        for (int i = 0; i < 20; i++) {
            expected.add(i < 15 ? "NotEnoughPortionsException" : "got it");
        }
        assertEquals(expected, sorted);
        assertEquals(0, jdbc.queryForObject("SELECT portions_left FROM dishes WHERE id = ?", Integer.class, dishId));
    }
}
