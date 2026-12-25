package com.mamaput.mamaput.auth;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgUsersRepository implements UsersRepository {

    private static final String COLUMNS = "id, email, name, password_hash, role, phone";

    private final NamedParameterJdbcTemplate jdbc;

    public PgUsersRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    private static User toUser(ResultSet rs, int rowNum) throws SQLException {
        return new User(rs.getLong("id"), rs.getString("email"), rs.getString("name"),
                rs.getString("password_hash"), Role.of(rs.getString("role")), rs.getString("phone"));
    }

    @Override
    public Optional<User> findByEmail(String email) {
        return jdbc.query("SELECT " + COLUMNS + " FROM users WHERE lower(email) = lower(:email)",
                Map.of("email", email), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public Optional<User> findById(long id) {
        return jdbc.query("SELECT " + COLUMNS + " FROM users WHERE id = :id",
                Map.of("id", id), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public User create(String email, String name, String passwordHash) {
        try {
            return jdbc.queryForObject("INSERT INTO users (email, name, password_hash) "
                            + "VALUES (:email, :name, :passwordHash) RETURNING " + COLUMNS,
                    Map.of("email", email, "name", name, "passwordHash", passwordHash),
                    PgUsersRepository::toUser);
        } catch (DuplicateKeyException ex) {   // two sign-ups at once: the unique index refused the second
            throw new EmailTakenException();
        }
    }

    @Override
    public Optional<User> updateRole(long id, Role role) {
        return jdbc.query("UPDATE users SET role = :role WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", id, "role", role.wire()), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public Optional<User> updatePhone(long id, String phone) {
        return jdbc.query("UPDATE users SET phone = nullif(:phone, '') WHERE id = :id RETURNING " + COLUMNS,
                Map.of("id", id, "phone", phone), PgUsersRepository::toUser).stream().findFirst();
    }

    @Override
    public void updatePasswordHash(long id, String passwordHash) {
        jdbc.update("UPDATE users SET password_hash = :passwordHash WHERE id = :id",
                Map.of("id", id, "passwordHash", passwordHash));
    }

    @Override
    public Optional<Long> findIdByLogin(String subject) {
        return jdbc.queryForList("SELECT id FROM users WHERE login_subject = :subject",
                Map.of("subject", subject), Long.class).stream().findFirst();
    }

    @Override
    public boolean connectLogin(long id, String subject) {
        try {
            return jdbc.update("UPDATE users SET login_subject = :subject "
                            + "WHERE id = :id AND (login_subject IS NULL OR login_subject = :subject)",
                    Map.of("id", id, "subject", subject)) == 1;
        } catch (DuplicateKeyException ex) {   // somebody else's account has this login
            return false;
        }
    }

    @Override
    public void disconnectLogin(long id) {
        jdbc.update("UPDATE users SET login_subject = NULL WHERE id = :id", Map.of("id", id));
    }
}
