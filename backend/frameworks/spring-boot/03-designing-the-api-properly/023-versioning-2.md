---
id: 0c182c17-3fb4-45b7-b7bf-b69d17d623b7
---

# Versioning 2: Running Two Versions and Retiring One

**Running two versions means serving old and new clients correctly at the same time, from one controller per version built over the same services.**

## Before you start
<!-- bite: de7f433c-86f2-45c2-87f4-9cc63aeb8b32 -->

You should have the view records, `Money`, `NewDishV2` and `BadDishException` from [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Versioning 1]].

After this lesson you will be able to:

1. Run v1 and v2 side by side in one Boot app, sharing every service and repository — one controller class per mount.
2. Choose a version from a header, a media type or a query parameter, and tell caches with `Vary`.
3. Deprecate a version properly: headers, a sunset date, usage counted from access-log lines, and finally switching it off.

## What running two versions means
<!-- bite: 9e4e5b1a-2ac3-469b-9890-8ce937093acb -->

In part 1 we wrote a presenter for each version. So how do v1 and v2 run side by side in one Spring Boot app, and how do you switch v1 off without stranding anyone? Each version is mounted at its own path (`/v1`, `/v2`) with its own presenter and input record.

This is part 2 of 2. We build the controllers, try the header way, then retire v1 with a date everyone can see.

## Where we stopped
<!-- bite: 502e2fb7-c59a-4804-9d26-1309dc23e435 -->

Part 1 gave us `DishV1View`, `DishV2View`, `Money` and `NewDishV2`. Right now every route still answers in one shape (the legacy `MenuController` of Listing 1, presenting `Dish` records directly), and there is no `/v2` at all.

## Terms used in this lesson
<!-- bite: c17f1a3b-5097-468d-bbcb-939b91c56a49 -->

1. **Deprecation**: This is announcing that a version is old and will go away, while it still works.
2. **Sunset**: This is the date a deprecated version stops working.

## Step 1: controllers that take a version
<!-- bite: 9d0466d3-7f34-4860-a807-af84b9ac151e -->

Each version gets its own controller class, in its own package: `menu/v1` and `menu/v2`. Both are thin. They call the one `MenuService` and show the answer through their own record. Here is v1, with the same eight operations the menu has always had:

```java
package com.mamaput.mamaput.menu.v1;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.DishChanges;
import com.mamaput.mamaput.menu.DishV1View;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.menu.NewDish;
import com.mamaput.mamaput.menu.Restock;
import com.mamaput.mamaput.menu.RestockBatch;
import com.mamaput.mamaput.menu.ViewPick;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.Page;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.Map;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/menu")
@Validated
public class MenuV1Controller {

    private static final String MOUNT = "/v1/menu";

    private final MenuService menuService;

    public MenuV1Controller(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping
    public Envelope<List<?>> listMenu(
            @RequestParam(defaultValue = "1") @Min(1) @Max(10_000) int page,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @RequestParam(required = false) Boolean available,
            @RequestParam(required = false) @Min(0) Integer minPrice,
            @RequestParam(required = false) @Min(0) Integer maxPrice,
            @RequestParam(required = false) @Size(max = 50) String q,
            @RequestParam(defaultValue = "name") String sort,
            @RequestParam(required = false) String fields) {
        ListMenuQuery query = ListMenuQuery.of(page, limit, available, minPrice, maxPrice, q, sort, fields);
        Page<Dish> result = menuService.list(query);
        List<?> data = result.items().stream()
                .map(dish -> ViewPick.pick(DishV1View.of(dish), query.fields()))
                .toList();
        int totalPages = (int) ((result.total() + limit - 1) / limit);
        return new Envelope<>(data, Map.of(
                "page", page, "limit", limit,
                "total", result.total(), "totalPages", totalPages));
    }

    @GetMapping("/specials")
    public Envelope<List<DishV1View>> specials() {
        List<DishV1View> data = menuService.specials().stream().map(DishV1View::of).toList();
        return new Envelope<>(data, Map.of("count", data.size()));
    }

    @GetMapping("/{dishId}")
    public Envelope<DishV1View> getDish(@PathVariable long dishId) {
        return new Envelope<>(DishV1View.of(menuService.getOrThrow(dishId)), null);
    }

    @PostMapping
    public ResponseEntity<Envelope<DishV1View>> addDish(@Valid @RequestBody NewDish input) {
        Dish dish = menuService.add(input);
        return ResponseEntity.status(201)
                .header("Location", MOUNT + "/" + dish.id())
                .body(new Envelope<>(DishV1View.of(dish), null));
    }

    @PostMapping("/restock")
    public Envelope<List<DishV1View>> restockMany(@Valid @RequestBody RestockBatch input) {
        List<DishV1View> updated = menuService.restockMany(input.items()).stream()
                .map(DishV1View::of).toList();
        return new Envelope<>(updated, Map.of("count", updated.size()));
    }

    @PostMapping("/{dishId}/restock")
    public Envelope<DishV1View> restock(@PathVariable long dishId, @Valid @RequestBody Restock input) {
        return new Envelope<>(DishV1View.of(menuService.restock(dishId, input.add())), null);
    }

    @PatchMapping("/{dishId}")
    public Envelope<DishV1View> changeDish(@PathVariable long dishId, @Valid @RequestBody DishChanges changes) {
        return new Envelope<>(DishV1View.of(menuService.change(dishId, changes)), null);
    }

    @DeleteMapping("/{dishId}")
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }
}
```

