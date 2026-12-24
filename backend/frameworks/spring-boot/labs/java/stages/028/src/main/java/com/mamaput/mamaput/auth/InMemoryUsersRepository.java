package com.mamaput.mamaput.auth;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryUsersRepository implements UsersRepository {

    private final Map<Long, User> users = new LinkedHashMap<>();

    @Override
    public synchronized Optional<User> findByEmail(String email) {
        return users.values().stream().filter(user -> user.email().equalsIgnoreCase(email)).findFirst();
    }

    @Override
    public synchronized Optional<User> findById(long id) {
        return Optional.ofNullable(users.get(id));
    }

    @Override
    public synchronized User create(String email, String name, String passwordHash) {
        if (findByEmail(email).isPresent()) {
            throw new EmailTakenException();
        }
        User user = new User(users.size() + 1, email, name, passwordHash, Role.CUSTOMER);
        users.put(user.id(), user);
        return user;
    }

    @Override
    public synchronized Optional<User> updateRole(long id, Role role) {
        return Optional.ofNullable(users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), user.passwordHash(), role)));
    }

    @Override
    public synchronized void updatePasswordHash(long id, String passwordHash) {
        users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), passwordHash, user.role()));
    }
}
