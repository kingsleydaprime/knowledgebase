package com.mamaput.mamaput.menu;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgMenuRepository implements MenuRepository {

    private static final String COLUMNS = "id, name, price_naira, available, portions_left";

    private final NamedParameterJdbcTemplate jdbc;

    public PgMenuRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    static Dish toDish(ResultSet rs) throws SQLException {
        return new Dish(
                rs.getLong("id"),
                rs.getString("name"),
                rs.getInt("price_naira"),
                rs.getBoolean("available"),
                rs.getInt("portions_left"));
    }

    @Override
    public List<Dish> list() {
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM dishes ORDER BY id",
                Map.of(),
                (rs, rowNum) -> toDish(rs));
    }

    @Override
    public Optional<Dish> findById(long dishId) {
        List<Dish> rows = jdbc.query(
                "SELECT " + COLUMNS + " FROM dishes WHERE id = :id",
                Map.of("id", dishId),
                (rs, rowNum) -> toDish(rs));
        return rows.stream().findFirst();
    }

    @Override
    public Dish create(String name, int priceNaira, int portionsLeft) {
        return jdbc.queryForObject(
                "INSERT INTO dishes (name, price_naira, available, portions_left) "
                        + "VALUES (:name, :priceNaira, true, :portionsLeft) "
                        + "RETURNING " + COLUMNS,
                Map.of("name", name, "priceNaira", priceNaira, "portionsLeft", portionsLeft),
                (rs, rowNum) -> toDish(rs));
    }

    @Override
    public boolean replace(Dish dish) {
        int changed = jdbc.update(
                "UPDATE dishes SET name = :name, price_naira = :priceNaira, "
                        + "available = :available, portions_left = :portionsLeft WHERE id = :id",
                Map.of("name", dish.name(),
                        "priceNaira", dish.priceNaira(),
                        "available", dish.available(),
                        "portionsLeft", dish.portionsLeft(),
                        "id", dish.id()));
        return changed == 1;
    }

    @Override
    public boolean remove(long dishId) {
        try {
            int changed = jdbc.update(
                    "DELETE FROM dishes WHERE id = :id",
                    Map.of("id", dishId));
            return changed == 1;
        } catch (DataIntegrityViolationException ex) {
            if ("23503".equals(sqlStateOf(ex))) {
                throw new DishHasOrdersException();
            }
            throw ex;
        }
    }

    private static String sqlStateOf(Throwable thrown) {
        for (Throwable cause = thrown; cause != null; cause = cause.getCause()) {
            if (cause instanceof SQLException sql && sql.getSQLState() != null) {
                return sql.getSQLState();
            }
        }
        return null;
    }

    @Override
    public Optional<Dish> restock(long dishId, int add) {
        try {
            List<Dish> rows = jdbc.query(
                    "UPDATE dishes SET portions_left = portions_left + :add WHERE id = :dishId "
                            + "RETURNING " + COLUMNS,
                    Map.of("dishId", dishId, "add", add),
                    (rs, rowNum) -> toDish(rs));
            return rows.stream().findFirst();
        } catch (DataIntegrityViolationException ex) {
            if ("23514".equals(sqlStateOf(ex))) {
                throw new RestockBelowZeroException();
            }
            throw ex;
        }
    }
}