Two notes before v2. First, `@Validated` on the class makes the limits (`@Min`, `@Max`) give our own `invalid-request` problem; without it, the client only hears "Validation failure" and not which parameter was wrong. Second, a new dish's `Location` starts with this controller's own address, so v1 always points to v1.

`fields` now works on the version's own shape: first we present the dish, then we pick the fields. `ViewPick` in `menu/ViewPick.java` does that for all three controllers, so the old `pick` method in `MenuController` goes away. It is `public` because the controllers are in other packages:

```java
package com.mamaput.mamaput.menu;

import tools.jackson.databind.ObjectMapper;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class ViewPick {

    private static final ObjectMapper MAPPER = new ObjectMapper();

    private ViewPick() {
    }

    public static Object pick(Object view, List<String> fields) {
        if (fields.isEmpty()) {
            return view;
        }
        Map<?, ?> presented = MAPPER.convertValue(view, Map.class);
        Map<String, Object> picked = new LinkedHashMap<>();
        picked.put("id", presented.get("id"));
        for (String field : fields) {
            if (presented.containsKey(field)) {
                picked.put(field, presented.get(field));
            }
        }
        return picked;
    }
}
```

v2 has the same eight operations, with its own view and input records:

```java
package com.mamaput.mamaput.menu.v2;

import com.mamaput.mamaput.menu.Dish;
import com.mamaput.mamaput.menu.DishChanges;
import com.mamaput.mamaput.menu.DishV2View;
import com.mamaput.mamaput.menu.ListMenuQuery;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.menu.NewDishV2;
import com.mamaput.mamaput.menu.Restock;
import com.mamaput.mamaput.menu.RestockBatch;
import com.mamaput.mamaput.menu.ViewPick;
import com.mamaput.mamaput.shared.Envelope;
import com.mamaput.mamaput.shared.Page;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.Map;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.annotation.Validated;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v2/menu")
@Validated
public class MenuV2Controller {

    private static final String MOUNT = "/v2/menu";

    private final MenuService menuService;

    public MenuV2Controller(MenuService menuService) {
        this.menuService = menuService;
    }

    @GetMapping
    public Envelope<List<?>> listMenu(
            @RequestParam(defaultValue = "1") @Min(1) @Max(10_000) int page,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @RequestParam(required = false) Boolean available,
            @RequestParam(required = false) @Min(0) Integer minPrice,
            @RequestParam(required = false) @Min(0) Integer maxPrice,
            @RequestParam(required = false) @Size(max = 50) String q,
            @RequestParam(defaultValue = "name") String sort,
            @RequestParam(required = false) String fields) {
        ListMenuQuery query = ListMenuQuery.of(page, limit, available, minPrice, maxPrice, q, sort, fields);
        Page<Dish> result = menuService.list(query);
        List<?> data = result.items().stream()
                .map(dish -> ViewPick.pick(DishV2View.of(dish), query.fields()))
                .toList();
        int totalPages = (int) ((result.total() + limit - 1) / limit);
        return new Envelope<>(data, Map.of(
                "page", page, "limit", limit,
                "total", result.total(), "totalPages", totalPages));
    }

    @GetMapping("/specials")
    public Envelope<List<DishV2View>> specials() {
        List<DishV2View> data = menuService.specials().stream().map(DishV2View::of).toList();
        return new Envelope<>(data, Map.of("count", data.size()));
    }

    @GetMapping("/{dishId}")
    public Envelope<DishV2View> getDish(@PathVariable long dishId) {
        return new Envelope<>(DishV2View.of(menuService.getOrThrow(dishId)), null);
    }

    @PostMapping
    public ResponseEntity<Envelope<DishV2View>> addDish(@Valid @RequestBody NewDishV2 input) {
        Dish dish = menuService.add(input.toNewDish());
        return ResponseEntity.status(201)
                .header("Location", MOUNT + "/" + dish.id())
                .body(new Envelope<>(DishV2View.of(dish), null));
    }

    @PostMapping("/restock")
    public Envelope<List<DishV2View>> restockMany(@Valid @RequestBody RestockBatch input) {
        List<DishV2View> updated = menuService.restockMany(input.items()).stream()
                .map(DishV2View::of).toList();
        return new Envelope<>(updated, Map.of("count", updated.size()));
    }

    @PostMapping("/{dishId}/restock")
    public Envelope<DishV2View> restock(@PathVariable long dishId, @Valid @RequestBody Restock input) {
        return new Envelope<>(DishV2View.of(menuService.restock(dishId, input.add())), null);
    }

    @PatchMapping("/{dishId}")
    public Envelope<DishV2View> changeDish(@PathVariable long dishId, @Valid @RequestBody DishChanges changes) {
        return new Envelope<>(DishV2View.of(menuService.change(dishId, changes)), null);
    }

    @DeleteMapping("/{dishId}")
    public ResponseEntity<Void> removeDish(@PathVariable long dishId) {
        menuService.remove(dishId);
        return ResponseEntity.noContent().build();
    }
}
```

