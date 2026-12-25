package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import java.util.List;
import java.util.Optional;
import java.util.stream.Stream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

/** One login belongs to one account, and the database sees to it. */
@SpringBootTest
@ActiveProfiles("postgres")
class ConnectLoginTest {

    @Autowired
    UsersRepository users;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @AfterEach
    void tidyUp() {
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    @Test
    void theFirstConnectionStays() {
        long bayo = testUsers.add(Role.CUSTOMER).id();
        long ada = testUsers.add(Role.CUSTOMER).id();   // two people without a login are no problem
        assertEquals(Optional.empty(), users.findIdByLogin("login-of-bayo"));

        assertTrue(users.connectLogin(bayo, "login-of-bayo"));
        assertTrue(users.connectLogin(bayo, "login-of-bayo"));   // the same again is fine
        assertFalse(users.connectLogin(bayo, "another-login"));
        assertFalse(users.connectLogin(ada, "login-of-bayo"));
        assertEquals(Optional.of(bayo), users.findIdByLogin("login-of-bayo"));
    }

    @Test
    void manyAccountsWantTheSameLogin() {
        List<Long> people = Stream.generate(() -> testUsers.add(Role.CUSTOMER).id()).limit(8).toList();
        long winners = people.parallelStream().filter(id -> users.connectLogin(id, "wanted")).count();
        assertEquals(1, winners);
    }
}
