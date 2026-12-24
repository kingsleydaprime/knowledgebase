package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.NotAllowedException;
import com.mamaput.mamaput.auth.Policy;
import com.mamaput.mamaput.auth.RefreshTokensRepository;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.auth.User;
import com.mamaput.mamaput.auth.UsersRepository;
import org.springframework.stereotype.Service;

@Service
public class AdminService {

    private final UsersRepository users;
    private final RefreshTokensRepository refreshTokens;
    private final Policy policy;

    public AdminService(UsersRepository users, RefreshTokensRepository refreshTokens, Policy policy) {
        this.users = users;
        this.refreshTokens = refreshTokens;
        this.policy = policy;
    }

    public record RoleChangeResult(long id, String email, String role) {
    }

    public RoleChangeResult changeRole(AuthUser actor, long userId, Role role) {
        if (!policy.can(actor, Action.USER_CHANGE_ROLE)) {
            throw new NotAllowedException();
        }
        if (userId == actor.id() && role != Role.ADMIN) {
            throw new CannotDemoteSelfException();
        }
        User user = users.updateRole(userId, role)
                .orElseThrow(() -> new UserNotFoundException(userId));
        refreshTokens.revokeAllForUser(userId);
        System.out.println("role-changed by=" + actor.id() + " user=" + userId + " role=" + role.wire());
        return new RoleChangeResult(user.id(), user.email(), user.role().wire());
    }
}
