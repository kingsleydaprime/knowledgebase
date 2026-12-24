package com.mamaput.mamaput.auth;

import java.util.Optional;

public interface UsersRepository {

    Optional<User> findByEmail(String email);

    Optional<User> findById(long id);

    /** Throws EmailTakenException if the email has an account already. */
    User create(String email, String name, String passwordHash);

    Optional<User> updateRole(long id, Role role);

    void updatePasswordHash(long id, String passwordHash);
}
