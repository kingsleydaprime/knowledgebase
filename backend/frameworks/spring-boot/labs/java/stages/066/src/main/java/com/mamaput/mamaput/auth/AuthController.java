package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Accounts")
@RestController
@RequestMapping("/auth")
public class AuthController {

    private final AuthService authService;
    private final UsersRepository users;
    private final PasswordLimits limits;

    public AuthController(AuthService authService, UsersRepository users, PasswordLimits limits) {
        this.authService = authService;
        this.users = users;
        this.limits = limits;
    }

    @PostMapping("/signup")
    public ResponseEntity<Envelope<TokenPair>> signup(HttpServletRequest request,
                                                      @Valid @RequestBody SignupRequest input) {
        limits.countAttempt(request.getRemoteAddr());
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(new Envelope<>(authService.signup(input), null));
    }

    @PostMapping("/login")
    public ResponseEntity<Envelope<TokenPair>> login(HttpServletRequest request,
                                                     @Valid @RequestBody LoginRequest input) {
        limits.countAttempt(request.getRemoteAddr());
        return ResponseEntity.ok(new Envelope<>(authService.login(input), null));
    }

    @PostMapping("/refresh")
    public ResponseEntity<Envelope<TokenPair>> refresh(@Valid @RequestBody RefreshRequest input) {
        return ResponseEntity.ok(new Envelope<>(authService.refresh(input.refreshToken()), null));
    }

    @PostMapping("/logout")
    public ResponseEntity<Void> logout(@Valid @RequestBody RefreshRequest input) {
        authService.logout(input.refreshToken());
        return ResponseEntity.noContent().build();
    }

    @GetMapping("/me")
    @RequiresLogin
    public Envelope<MeView> me(AuthUser currentUser) {
        User user = users.findById(currentUser.id())
                .orElseThrow(InvalidTokenException::new);
        return new Envelope<>(viewOf(user), null);
    }

    @PatchMapping("/me")
    @RequiresLogin
    public Envelope<MeView> changeMe(AuthUser currentUser, @Valid @RequestBody ChangeMe input) {
        User user = users.updatePhone(currentUser.id(), input.international())
                .orElseThrow(InvalidTokenException::new);
        return new Envelope<>(viewOf(user), null);
    }

    private static MeView viewOf(User user) {
        return new MeView(user.id(), user.email(), user.name(), user.role().wire(), user.phone());
    }
}
