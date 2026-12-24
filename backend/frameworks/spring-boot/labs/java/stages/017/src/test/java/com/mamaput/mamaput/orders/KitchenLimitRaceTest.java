package com.mamaput.mamaput.orders;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import javax.sql.DataSource;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;

@SpringBootTest
class KitchenLimitRaceTest {

    @Autowired
    DataSource dataSource;

    @Autowired
    JdbcTemplate jdbc;

    long dishId;

    @BeforeEach
    void addADish() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Race test rice', 1000, 10) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
    }

    @Test
    void serializableRefusesTheSecondOrder() throws Exception {
        try (Connection ada = dataSource.getConnection();
             Connection bayo = dataSource.getConnection()) {
            ada.setAutoCommit(false);
            bayo.setAutoCommit(false);
            ada.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            bayo.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
            try (Statement s1 = ada.createStatement(); Statement s2 = bayo.createStatement()) {
                assertEquals(platesWaiting(s1), platesWaiting(s2));   // both have now counted
                s1.executeUpdate(insertOrder());
                ada.commit();
                // Bayo's insert or his commit is refused: Postgres may notice at either one.
                SQLException refused = assertThrows(SQLException.class, () -> {
                    s2.executeUpdate(insertOrder());
                    bayo.commit();
                });
                assertEquals("40001", refused.getSQLState());
            }
            bayo.rollback();
        }
    }

    private String insertOrder() {
        return "INSERT INTO orders (dish_id, quantity, total_naira) VALUES (" + dishId + ", 2, 2000)";
    }

    private int platesWaiting(Statement statement) throws SQLException {
        var rs = statement.executeQuery(
                "SELECT coalesce(sum(quantity), 0) FROM orders WHERE status = 'pending'");
        rs.next();
        return rs.getInt(1);
    }
}
