package com.mamaput.mamaput.auth;

public record User(long id, String email, String name, String passwordHash, Role role) {
}
