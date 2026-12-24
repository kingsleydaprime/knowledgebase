package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.CurrentUserArgumentResolver;
import com.mamaput.mamaput.auth.GateInterceptor;
import java.util.List;
import org.springframework.web.method.support.HandlerMethodArgumentResolver;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final GateInterceptor gateInterceptor;
    private final KitchenOnlyInterceptor kitchenOnlyInterceptor;
    private final DeprecationInterceptor deprecationInterceptor;
    private final ChooseVersionInterceptor chooseVersionInterceptor;

    public WebConfig(GateInterceptor gateInterceptor,
                     KitchenOnlyInterceptor kitchenOnlyInterceptor,
                     DeprecationInterceptor deprecationInterceptor,
                     ChooseVersionInterceptor chooseVersionInterceptor) {
        this.gateInterceptor = gateInterceptor;
        this.kitchenOnlyInterceptor = kitchenOnlyInterceptor;
        this.deprecationInterceptor = deprecationInterceptor;
        this.chooseVersionInterceptor = chooseVersionInterceptor;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(gateInterceptor);   // no patterns: it covers every path
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**", "/v2/menu/**");
        registry.addInterceptor(deprecationInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**");
        registry.addInterceptor(chooseVersionInterceptor)
                .addPathPatterns("/menu/**");
    }

    @Override
    public void addArgumentResolvers(List<HandlerMethodArgumentResolver> resolvers) {
        resolvers.add(new CurrentUserArgumentResolver());
    }
}
