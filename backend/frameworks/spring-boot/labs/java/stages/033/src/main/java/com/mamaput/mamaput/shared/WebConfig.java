package com.mamaput.mamaput.shared;

import com.mamaput.mamaput.auth.CurrentUserArgumentResolver;
import com.mamaput.mamaput.auth.GateInterceptor;
import java.time.Duration;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.method.support.HandlerMethodArgumentResolver;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.CacheControl;
import org.springframework.web.servlet.config.annotation.InterceptorRegistry;
import org.springframework.web.servlet.config.annotation.ResourceHandlerRegistry;
import org.springframework.web.servlet.config.annotation.WebMvcConfigurer;

@Configuration
public class WebConfig implements WebMvcConfigurer {

    private final GateInterceptor gateInterceptor;
    private final DeprecationInterceptor deprecationInterceptor;
    private final ChooseVersionInterceptor chooseVersionInterceptor;
    private final String photoFolder;

    public WebConfig(GateInterceptor gateInterceptor,
                     DeprecationInterceptor deprecationInterceptor,
                     ChooseVersionInterceptor chooseVersionInterceptor,
                     @Value("${mama.put.photo-folder}") String photoFolder) {
        this.gateInterceptor = gateInterceptor;
        this.deprecationInterceptor = deprecationInterceptor;
        this.chooseVersionInterceptor = chooseVersionInterceptor;
        this.photoFolder = photoFolder;
    }

    @Override
    public void addInterceptors(InterceptorRegistry registry) {
        registry.addInterceptor(gateInterceptor);   // no patterns: it covers every path
        registry.addInterceptor(deprecationInterceptor)
                .addPathPatterns("/menu/**", "/v1/menu/**");
        registry.addInterceptor(chooseVersionInterceptor)
                .addPathPatterns("/menu/**");
    }

    @Override
    public void addResourceHandlers(ResourceHandlerRegistry registry) {
        registry.addResourceHandler("/photos/**")
                .addResourceLocations("file:" + photoFolder + "/")
                .setCacheControl(CacheControl.maxAge(Duration.ofDays(365)).cachePublic());
    }

    @Override
    public void addArgumentResolvers(List<HandlerMethodArgumentResolver> resolvers) {
        resolvers.add(new CurrentUserArgumentResolver());
    }
}
