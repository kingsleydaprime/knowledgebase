package com.mamaput.mamaput.auth;

public enum Role {
    CUSTOMER("customer"),
    STAFF("staff"),
    ADMIN("admin"),
    RIDER("rider");

    private final String wire;

    Role(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }

    public static Role of(String wire) {
        for (Role role : values()) {
            if (role.wire.equals(wire)) {
                return role;
            }
        }
        throw new IllegalArgumentException("Unknown role: " + wire);
    }
}
