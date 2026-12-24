package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.AuthUser;
import java.util.Optional;
import org.springdoc.core.utils.SpringDocUtils;
import io.swagger.v3.oas.annotations.enums.SecuritySchemeType;
import io.swagger.v3.oas.annotations.security.SecurityScheme;
import org.springframework.context.annotation.Configuration;

@Configuration
@SecurityScheme(name = "bearerAuth", type = SecuritySchemeType.HTTP, scheme = "bearer", bearerFormat = "JWT",
        description = "The access token from POST /auth/login.")
public class OpenApiConfig {

    static {
        // The filter supplies the AuthUser, so it isn't something the client sends.
        // Optional is here for Optional<AuthUser>. Don't use Optional for a query parameter: it would be hidden too.
        SpringDocUtils.getConfig().addRequestWrapperToIgnore(AuthUser.class, Optional.class);
    }
}