One thing is still wrong: the list of allowed `fields` is v1's in every version, so v2 refuses `fields=price`. Practice task 2 fixes that.

Last month's app still calls plain `/menu`, so the old `MenuController` stays. Step 2 will let its clients ask for a version in a header, and this small method shows the dish in the version they asked for:

```java
    private Object present(HttpServletRequest request, Dish dish) {
        return "2".equals(request.getAttribute("apiVersion")) ? DishV2View.of(dish) : DishV1View.of(dish);
    }

    @GetMapping
    public Envelope<List<?>> listMenu(HttpServletRequest request,
            @RequestParam(defaultValue = "1") @Min(1) @Max(10_000) int page,
            @RequestParam(defaultValue = "20") @Min(1) @Max(100) int limit,
            @RequestParam(required = false) Boolean available,
            @RequestParam(required = false) @Min(0) Integer minPrice,
            @RequestParam(required = false) @Min(0) Integer maxPrice,
            @RequestParam(required = false) @Size(max = 50) String q,
            @RequestParam(defaultValue = "name") String sort,
            @RequestParam(required = false) String fields) {
        ListMenuQuery query = ListMenuQuery.of(page, limit, available, minPrice, maxPrice, q, sort, fields);
        Page<Dish> result = menuService.list(query);
        List<?> data = result.items().stream()
                .map(dish -> ViewPick.pick(present(request, dish), query.fields()))
                .toList();
        int totalPages = (int) ((result.total() + limit - 1) / limit);
        return new Envelope<>(data, Map.of(
                "page", page, "limit", limit,
                "total", result.total(), "totalPages", totalPages));
    }

    @GetMapping("/{dishId}")
    public Envelope<Object> getDish(HttpServletRequest request, @PathVariable long dishId) {
        return new Envelope<>(present(request, menuService.getOrThrow(dishId)), null);
    }
```

Do the same to the other methods: add `HttpServletRequest request` as the first parameter (Spring fills it in), and write `present(request, dish)` where v1 has `DishV1View.of(dish)`. `removeDish` shows no dish, so it stays the same. Creating a dish at `/menu` still takes v1's body, whatever the header says.

Now every address answers:

```bash
curl -s http://localhost:8080/v1/menu/1
# {"data":{"id":1,"name":"Jollof rice","priceNaira":1500,...}}

curl -s http://localhost:8080/v2/menu/1
# {"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},...}}

curl -s http://localhost:8080/menu/1
# {"data":{"id":1,"name":"Jollof rice","priceNaira":1500,...}}   (the old address: v1 unless you ask)
```

