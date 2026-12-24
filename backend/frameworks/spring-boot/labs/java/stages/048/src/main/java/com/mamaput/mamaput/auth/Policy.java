package com.mamaput.mamaput.auth;

import java.util.Optional;
import org.springframework.stereotype.Component;

@Component
public class Policy {

    /** Role-only half: what the gate asks before a handler runs. */
    public boolean can(AuthUser actor, Action action) {
        return can(actor, action, null);
    }

    /** Full rule, with the thing's owner where the rule needs it (ORDER_READ). */
    public boolean can(AuthUser actor, Action action, Long customerId) {
        return switch (action) {
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL, JOBS_READ, JOBS_RUN, PAYMENTS_REFUND,
                 LINKS_WRITE -> isStaff(actor);
            case ORDER_PLACE, ORDER_LIST -> true;
            case ORDER_READ -> isStaff(actor) || owns(actor, customerId);
            case USER_CHANGE_ROLE -> actor.role() == Role.ADMIN;
        };
    }

    /** For routes that are open to everybody. Someone who isn't logged in has no permissions. */
    public boolean can(Optional<AuthUser> actor, Action action) {
        return actor.isPresent() && can(actor.get(), action);
    }

    static boolean isStaff(AuthUser actor) {
        return actor.role() == Role.STAFF || actor.role() == Role.ADMIN;
    }

    static boolean owns(AuthUser actor, Long customerId) {
        return customerId != null && customerId.longValue() == actor.id();
    }
}
