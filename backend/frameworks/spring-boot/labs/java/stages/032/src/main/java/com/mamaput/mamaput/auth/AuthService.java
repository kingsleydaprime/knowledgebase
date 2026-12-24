package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.time.OffsetDateTime;
import java.util.UUID;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
public class AuthService {

    private static final int REFRESH_TOKEN_DAYS = 30;

    private final UsersRepository users;
    private final RefreshTokensRepository refreshTokens;
    private final AccessTokens accessTokens;
    private final PasswordEncoder passwordEncoder;
    private final PasswordLimits limits;
    private final String dummyHash;

    public AuthService(UsersRepository users, RefreshTokensRepository refreshTokens,
                       AccessTokens accessTokens, PasswordEncoder passwordEncoder,
                       PasswordLimits limits) {
        this.users = users;
        this.refreshTokens = refreshTokens;
        this.accessTokens = accessTokens;
        this.passwordEncoder = passwordEncoder;
        this.limits = limits;
        this.dummyHash = passwordEncoder.encode("not-a-real-password-" + UUID.randomUUID());
    }

    private TokenPair issueTokens(User user) {
        String refreshToken = RefreshTokens.newRefreshToken();
        refreshTokens.create(user.id(), RefreshTokens.hashToken(refreshToken),
                OffsetDateTime.now().plus(Duration.ofDays(REFRESH_TOKEN_DAYS)));
        return new TokenPair(
                accessTokens.sign(new AuthUser(user.id(), user.role())),
                refreshToken,
                AccessTokens.ACCESS_TOKEN_SECONDS);
    }

    public TokenPair signup(SignupRequest input) {
        if (users.findByEmail(input.email()).isPresent()) {
            throw new EmailTakenException();
        }
        User user = users.create(input.email(), input.name(),
                passwordEncoder.encode(input.password()));
        return issueTokens(user);
    }

    public TokenPair login(LoginRequest input) {
        limits.countGuess(input.email());   // before the slow work, or a crowd slips through together
        User user = users.findByEmail(input.email()).orElse(null);
        String stored = user == null ? dummyHash : user.passwordHash();
        boolean passwordOk;
        try {
            passwordOk = passwordEncoder.matches(input.password(), stored);
        } catch (LoginBusyException ex) {
            limits.forgetGuess(input.email());   // nobody checked it
            throw ex;
        }
        if (user == null || !passwordOk) {
            throw new WrongEmailOrPasswordException();
        }
        limits.forgetGuess(input.email());
        if (passwordEncoder.upgradeEncoding(stored)) {
            users.updatePasswordHash(user.id(), passwordEncoder.encode(input.password()));
        }
        return issueTokens(user);
    }

    public TokenPair refresh(String refreshToken) {
        RefreshToken record = refreshTokens.findByHash(RefreshTokens.hashToken(refreshToken))
                .orElseThrow(() -> new InvalidRefreshTokenException("invalid-refresh-token"));
        if (record.revokedAt() != null || record.expiresAt().isBefore(OffsetDateTime.now())) {
            throw new InvalidRefreshTokenException("invalid-refresh-token");
        }
        if (!refreshTokens.markUsed(record.id())) {
            refreshTokens.revokeAllForUser(record.userId());
            throw new InvalidRefreshTokenException("refresh-token-reused");
        }
        User user = users.findById(record.userId())
                .orElseThrow(() -> new InvalidRefreshTokenException("invalid-refresh-token"));
        return issueTokens(user);
    }

    public void logout(String refreshToken) {
        refreshTokens.findByHash(RefreshTokens.hashToken(refreshToken))
                .ifPresent(record -> refreshTokens.revokeAllForUser(record.userId()));
    }
}
