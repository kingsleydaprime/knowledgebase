package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.InvalidTokenException;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.UsersRepository;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

/** Our website calls this, after the person has logged in twice: at Mama Put, and at the login server. */
@Tag(name = "Assistants")
@RestController
public class ConnectAssistantController {

    /** Only our website may ask the login server for this one. An assistant never gets it. */
    static final String SCOPE = "account:connect";

    private final LoginServer loginServer;
    private final UsersRepository users;

    public ConnectAssistantController(LoginServer loginServer, UsersRepository users) {
        this.loginServer = loginServer;
        this.users = users;
    }

    @PostMapping("/auth/me/assistant")
    @RequiresLogin
    public ResponseEntity<Void> connect(AuthUser currentUser, @Valid @RequestBody ConnectAssistantRequest input) {
        Jwt token;
        try {
            token = loginServer.check(input.token());
        } catch (InvalidTokenException ex) {
            throw new CannotConnectException();   // not 401: the login at Mama Put is fine
        }
        if (!LoginServer.scopesOf(token).contains(SCOPE)
                || !users.connectLogin(currentUser.id(), token.getSubject())) {
            throw new CannotConnectException();
        }
        return ResponseEntity.noContent().build();
    }
}
