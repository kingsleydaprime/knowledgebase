package com.mamaput.mamaput.mcp;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.InvalidTokenException;
import com.mamaput.mamaput.auth.RequiresLogin;
import com.mamaput.mamaput.auth.UsersRepository;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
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
    private final Diary diary;

    public ConnectAssistantController(LoginServer loginServer, UsersRepository users, Diary diary) {
        this.loginServer = loginServer;
        this.users = users;
        this.diary = diary;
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

    /** From this moment, no assistant can use this account, even if its token is still good for an hour. */
    @DeleteMapping("/auth/me/assistant")
    @RequiresLogin
    public ResponseEntity<Void> disconnect(AuthUser currentUser) {
        users.disconnectLogin(currentUser.id());
        return ResponseEntity.noContent().build();
    }

    /** What the person's assistants did, the newest first. */
    @GetMapping("/auth/me/assistant/calls")
    @RequiresLogin
    public DiaryPage calls(AuthUser currentUser) {
        return new DiaryPage(diary.newest(currentUser.id(), 50));
    }
}