Same dish, same database row, two shapes. Old phones keep working, and new phones get kobo.

## Seeing the mounts
<!-- bite: 6b3d059a-730b-45ed-9589-bb36eba731a1 -->

Three menu controllers over one shared service, and orders deliberately untouched.

![Three menu controller classes mount the same eight operations over one shared MenuService: the legacy /menu alias defaulting to the v1 shape, /v1/menu presenting through DishV1View, and /v2/menu through DishV2View, while the one OrdersController keeps serving /orders unchanged.](../../../images/sb4-version-mounts.svg)

## Step 2: the header way
<!-- bite: dce6917f-9bdd-4b76-9438-078b3902231d -->

If you'd rather keep URLs clean, the client can say the version in a header. We try it on the old `/menu` address. A small interceptor reads the version, leaves it on the request for `present` to find, and warns caches:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class ChooseVersionInterceptor implements HandlerInterceptor {

    private static final List<String> SUPPORTED = List.of("1", "2");
    private static final Pattern MEDIA =
            Pattern.compile("application/vnd\\.mamaput\\.v(\\d+)\\+json");

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) {
        String fromHeader = request.getHeader("Api-Version");
        String accept = request.getHeader("Accept");
        Matcher match = accept == null ? null : MEDIA.matcher(accept);
        String fromAccept = match != null && match.find() ? match.group(1) : null;
        String fromQuery = request.getParameter("api-version");
        String asked = fromHeader != null ? fromHeader
                : fromAccept != null ? fromAccept
                : fromQuery != null ? fromQuery : "1";

        if (!SUPPORTED.contains(asked)) {
            throw new UnsupportedVersionException(asked);
        }
        request.setAttribute("apiVersion", asked);
        response.addHeader("Vary", "Api-Version");
        response.addHeader("Vary", "Accept");
        return true;
    }
}
```

And its refusal:

```java
package com.mamaput.mamaput.shared;

public class UnsupportedVersionException extends ApiException {

