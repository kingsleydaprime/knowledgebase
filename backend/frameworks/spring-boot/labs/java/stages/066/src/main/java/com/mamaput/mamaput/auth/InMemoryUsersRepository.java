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
    private final Map<String, Long> logins = new LinkedHashMap<>();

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
        User user = new User(users.size() + 1, email, name, passwordHash, Role.CUSTOMER, null);
        users.put(user.id(), user);
        return user;
    }

    @Override
    public synchronized Optional<User> updateRole(long id, Role role) {
        return Optional.ofNullable(users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), user.passwordHash(), role, user.phone())));
    }

    @Override
    public synchronized Optional<User> updatePhone(long id, String phone) {
        return Optional.ofNullable(users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), user.passwordHash(), user.role(), phone.isEmpty() ? null : phone)));
    }

    @Override
    public synchronized void updatePasswordHash(long id, String passwordHash) {
        users.computeIfPresent(id, (key, user) ->
                new User(id, user.email(), user.name(), passwordHash, user.role(), user.phone()));
    }

    @Override
    public synchronized Optional<Long> findIdByLogin(String subject) {
        return Optional.ofNullable(logins.get(subject));
    }

    @Override
    public synchronized boolean connectLogin(long id, String subject) {
        if (logins.containsValue(id) || logins.containsKey(subject)) {
            return Long.valueOf(id).equals(logins.get(subject));   // the same again is fine
        }
        logins.put(subject, id);
        return true;
    }

    @Override
    public synchronized void disconnectLogin(long id) {
        logins.values().remove(id);
    }
}
