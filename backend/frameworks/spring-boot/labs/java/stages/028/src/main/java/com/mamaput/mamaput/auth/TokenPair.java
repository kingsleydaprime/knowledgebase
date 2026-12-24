package com.mamaput.mamaput.auth;

public record TokenPair(String accessToken, String refreshToken, int expiresIn) {
}