    public UnsupportedVersionException(String asked) {
        super(ErrorKind.INVALID, "unsupported-version",
                "API version " + asked + " is not supported. Use one of: 1, 2.");
    }
}
```

It looks at the `Api-Version` header, then at `Accept`, then at `?api-version=`, and falls back to **"1"**. So one interceptor covers three of the four ways.

Now `WebConfig`, which needs all three interceptors. Replace the class with this (`DeprecationInterceptor` comes in Step 3):

```java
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
```

**Look at the first rule.** The kitchen guard now covers all three addresses. If it still covered only `/menu/**`, anyone could add or delete dishes through `/v2/menu` with no key. We tried it, and `POST /v2/menu` answered 201. A new version is also a new door, so check every lock.

The order matters too: a retired version should say it's retired, whatever version header came with it.

`addHeader("Vary", ...)` matters more than it looks. It adds a `Vary` header to the response, telling any cache in between (a CDN, a proxy, the phone's own cache) "the answer depends on this request header". Without it, a cache could store the v2 answer for `GET /menu/1` and hand it to a v1 client, whose app then looks for `priceNaira` and shows "₦undefined". With path versioning you do not need `Vary`, because the URLs are different. That is one of the quiet reasons path versioning is popular.

What should the default be when a client sends no version? **The oldest supported version**, so clients that never heard of versioning keep getting what they always got. Defaulting to "latest" means every new version breaks them.

## Step 3: deprecating v1
<!-- bite: 28f6330c-d9f9-4f61-8711-986a286f2ae9 -->

A version you never retire is a version you maintain forever. Retiring one well is four things.

**1. Tell clients, in every response.** Two standard headers do this. `Deprecation` says when the version was deprecated (as `@<epoch seconds>`), and `Sunset` says when it stops working (as an HTTP date). A `Link` points to the migration guide. An interceptor adds them to every answer from `/v1/menu` and `/menu`:

```java
package com.mamaput.mamaput.shared;

import tools.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class DeprecationInterceptor implements HandlerInterceptor {

    private static final Instant DEPRECATED_AT = Instant.parse("2026-12-01T00:00:00Z");
    private static final String GUIDE = "https://mamaput.example/docs/moving-to-v2";

    // The day needs two digits. Java's own RFC_1123_DATE_TIME writes "Tue, 1 Jun 2027".
    private static final DateTimeFormatter SUNSET_FORMAT =
            DateTimeFormatter.ofPattern("EEE, dd MMM yyyy HH:mm:ss 'GMT'", Locale.ENGLISH)
                    .withZone(ZoneOffset.UTC);

    private final ObjectMapper objectMapper;
    private final Instant sunsetAt;

    public DeprecationInterceptor(ObjectMapper objectMapper,
                                  @Value("${mamaput.v1.sunset}") Instant sunsetAt) {
        this.objectMapper = objectMapper;
        this.sunsetAt = sunsetAt;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {
        if (!Instant.now().isBefore(sunsetAt)) {
            Object id = request.getAttribute("requestId");
            Problem body = new Problem(
                    "https://mamaput.example/problems/version-retired",
                    "Version retired",
                    HttpStatus.GONE.value(),
                    "This API version has been switched off. See " + GUIDE,
                    "version-retired",
                    id == null ? null : id.toString(),
                    null);
            response.setStatus(HttpStatus.GONE.value());
            response.setContentType("application/problem+json");
            objectMapper.writeValue(response.getOutputStream(), body);
            return false;
        }
        response.setHeader("Deprecation", "@" + DEPRECATED_AT.getEpochSecond());
        response.setHeader("Sunset", SUNSET_FORMAT.format(sunsetAt));
        response.setHeader("Link", "<" + GUIDE + ">; rel=\"deprecation\"");
        System.out.println("deprecated-version-used v1 " + request.getRequestURI());
        return true;
    }
}
```

The date that v1 stops is a setting, not a number hidden in the code. Add it to `application.properties`:

```properties
mamaput.v1.sunset=2027-06-01T00:00:00Z
```

**Use your own date, about six months from the day you do this lesson.** After that date, `/menu` and `/v1/menu` answer 410, just as they should, and the tests that call `/menu` fail too. If that happens to you in a later lesson, move the date.

When `preHandle` returns `false`, Spring stops there, so the interceptor has to write the whole answer itself, as the kitchen guard does.

```bash
curl -si http://localhost:8080/v1/menu/1 | head -8
# HTTP/1.1 200
# (some lines left out)
# Deprecation: @1796083200
# Sunset: Tue, 01 Jun 2027 00:00:00 GMT
# Link: <https://mamaput.example/docs/moving-to-v2>; rel="deprecation"
```

**2. Measure who is still on it.** `LogRequestsFilter` already writes a line for every request, like `GET /v1/menu/1 -> 200 (83 ms)`, and the version is in the path. So you can count:

```bash
grep -c "GET /v1/menu" server.log    # v1
grep -c "GET /menu" server.log       # the old address
grep -c "GET /v2/menu" server.log    # v2
```

(To save the log in a file, start the app with `./mvnw spring-boot:run > server.log`.) You switch v1 off when these numbers are near zero, not when the calendar says so.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 *before* the sunset, and maybe a "please update" screen when v1 calls start returning deprecation headers.

**4. Switch it off kindly.** After the sunset date, the interceptor answers **410 Gone** and says where to go. We set the date in the past, and `/v1/menu` answered:

```json
{"type":"https://mamaput.example/problems/version-retired","title":"Version retired","status":410,"detail":"This API version has been switched off. See https://mamaput.example/docs/moving-to-v2","code":"version-retired","requestId":"0fb9fab4-2381-4d89-8ac6-568b5a0713cf"}
```

A clear 410 is far better than a confusing 404 or, worse, quietly returning v2 data to a v1 client.

## Seeing v1 retired
<!-- bite: fb251f8c-6fd5-4c9c-8d2c-3856351f144b -->

The dates Mama Put uses, as a timeline.

![Retiring v1: from 1 December 2026 every v1 and legacy answer carries Deprecation, Sunset and Link headers and usage is counted from the LogRequestsFilter access lines per mount, and from 1 June 2027, 182 days later, v1 answers 410 Gone with a problem pointing at the migration guide.](../../../images/sb4-deprecation.svg)

## The same idea everywhere
<!-- bite: 35e2b743-f383-479c-9d7d-5c93c57f9204 -->

Versioning is not only for REST routes. Anything other programs depend on has a shape, and shapes need versions:

1. **Webhooks you send** (the payments lessons): partners' code reads your payloads, so version them too.
2. **Events between services** (Splitting Out a Microservice): the notifications service reads `order.placed`. Change its shape, and you break it. Events carry a version number.
3. **gRPC** (gRPC 2): Protocol Buffers have their own rules for safe changes, and you will see they are the same rules as part 1's Step 1.

## The Java in this lesson
<!-- bite: b8f059d6-24bb-483d-b45c-4451c8e4dd55 -->

1. **`implements HandlerInterceptor` with default methods**: You only write `preHandle`. The interface already has empty versions of the other methods.
2. **`request.setAttribute` / `getAttribute`**: A place to leave a note on the request. The interceptor leaves the version there, and the controller reads it. The request ID travels the same way.
3. **`response.addHeader("Vary", ...)` twice**: `addHeader` adds a second line; `setHeader` would replace the first.
4. **`Instant.parse("2026-12-01T00:00:00Z")` and `getEpochSecond()`**: An `Instant` is one exact moment. `getEpochSecond()` counts the seconds from 1970 to it.
5. **`@Value("${mamaput.v1.sunset}") Instant sunsetAt`**: Puts a setting from `application.properties` into the constructor, and turns the text into an `Instant`.

## Your project so far
<!-- bite: f308990d-9012-49c8-8c77-cfc9117983e2 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── ChooseVersionInterceptor.java   ← NEW: Api-Version / Accept / api-version, default 1, Vary
    │   ├── UnsupportedVersionException.java ← NEW: INVALID unsupported-version
    │   ├── DeprecationInterceptor.java     ← NEW: headers now, 410 after sunset
    │   └── WebConfig.java                  ← the kitchen guard covers all three; two new interceptors
    └── menu/
        ├── MenuController.java             ← old address: present() picks the version
        ├── ViewPick.java                   ← NEW: keeps only the fields asked for
        ├── v1/MenuV1Controller.java        ← NEW: /v1/menu, DishV1View throughout
        └── v2/MenuV2Controller.java        ← NEW: /v2/menu, DishV2View + NewDishV2
```

`application.properties` also gained `mamaput.v1.sunset`. Only the changed and new files are shown.

## Common pitfalls
<!-- bite: 61ee4071-3955-4c49-84a9-af63dc6f7e8e -->

1. **Defaulting to the latest version.** Clients that send no version break on every release. Default to the oldest supported one.
2. **Header versioning without `Vary`.** Caches serve one version's answer to the other version's clients.
3. **Guard registrations left on the old paths.** A new address without the kitchen guard is open to everyone. Check every guard when you add one.
4. **No sunset date.** "Deprecated" with no end date means nobody moves.
5. **Switching off a version nobody measured.** Count the log lines first.
6. **Changing v1 while you build v2.** v1 is a promise. Even dropping `count` from the specials' `meta` would break it.

## Check your understanding
<!-- bite: 0af1b29e-6db7-440c-ac01-f0adf850fa98 -->

Try each one before you open the answer.

1. <!-- q: open id="09a54e0b81e8" -->
   Mama Put switches to header versioning and forgets the `Vary` headers. Describe a bug a customer might see.

   <details><summary>Answer</summary>

   A cache stores the v2 answer for `GET /menu/1`, then serves it to an old phone. The old app looks for `priceNaira`, finds nothing, and shows "₦undefined" or crashes.

   </details>

2. <!-- q: mcq id="480d2a72690d" -->
   v1's sunset date is 1 June 2027. A v1 request arrives on 2 June 2027. What should it get?

   - [x] 410 Gone, with a problem linking the migration guide
   - [ ] 200, with a Deprecation header
   - [ ] 404 Not Found
   - [ ] 301 redirect to v2

   <details><summary>Answer</summary>

   The deprecation interceptor answers 410 Gone with a `version-retired` problem explaining v1 was retired, and links the migration guide .

   </details>

3. <!-- q: mcq id="92faa591a42f" -->
   A client sends no version at all (no path prefix, no header). Which version should it get?

   - [x] The oldest supported version
   - [ ] The newest version
   - [ ] A 400 asking for a version
   - [ ] A random version

   <details><summary>Answer</summary>

   Defaulting to the latest breaks every client that never sent a version, on every release. The legacy mount defaults to v1.

   </details>

4. <!-- q: exact id="2b0b1a7341e0" answer="182" -->
   v1 is deprecated on 1 December 2026 and switched off on 1 June 2027. How many days do clients have to move?

   <details><summary>Answer</summary>

   182 days: December 31, January 31, February 28 (2027 is not a leap year), March 31, April 30 and May 31, which add up to 182.

   </details>

5. <!-- q: open id="ff9119606f3e" -->
   Why count requests per version from the access lines before switching v1 off?

   <details><summary>Answer</summary>

   So you know who is still on it. Switching off a version nobody measured strands real customers; the log has the version in every path, so the counts tell you when it's safe, or who to contact first.

   </details>

6. <!-- q: mcq id="a4abbf3b259f" -->
   Why format the sunset with an explicit pattern instead of `RFC_1123_DATE_TIME`?

   - [x] The RFC formatter leaves the day unpadded (`Tue, 1 Jun 2027`), which the HTTP-date grammar does not allow; the pattern prints `01`
   - [ ] `RFC_1123_DATE_TIME` uses the server's timezone
   - [ ] It prints lowercase month names
   - [ ] It cannot represent years after 2026

   <details><summary>Answer</summary>

   The built-in formatter gives `Tue, 1 Jun 2027 00:00:00 GMT`. The HTTP rules want two digits, so `EEE, dd MMM yyyy HH:mm:ss 'GMT'` in `Locale.ENGLISH` at UTC prints `Tue, 01 Jun 2027 00:00:00 GMT`.

   </details>

## Practice
<!-- bite: bd46f4ab-7690-4e4b-b465-0dc914b38b37 -->

1. In a **copy** of the project, move prices to kobo for real. Write `V006__price_kobo.sql` that adds `price_kobo integer`, fills it with `price_naira * 100`, makes it `NOT NULL`, and drops `price_naira`. Do the same for orders (`total_naira` → `total_kobo`, `Order.totalKobo`). Change `Dish` to carry kobo, update both view presenters (v1 divides by 100, v2 shows it as is), and drop `NewDishV2`'s whole-naira refusal. Keep it as a copy: the lessons after this one still store whole naira.
2. Give each version its own allowed `fields` and sort fields (`priceNaira` in v1, `price` in v2 — the sort needs its translation into `SORT_COLUMNS` at the same time), so `GET /v2/menu?fields=priceNaira` is a 400.
3. Try all three header styles against the legacy mount: `-H "Api-Version: 2"`, `-H "Accept: application/vnd.mamaput.v2+json"`, and `?api-version=2`. Then start the app with yesterday as the sunset (`MAMAPUT_V1_SUNSET=... ./mvnw spring-boot:run`; Spring reads settings from variables like this too) and check that v1 answers 410 while v2 still answers 200.

**Done when**, in the copy, v1 and v2 show the same dish correctly after the kobo migration, ₦1,499.50 can be created through v2 and shows as 1499.5 in v1, v1 responses carry `Deprecation` and `Sunset` headers, and the counts from the log show each of the three addresses on its own.

## Before moving on
<!-- bite: a3cdeacd-0537-4c2f-b904-489963e51b5f -->

Mama Put API can now change without breaking anyone: breaking changes go in a new version, versions differ only at the edge, and old versions are announced, measured and retired properly.

But how does the phone app team *know* what v2 looks like? Right now they read our code, or ask us on WhatsApp. Every field, every query parameter, every error code exists only in Java files they cannot see. They need documentation, and it must never fall out of date with the code. That is OpenAPI, and a tool can write it by reading the controllers we just built.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]]. The records learn to describe themselves, so the document can be printed from the code.

## Related
<!-- bite: 3507e24a-52bb-4949-966c-b119a1e7ea28 -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Previous: Versioning 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing an API that needs fewer versions
- [[backend/frameworks/nestjs/index|NestJS]] — has URI, header and media-type versioning built in, for comparison

## About this lesson
<!-- bite: bf2feab7-8669-4381-88b6-7ec4c47464ce -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All eight operations were tried on all three addresses, with and without the staff key, along with the three ways of asking for v2 and the three headers. With the sunset in the past, `/menu` and `/v1/menu` answered 410 and `/v2/menu` answered 200. Two things were taken out on purpose: with the guard only on `/menu/**`, strangers could write to v1 and v2; without `@Validated`, a bad `limit` got a 400 that didn't say what was wrong. Not run: practice tasks 1 and 2.
- **Level:** Intermediate. Lesson 23, part 2 of 2 on versioning, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a controller per version over one shared service, choosing a version from headers with `Vary`, defaulting to the oldest version, the `Deprecation`, `Sunset` and `Link` headers, usage counted from access-log lines, and 410 after the sunset date.
