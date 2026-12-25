package com.mamaput.mamaput.auth;

import java.util.Optional;

public interface UsersRepository {

    Optional<User> findByEmail(String email);

    Optional<User> findById(long id);

    /** Throws EmailTakenException if the email has an account already. */
    User create(String email, String name, String passwordHash);

    Optional<User> updateRole(long id, Role role);

    /** An empty text takes the number away. */
    Optional<User> updatePhone(long id, String phone);

    void updatePasswordHash(long id, String passwordHash);

    /** Whose login at the login server is this? */
    Optional<Long> findIdByLogin(String subject);

    /** False if this account has another login already, or this login has another account. */
    boolean connectLogin(long id, String subject);

    void disconnectLogin(long id);
}
