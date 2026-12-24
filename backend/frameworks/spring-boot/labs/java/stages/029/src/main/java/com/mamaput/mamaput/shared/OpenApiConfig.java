package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.AuthUser;
import org.springdoc.core.utils.SpringDocUtils;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeIn;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeType;
import io.swagger.v3.oas.annotations.security.SecurityScheme;
import org.springframework.context.annotation.Configuration;

@Configuration
@SecurityScheme(name = "staffKey", type = SecuritySchemeType.APIKEY,
        in = SecuritySchemeIn.HEADER, paramName = "X-Staff-Key",
        description = "Kitchen staff only (the stand-in guard, until authentication replaces it).")
@SecurityScheme(name = "bearerAuth", type = SecuritySchemeType.HTTP, scheme = "bearer", bearerFormat = "JWT",
        description = "The access token from POST /auth/login.")
public class OpenApiConfig {

    static {
        // The filter supplies the AuthUser, so it isn't something the client sends.
        SpringDocUtils.getConfig().addRequestWrapperToIgnore(AuthUser.class);
    }
}
