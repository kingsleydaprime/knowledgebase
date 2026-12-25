package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.TestUsers;
import jakarta.validation.Validation;
import jakarta.validation.Validator;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.ValueSource;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;

@SpringBootTest
@ActiveProfiles("postgres")
class PhoneTest {

    private static final Validator VALIDATOR = Validation.buildDefaultValidatorFactory().getValidator();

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

    @ParameterizedTest
    @CsvSource({"08031234567, +2348031234567", "+2348031234567, +2348031234567", "+447700900123, +447700900123", "'', ''"})
    void oneWayToSaveIt(String given, String saved) {
        assertEquals(0, VALIDATOR.validate(new ChangeMe(given)).size());
        assertEquals(saved, new ChangeMe(given).international());
    }

    @ParameterizedTest
    @ValueSource(strings = {"803", "0803 123 4567", "080312345678", "+08031234567", "call me", "+2348031234567\n"})
    void notANumber(String given) {
        assertEquals(1, VALIDATOR.validate(new ChangeMe(given)).size());
    }

    @Test
    void itStaysAndItGoesAway() {
        long bayo = testUsers.add(Role.CUSTOMER).id();
        assertNull(users.findById(bayo).orElseThrow().phone());
        users.updatePhone(bayo, "+2348031234567");
        users.updateRole(bayo, Role.STAFF);
        assertEquals("+2348031234567", users.findById(bayo).orElseThrow().phone());
        assertThrows(DataIntegrityViolationException.class, () -> users.updatePhone(bayo, "08031234567"));
        assertNull(users.updatePhone(bayo, "").orElseThrow().phone());
    }
}
