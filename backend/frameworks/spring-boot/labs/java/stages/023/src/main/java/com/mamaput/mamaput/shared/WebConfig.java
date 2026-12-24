package com.mamaput.mamaput.shared;

import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final KitchenOnlyInterceptor kitchenOnlyInterceptor;
    private final DeprecationInterceptor deprecationInterceptor;
    private final ChooseVersionInterceptor chooseVersionInterceptor;

    public WebConfig(KitchenOnlyInterceptor kitchenOnlyInterceptor,
                     DeprecationInterceptor deprecationInterceptor,
                     ChooseVersionInterceptor chooseVersionInterceptor) {
        this.kitchenOnlyInterceptor = kitchenOnlyInterceptor;
        this.deprecationInterceptor = deprecationInterceptor;
        this.chooseVersionInterceptor = chooseVersionInterceptor;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**", "/v2/menu/**");
        registry.addInterceptor(deprecationInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**");
        registry.addInterceptor(chooseVersionInterceptor)
                .addPathPatterns("/menu/**");
    }
}
