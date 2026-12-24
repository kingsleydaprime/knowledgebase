package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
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

    public AuthController(AuthService authService, UsersRepository users) {
        this.authService = authService;
        this.users = users;
    }

    @PostMapping("/signup")
    public ResponseEntity<Envelope<TokenPair>> signup(@Valid @RequestBody SignupRequest input) {
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(new Envelope<>(authService.signup(input), null));
    }

    @PostMapping("/login")
    public ResponseEntity<Envelope<TokenPair>> login(@Valid @RequestBody LoginRequest input) {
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
        return new Envelope<>(new MeView(user.id(), user.email(), user.name(), user.role().wire()), null);
    }
}
