package com.mamaput.mamaput;

import com.mamaput.mamaput.auth.AccessTokens;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import java.util.UUID;
import org.springframework.stereotype.Component;

/** Makes people for tests, and tokens for them, without hashing a password. */
@Component
public class TestUsers {

    private final UsersRepository users;
    private final AccessTokens accessTokens;

    public TestUsers(UsersRepository users, AccessTokens accessTokens) {
        this.users = users;
        this.accessTokens = accessTokens;
    }

    public AuthUser add(Role role) {
        User user = users.create(UUID.randomUUID() + "@test.example", "Test", "no-password");
        users.updateRole(user.id(), role);
        return new AuthUser(user.id(), role);
    }

    /** What goes into the Authorization header. */
    public String bearer(AuthUser user) {
        return "Bearer " + accessTokens.sign(user);
    }
}
