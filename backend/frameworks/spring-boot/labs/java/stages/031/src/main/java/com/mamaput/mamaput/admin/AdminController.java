package com.mamaput.mamaput.admin;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
@RequestMapping("/admin")
public class AdminController {

    private final AdminService adminService;

    public AdminController(AdminService adminService) {
        this.adminService = adminService;
    }

    @PatchMapping("/users/{userId}/role")
    @RequiresPermission(Action.USER_CHANGE_ROLE)
    public Envelope<AdminService.RoleChangeResult> changeRole(
            AuthUser currentUser,
            @PathVariable long userId,
            @Valid @RequestBody RoleChange input) {
        return new Envelope<>(adminService.changeRole(currentUser, userId, Role.of(input.role())), null);
    }
}
