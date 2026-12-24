package com.mamaput.mamaput.auth;

public enum Action {
    MENU_WRITE("menu:write"),
    ORDER_PLACE("order:place"),
    ORDER_READ("order:read"),
    ORDER_LIST("order:list"),
    ORDER_LIST_ALL("order:list-all"),
    ORDER_UPDATE_STATUS("order:update-status"),
    USER_CHANGE_ROLE("user:change-role"),
    JOBS_READ("jobs:read"),
    JOBS_RUN("jobs:run"),
    PAYMENTS_REFUND("payments:refund"),
    LINKS_WRITE("links:write");

    private final String wire;

    Action(String wire) {
        this.wire = wire;
    }

    public String wire() {
        return wire;
    }
}
