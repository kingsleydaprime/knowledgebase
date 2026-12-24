package com.mamaput.mamaput.shared;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final KitchenOnlyInterceptor kitchenOnlyInterceptor;

    public WebConfig(KitchenOnlyInterceptor kitchenOnlyInterceptor) {
        this.kitchenOnlyInterceptor = kitchenOnlyInterceptor;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu/**");
    }
}
