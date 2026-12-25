package com.mamaput.mamaput.auth;

/** phone is null if we don't know it. */
public record User(long id, String email, String name, String passwordHash, Role role, String phone) {
}
