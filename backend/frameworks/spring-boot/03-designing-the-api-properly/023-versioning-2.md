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

Spring has no blueprint factory to parameterise, so part 1's mechanism decision becomes literal: one controller class per mount, in subpackages `menu/v1` and `menu/v2`, each a thin delegation to the one `MenuService` presenting through its own records. Here is v1 complete — eight operations, the same eight the menu has always had:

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
        return new Envelope<>(data, null);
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
        return new Envelope<>(updated, null);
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

Two notes before v2. First, field selection now runs *after* presenting, on the view: `ViewPick.pick` converts the presented record to an ordered map (Jackson, via `convertValue`) and keeps `id` plus the requested fields. One wart, named: the `fields` allow-list is still Listing 1's v1 list in every mount, so `fields=price` on v1 (or `fields=priceNaira` on v2) is refused or dropped against the wrong list until the Practice gives each version its own. Second, the `Location` on a created dish is built from the controller's own mount constant, so each version points into itself — the job `req.baseUrl` did for the sibling Express routers.

`ViewPick`, the small helper both versioned controllers share (in `menu/ViewPick.java` — field selection after presenting, on the version's own shape; `public`, because the versioned controllers live in the `menu.v1` and `menu.v2` subpackages and Java package-private access does not cross packages):

```java
package com.mamaput.mamaput.menu;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class ViewPick {

    private static final ObjectMapper MAPPER = new ObjectMapper();

    private ViewPick() {
    }

    public static Object pick(Object view, List<String> fields) {
        if (fields == null || fields.isEmpty()) {
            return view;
        }
        Map<String, Object> presented = MAPPER.convertValue(view, LinkedHashMap.class);
        LinkedHashMap<String, Object> picked = new LinkedHashMap<>();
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

v2 is the same eight delegations with its view and input records — printed in full, compactly, so the shape is checkable line by line:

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
        return new Envelope<>(data, null);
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
        return new Envelope<>(updated, null);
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

And the legacy `MenuController` — Listing 1's class, `@RequestMapping("/menu")` unchanged, its eight methods v1's with one difference: the presenter is chosen per request by the header interceptor of Step 2, which stamps its decision as a request attribute. Its list, get and add methods show the shape; the other five are v1's methods with `present(request, dish)` in place of `DishV1View.of(dish)`:

```java
    private Object present(HttpServletRequest request, Dish dish) {
        String asked = (String) request.getAttribute("apiVersion");
        return "2".equals(asked) ? DishV2View.of(dish) : DishV1View.of(dish);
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
    public Envelope<?> getDish(HttpServletRequest request, @PathVariable long dishId) {
        return new Envelope<>(present(request, menuService.getOrThrow(dishId)), null);
    }
```

(Handlers that need the request take an `HttpServletRequest request` parameter — Spring injects it.) One more legacy honesty note: the header choice chooses how dishes are *shown* on this mount; creation through the legacy paths still reads the v1 `NewDish` body even when `Api-Version: 2` presents the answer in v2 shape. Then every mount answers at once:

```bash
curl -s http://localhost:8080/v1/menu/1
# {"data":{"id":1,"name":"Jollof rice","priceNaira":1500,...}}

curl -s http://localhost:8080/v2/menu/1
# {"data":{"id":1,"name":"Jollof rice","price":{"amount":150000,"currency":"NGN"},...}}

curl -s http://localhost:8080/menu/1
# {"data":{"id":1,"name":"Jollof rice","priceNaira":1500,...}}   (legacy alias: v1 by default)
```

Same dish, same database row, two shapes. Old phones keep working; new phones get kobo. What about the old, unversioned paths like `/menu` that last month's app calls? The legacy controller above *is* that alias, serving v1 shape by default, so nothing breaks today. Registration order does not arise: `/menu`, `/v1/menu` and `/v2/menu` are different prefixes entirely, not rivals for one path.

## Seeing the mounts
<!-- bite: 6b3d059a-730b-45ed-9589-bb36eba731a1 -->

Three menu controllers over one shared service, and orders deliberately untouched.

![Three menu controller classes mount the same eight operations over one shared MenuService: the legacy /menu alias defaulting to the v1 shape, /v1/menu presenting through DishV1View, and /v2/menu through DishV2View, while the one OrdersController keeps serving /orders unchanged.](../../../images/sb4-version-mounts.svg)

## Step 2: the header way
<!-- bite: dce6917f-9bdd-4b76-9438-078b3902231d -->

If you would rather keep URLs clean, the same choice can ride the headers. A small interceptor decides, stamps its decision as a request attribute, and tells caches the answer depends on it — Middleware's guard home, doing a second kind of work:

```java
package com.mamaput.mamaput.shared;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.List;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import org.springframework.web.servlet.HandlerInterceptor;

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

with its refusal in the door's vocabulary:

```java
package com.mamaput.mamaput.shared;

public class UnsupportedVersionException extends ApiException {

    public UnsupportedVersionException(String asked) {
        super(ErrorKind.INVALID, "unsupported-version",
                "API version " + asked + " is not supported. Use one of: 1, 2.");
    }
}
``` It reads the header way, the media type way and the query way, in that order, and falls back to **"1"**. That one interceptor covers three of the four styles. It is registered in `WebConfig` for the legacy mount only (the path mounts need no choosing — the class *is* the choice), after the existing kitchen guard and after Step 3's deprecation interceptor, so a retired mount refuses as retired whatever header arrived, and only surviving requests reach a presenter choice:

```java
        registry.addInterceptor(kitchenOnlyInterceptor)
                .addPathPatterns("/menu", "/menu/**", "/v1/menu", "/v1/menu/**",
                        "/v2/menu", "/v2/menu/**", "/orders", "/orders/**");
        registry.addInterceptor(deprecationInterceptor)
                .addPathPatterns("/v1/menu", "/v1/menu/**", "/menu", "/menu/**");
        registry.addInterceptor(chooseVersionInterceptor)
                .addPathPatterns("/menu", "/menu/**");
```

(The kitchen guard's registration widens to the new prefixes in the same edit — guards that only cover the old paths would leave `/v2/menu` writes open, which is exactly the kind of hole versioning must not open.)

`addHeader("Vary", ...)` matters more than it looks. It adds a `Vary` header to the response, telling any cache in between (a CDN, a proxy, the phone's own cache) "the answer depends on this request header". Without it, a cache could store the v2 answer for `GET /menu/1` and hand it to a v1 client, whose app then looks for `priceNaira` and shows "₦undefined". With path versioning you do not need `Vary`, because the URLs are different. That is one of the quiet reasons path versioning is popular.

What should the default be when a client sends no version? **The oldest supported version**, so clients that never heard of versioning keep getting what they always got. Defaulting to "latest" means every new version breaks them.

## Step 3: deprecating v1
<!-- bite: 28f6330c-d9f9-4f61-8711-986a286f2ae9 -->

A version you never retire is a version you maintain forever. Retiring one well is four things.

**1. Tell clients, in every response.** Two standard headers do this. `Deprecation` says when the version was deprecated (as `@<epoch seconds>`), and `Sunset` says when it stops working (as an HTTP date). A `Link` points to the migration guide. In Spring these ride an interceptor in the Middleware guard home — registered above for the `/v1` mount and the legacy alias, never for `/v2` or `/orders`:

```java
package com.mamaput.mamaput.shared;

import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class DeprecationInterceptor implements HandlerInterceptor {

    private static final Instant DEPRECATED_AT = Instant.parse("2026-12-01T00:00:00Z");
    private static final Instant SUNSET_AT = Instant.parse("2027-06-01T00:00:00Z");
    private static final String GUIDE = "https://mamaput.ng/docs/moving-to-v2";

    // HTTP-date day is two digits; Java's RFC_1123_DATE_TIME leaves it unpadded
    // ("Tue, 1 Jun 2027 ..."), which the header grammar does not allow. Hence the pattern.
    private static final DateTimeFormatter SUNSET_FORMAT =
            DateTimeFormatter.ofPattern("EEE, dd MMM yyyy HH:mm:ss 'GMT'", Locale.ENGLISH)
                    .withZone(ZoneOffset.UTC);

    private final ObjectMapper objectMapper;

    public DeprecationInterceptor(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) throws Exception {
        if (!Instant.now().isBefore(SUNSET_AT)) {
            Object id = request.getAttribute("requestId");
            Problem body = new Problem(
                    "https://mamaput.ng/problems/version-retired",
                    "Version retired",
                    HttpStatus.GONE.value(),
                    "This API version stopped working on 2027-06-01. See " + GUIDE,
                    "version-retired",
                    id == null ? null : id.toString(),
                    null);
            response.setStatus(HttpStatus.GONE.value());
            response.setContentType("application/problem+json");
            objectMapper.writeValue(response.getWriter(), body);
            return false;
        }
        response.setHeader("Deprecation", "@" + DEPRECATED_AT.getEpochSecond());
        response.setHeader("Sunset", SUNSET_FORMAT.format(SUNSET_AT));
        response.setHeader("Link", "<" + GUIDE + ">; rel=\"deprecation\"");
        System.out.println("deprecated-version-used v1 " + request.getRequestURI());
        return true;
    }
}
```

Read the sunset refusal with Errors and Structured Responses 2 open: an interceptor returning `false` owns a complete answer (status, content type, body — request ID included from the filter's attribute), exactly the kitchen guard's shape, because the advice never sees a refusal. The sunset date format is a verified catch from scratch while writing: `DateTimeFormatter.RFC_1123_DATE_TIME` prints `Tue, 1 Jun 2027 00:00:00 GMT` — day unpadded — while the HTTP-date grammar wants `01`. The pattern above prints the legal form; the same scratch check pinned the epoch: `@1796083200` for 2026-12-01.

```bash
curl -si http://localhost:8080/v1/menu/1 | head -8
# HTTP/1.1 200 OK
# Deprecation: @1796083200
# Sunset: Tue, 01 Jun 2027 00:00:00 GMT
# Link: <https://mamaput.ng/docs/moving-to-v2>; rel="deprecation"
```

**2. Measure who is still on it — from the access lines this app already prints.** `LogRequestsFilter` (Middleware) logs every request as `GET /v1/menu/1 -> 200 (2 ms)`, version inside the path. That is this subject's counter until Observability 2 (a metrics arc) — there is no metrics registry yet, and access lines are honest counts today:

```bash
grep -c "GET /v1/menu" server.log    # v1 path-mount callers
grep -c "GET /menu" server.log       # legacy alias callers (note: also matches /v1 and /v2 lines)
grep -c "GET /v2/menu" server.log    # v2 path-mount callers
```

(Count the legacy mount as `GET /menu/` with the trailing slash, or anchor the pattern — `GET /menu` is a substring of the other two, and a retirement decision deserves exact counts. The deprecation interceptor's own `deprecated-version-used` line above corroborates per request.) You switch v1 off when these numbers are near zero, not when the calendar says so.

**3. Tell people directly.** Headers are for programs. Humans need an email, a changelog entry, a note in the docs. If the phone app is yours, ship an update that moves to v2 *before* the sunset, and maybe a "please update" screen when v1 calls start returning deprecation headers.

**4. Switch it off kindly.** After the sunset date, the interceptor above answers **410 Gone** with a problem that says what happened and where to go. A clear 410 is far better than a confusing 404 or, worse, quietly returning v2 data to a v1 client.

## Seeing v1 retired
<!-- bite: fb251f8c-6fd5-4c9c-8d2c-3856351f144b -->

The dates Mama Put uses, as a timeline.

![Retiring v1: from 1 December 2026 every v1 and legacy answer carries Deprecation, Sunset and Link headers and usage is counted from the LogRequestsFilter access lines per mount, and from 1 June 2027, 182 days later, v1 answers 410 Gone with a problem pointing at the migration guide.](../../../images/sb4-deprecation.svg)

## The same idea everywhere
<!-- bite: 35e2b743-f383-479c-9d7d-5c93c57f9204 -->

Versioning is not only for REST routes. Anything other programs depend on has a shape, and shapes need versions:

1. **Webhooks you send** (the payments arc): partners' code reads your payloads, so version them too.
2. **Events between services** (Splitting Out a Microservice): the notifications service reads `order.placed`. Change its shape, and you break it. Events carry a version number.
3. **gRPC** (gRPC 2): Protocol Buffers have their own rules for safe changes, and you will see they are the same rules as part 1's Step 1.

## The Java in this lesson
<!-- bite: b8f059d6-24bb-483d-b45c-4451c8e4dd55 -->

1. **`implements HandlerInterceptor` with default methods**: Spring's interceptor interface lets `preHandle` stand alone — `postHandle` and `afterCompletion` keep their no-op defaults. The kitchen guard and both new interceptors use the same one-method shape.
2. **`request.setAttribute` / `getAttribute`**: Request-scoped scratch space, the same mechanism Errors and Structured Responses 2 used for the request ID stamp. The version choice travels from interceptor to handler without a parameter in every signature.
3. **`response.addHeader("Vary", ...)` twice**: Two `Vary` lines, one per deciding header — the servlet API's way to say the representation varies on both.
4. **`Instant.parse("2026-12-01T00:00:00Z")` and `getEpochSecond()`**: `java.time` instants format the `Deprecation` header's `@<seconds>` directly. The sunset HTTP-date needs the explicit pattern (see Step 3) — `withZone(ZoneOffset.UTC)` pins the `GMT` zone the grammar wants, on any server timezone.
5. **`HttpServletRequest` as a handler parameter**: Spring injects the current request into any handler that declares it — the legacy controller's presenter choice needs nothing more.

## Your project so far
<!-- bite: f308990d-9012-49c8-8c77-cfc9117983e2 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── shared/
    │   ├── ChooseVersionInterceptor.java   ← NEW: Api-Version / Accept / api-version, default 1, Vary
    │   ├── UnsupportedVersionException.java ← NEW: INVALID unsupported-version
    │   ├── DeprecationInterceptor.java     ← NEW: headers now, 410 after sunset
    │   └── WebConfig.java                  ← kitchen guard widened; deprecation and choose registered
    └── menu/
        ├── MenuController.java             ← legacy /menu: present() per request (header way)
        ├── ViewPick.java                   ← NEW: pick presented views by fields
        ├── v1/MenuV1Controller.java        ← NEW: /v1/menu, DishV1View throughout
        └── v2/MenuV2Controller.java        ← NEW: /v2/menu, DishV2View + NewDishV2
```

Only the changed and new files are shown. `OrdersController` is untouched — orders carry no version in this arc.

## Common pitfalls
<!-- bite: 61ee4071-3955-4c49-84a9-af63dc6f7e8e -->

1. **Defaulting to the latest version.** Clients that send no version break on every release. Default to the oldest supported one.
2. **Header versioning without `Vary`.** Caches serve one version's answer to the other version's clients.
3. **Guard registrations left on the old paths.** Widening mounts without widening the kitchen guard's path patterns leaves `/v2/menu` writes open. Versioning edits are also security edits — check every registration.
4. **No sunset date.** "Deprecated" with no end date means nobody moves.
5. **Switching off a version nobody measured.** Count per mount from the access lines, and look before you pull the plug.
6. **Counting `GET /menu` by substring.** It matches the `/v1` and `/v2` lines too. Anchor retirement counts.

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

   The deprecation interceptor answers 410 Gone with a `version-retired` problem explaining v1 was retired, and links the migration guide — written by the interceptor itself, request ID included, in the kitchen guard's shape.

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

   So you know who is still on it. Switching off a version nobody measured strands real customers; the `LogRequestsFilter` lines put the version in every path, so the counts (`GET /v1/menu`, anchored `GET /menu/`) tell you when it is safe, or who to contact first. No metrics arc exists yet in this subject — access lines are the honest counter today.

   </details>

6. <!-- q: mcq id="a4abbf3b259f" -->
   Why format the sunset with an explicit pattern instead of `RFC_1123_DATE_TIME`?

   - [x] The RFC formatter leaves the day unpadded (`Tue, 1 Jun 2027`), which the HTTP-date grammar does not allow; the pattern prints `01`
   - [ ] `RFC_1123_DATE_TIME` uses the server's timezone
   - [ ] It prints lowercase month names
   - [ ] It cannot represent years after 2026

   <details><summary>Answer</summary>

   Verified on scratch while writing: the built-in formatter gave `Tue, 1 Jun 2027 00:00:00 GMT`; the grammar wants two digits, so `EEE, dd MMM yyyy HH:mm:ss 'GMT'` in `Locale.ENGLISH` at UTC prints `Tue, 01 Jun 2027 00:00:00 GMT`.

   </details>

## Practice
<!-- bite: bd46f4ab-7690-4e4b-b465-0dc914b38b37 -->

1. Move prices to kobo for real. Write `V005__price_kobo.sql` that adds `price_kobo integer`, fills it with `price_naira * 100`, makes it `NOT NULL`, and drops `price_naira`. Do the same for orders (`total_naira` → `total_kobo`, `Order.totalKobo`). Change `Dish` to carry kobo, update both view presenters (v1 divides by 100, v2 shows it as is), and drop `NewDishV2`'s whole-naira refusal. From here on, the lessons use kobo.
2. Give each version its own allowed `fields` and sort fields (`priceNaira` in v1, `price` in v2 — the sort needs its translation into `SORT_COLUMNS` at the same time), so `GET /v2/menu?fields=priceNaira` is a 400.
3. Try all three header styles against the legacy mount: `-H "Api-Version: 2"`, `-H "Accept: application/vnd.mamaput.v2+json"`, and `?api-version=2`. Then set the sunset to yesterday in a scratch copy and confirm v1 answers 410 while v2 still answers 200.

**Done when** v1 and v2 show the same dish correctly after the kobo migration, ₦1,499.50 can be created through v2 and shows as 1499.5 in v1, v1 responses carry `Deprecation` and `Sunset` headers, and the counts from the access lines separate the three mounts cleanly.

## Before moving on
<!-- bite: a3cdeacd-0537-4c2f-b904-489963e51b5f -->

Mama Put API can now change without breaking anyone: breaking changes go in a new version, versions differ only at the edge, and old versions are announced, measured and retired properly.

But how does the phone app team *know* what v2 looks like? Right now they read our code, or ask us on WhatsApp. Every field, every query parameter, every error code exists only in Java files they cannot see. They need documentation, and it must never fall out of date with the code. That is OpenAPI — and in this subject it is generated by scanning the very controllers we just built.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/024-api-docs-1|API Docs with OpenAPI 1]]. The records learn to describe themselves, so the document can be printed from the code.

## Related
<!-- bite: 3507e24a-52bb-4949-966c-b119a1e7ea28 -->

- [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Previous: Versioning 1]]
- [[backend/03-api-engineering/01-rest-resources-1/index|APIs and REST]] — designing an API that needs fewer versions
- [[backend/frameworks/nestjs/index|NestJS]] — has URI, header and media-type versioning built in, for comparison

## About this lesson
<!-- bite: bf2feab7-8669-4381-88b6-7ec4c47464ce -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/03-designing-the-api-properly/022-versioning-2|Versioning 2: Running Two Versions and Retiring One]]. Written from that lesson in Spring idiom (three controller classes over the one service where Express mounts routers, an interceptor pair in the Middleware guard home where Express uses middleware, caller counting from `LogRequestsFilter` access lines because this subject has no metrics yet), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21 as the full tree of this lesson's end state, and the date arithmetic was executed in a scratch harness (the `RFC_1123_DATE_TIME` unpadded-day catch, the pattern's `Tue, 01 Jun 2027 00:00:00 GMT`, epoch 1796083200, 182 days) — interceptor ordering and header persistence into handler-written responses, the advice's handling of an interceptor-thrown `ApiException`, Jackson's record-to-map conversion and every HTTP answer are not observed and are on this batch's live-check list. Lessons pin `postgres:17`.
- **Level:** Intermediate. Lesson 23, part 2 of 2 on versioning, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a controller per version over one shared service, choosing a version from headers with `Vary`, defaulting to the oldest version, the `Deprecation`, `Sunset` and `Link` headers, usage counted from access-log lines, and 410 after the sunset date.
