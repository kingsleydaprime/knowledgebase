---
id: 753a1d3b-f841-4fa5-98b8-b8d6a8bf66b5
---

# Short Links 1: Codes, Safe Destinations and Redirects

**A short link is a small code that stands for a long address.**

## Before you start
<!-- bite: 79631fd6-3ced-498a-a857-237a240abed7 -->

You should have the roles from [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]], and the headers from [[backend/frameworks/spring-boot/04-who-can-do-what/032-security-1|Security 1]].

After this lesson you will be able to:

1. Make short codes that are never the same, without checking.
2. Stop your links from leading people to somebody else's page.
3. Choose between `301`, `302`, `404` and `410`, and say why.

## What a short link is
<!-- bite: d9e97f0f-8a54-41b4-b607-8c9af9fa104d -->

Mama wants to send a text message: "Friday special! Look:" and then this address:

```text
https://mamaput.example/menu?dish=jollof&utm_source=sms&utm_campaign=friday-special
```

That's 83 characters, and a message has 160. So we make `https://mamaput.example/l/1000`, which has 30. The database knows which address belongs to `1000`. Whoever opens the short one is sent to the long one.

This lesson makes the links. The next one makes them fast, for the moment when thousands of people tap on the same one.

## Think of it like this
<!-- bite: dac10002-116b-4ba9-8820-9f871a71c251 -->

You leave your coat at a party and get a ticket with a number. The ticket says nothing about your coat. It's just short, and somebody has a list. The numbers are given out in order, so nobody ever gets the same one.

**Where the picture stops working.** A coat ticket is for one person, once. Our link is for everybody who sees it, as often as they like.

## Terms used in this lesson
<!-- bite: 71e43d34-dfd5-4721-9de8-37eff395d51f -->

1. **Code**: The short part, such as `1000`.
2. **Redirect**: An answer that says "go there instead". It has a status that starts with 3, and a `Location` header.
3. **Base 62**: Writing numbers with 62 digits instead of 10: `0` to `9`, `a` to `z`, `A` to `Z`.
4. **Sequence**: A counter in PostgreSQL. It never gives out the same number twice, even if two people ask at the same moment.
5. **Open redirect**: A link on a trusted site that leads anywhere. Thieves love them.

**About the name in this lesson.** Nobody can own a name that ends in `.example`. It's reserved for books and lessons, so none of our links leads to a real site.

## Step 1: from numbers to codes
<!-- bite: 84140ac9-2ba8-4b32-ab74-f8fcb87df56d -->

We could take five letters by chance. But then two links may get the same code sooner or later, so we'd have to check each time, and try again.

It's easier to count. Every link gets the next number, and we write that number with 62 digits. Different numbers always give different codes. There's nothing to check.

`links/Base62.java`:

```java
package com.mamaput.mamaput.links;

/** Writes numbers with 62 digits instead of 10, so they get shorter. */
public final class Base62 {

    private static final String DIGITS =
            "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";

    private Base62() {
    }

    /** For numbers from 0 up. */
    public static String of(long number) {
        StringBuilder code = new StringBuilder();
        long rest = number;
        do {
            code.append(DIGITS.charAt((int) (rest % 62)));   // the last digit comes first
            rest /= 62;
        } while (rest > 0);
        return code.reverse().toString();
    }
}
```

You know this from ordinary numbers: 1,000,000 divided by 10 leaves the last digit. Here we divide by 62:

| Divide | Result | Remainder | Digit |
|---|---|---|---|
| 1,000,000 ÷ 62 | 16,129 | 2 | `2` |
| 16,129 ÷ 62 | 260 | 9 | `9` |
| 260 ÷ 62 | 4 | 12 | `c` |
| 4 ÷ 62 | 0 | 4 | `4` |

Read the digits from the bottom to the top: `4c92`.

![Numbers and their codes in base 62: 238,328 is 1000, the next number is 1001, and 1,000,000 is 4c92. Four characters are enough up to 14,776,335, which is four times the letter Z.](../../../images/sb8-base62.svg)

**What this costs us.** Whoever gets `1000` can try `1001`. For links on a flyer that's fine, because everybody may see them. For something private, such as a receipt, take a long random code. And `0` and `O`, or `l` and `1`, look alike. Our links are for tapping. If people had to type them from paper, we'd leave those letters out.

## Step 2: the table
<!-- bite: 67a46bc9-443a-4609-8926-60a53403d2a6 -->

`db/migration/V018__links.sql`:

```sql
-- 238328 is 62 * 62 * 62, the first number that has four digits in base 62.
CREATE SEQUENCE link_ids START 238328;

CREATE TABLE links (
    code        text        PRIMARY KEY,
    url         text        NOT NULL CHECK (length(url) <= 2000),
    created_by  bigint      NOT NULL REFERENCES users (id),
    created_at  timestamptz NOT NULL DEFAULT now(),
    expires_at  timestamptz,             -- a special ends by itself
    disabled_at timestamptz,             -- or the staff ends it
    clicks      bigint      NOT NULL DEFAULT 0
);
CREATE INDEX links_newest ON links (created_at DESC);
```

We start at 238,328, so that the first code is `1000` and not `1`. All codes have at least four characters, and nobody sees that we only have three links. Up to `ZZZZ` there's room for 14.5 million links.

`links/Link.java`:

```java
package com.mamaput.mamaput.links;

import java.time.Instant;
import java.time.OffsetDateTime;

public record Link(String code, String url, OffsetDateTime createdAt,
                   OffsetDateTime expiresAt, OffsetDateTime disabledAt, long clicks) {

    public boolean hasEnded(Instant now) {
        return disabledAt != null || (expiresAt != null && !now.isBefore(expiresAt.toInstant()));
    }
}
```

`links/LinksRepository.java`:

```java
package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.List;
import java.util.Optional;

public interface LinksRepository {

    Link create(String url, long createdBy, OffsetDateTime expiresAt);

    /** Counts a click, and says where the link goes. */
    Optional<Link> click(String code);

    /** Switches it off. If it's off already, it keeps the first time. */
    Optional<Link> disable(String code);

    List<Link> newest(int limit);
}
```

`links/PgLinksRepository.java`:

```java
package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.RowMapper;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgLinksRepository implements LinksRepository {

    private static final RowMapper<Link> LINK = (rs, rowNum) -> new Link(
            rs.getString("code"), rs.getString("url"), rs.getObject("created_at", OffsetDateTime.class),
            rs.getObject("expires_at", OffsetDateTime.class), rs.getObject("disabled_at", OffsetDateTime.class),
            rs.getLong("clicks"));

    private final NamedParameterJdbcTemplate jdbc;

    public PgLinksRepository(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public Link create(String url, long createdBy, OffsetDateTime expiresAt) {
        long number = jdbc.queryForObject("SELECT nextval('link_ids')", Map.of(), Long.class);
        Map<String, Object> params = new HashMap<>();   // Map.of doesn't allow null
        params.put("code", Base62.of(number));
        params.put("url", url);
        params.put("createdBy", createdBy);
        params.put("expiresAt", expiresAt);
        return jdbc.queryForObject("""
                INSERT INTO links (code, url, created_by, expires_at)
                VALUES (:code, :url, :createdBy, :expiresAt) RETURNING *""", params, LINK);
    }

    @Override
    public Optional<Link> click(String code) {
        return jdbc.query("UPDATE links SET clicks = clicks + 1 WHERE code = :code RETURNING *",
                Map.of("code", code), LINK).stream().findFirst();
    }

    @Override
    public Optional<Link> disable(String code) {
        return jdbc.query("""
                UPDATE links SET disabled_at = coalesce(disabled_at, now()) WHERE code = :code RETURNING *""",
                Map.of("code", code), LINK).stream().findFirst();
    }

    @Override
    public List<Link> newest(int limit) {
        return jdbc.query("SELECT * FROM links ORDER BY created_at DESC LIMIT :limit", Map.of("limit", limit), LINK);
    }
}
```

`click` counts and reads in one statement. If the insert in `create` fails, its number is lost, and there's a gap. That's no problem: we have enough numbers.

`links/InMemoryLinksRepository.java` is for the app without a database:

```java
package com.mamaput.mamaput.links;

import java.time.OffsetDateTime;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.UnaryOperator;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryLinksRepository implements LinksRepository {

    private final Map<String, Link> links = new LinkedHashMap<>();
    private long nextNumber = 238328;

    @Override
    public synchronized Link create(String url, long createdBy, OffsetDateTime expiresAt) {
        Link link = new Link(Base62.of(nextNumber++), url, OffsetDateTime.now(), expiresAt, null, 0);
        links.put(link.code(), link);
        return link;
    }

    @Override
    public Optional<Link> click(String code) {
        return change(code, link -> new Link(link.code(), link.url(), link.createdAt(),
                link.expiresAt(), link.disabledAt(), link.clicks() + 1));
    }

    @Override
    public Optional<Link> disable(String code) {
        return change(code, link -> link.disabledAt() != null ? link : new Link(link.code(), link.url(),
                link.createdAt(), link.expiresAt(), OffsetDateTime.now(), link.clicks()));
    }

    private synchronized Optional<Link> change(String code, UnaryOperator<Link> how) {
        return Optional.ofNullable(links.computeIfPresent(code, (same, link) -> how.apply(link)));
    }

    @Override
    public synchronized List<Link> newest(int limit) {
        return new ArrayList<>(links.values()).reversed().stream().limit(limit).toList();
    }
}
```

## Step 3: links may only lead to our own pages
<!-- bite: d08426a5-0b76-41fd-acc1-8b2508f93b4e -->

Imagine this message: "Your order failed. Pay again: `https://mamaput.example/l/5xQ2`". It looks real, because it really is our site. If the link leads to a copy of the Paystack page, Ada loses her money, and trusts nobody called Mama Put again.

Only the staff can make links, but a staff account can be stolen. So we keep a list of allowed hosts. In `application.properties`:

```properties
mama.put.public-url=${PUBLIC_URL:http://localhost:8080}
mama.put.link-hosts=${LINK_HOSTS:mamaput.example,www.mamaput.example}
```

`links/LinksService.java`:

```java
package com.mamaput.mamaput.links;

import java.net.URI;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

@Service
public class LinksService {

    private final LinksRepository links;
    private final Set<String> allowedHosts;

    public LinksService(LinksRepository links, @Value("${mama.put.link-hosts}") Set<String> allowedHosts) {
        this.links = links;
        this.allowedHosts = allowedHosts;
    }

    public Link create(NewLink input, long createdBy) {
        return links.create(checked(input.url()), createdBy, input.expiresAt());
    }

    public Optional<Link> click(String code) {
        // Whatever else somebody types, the database needn't see it.
        return code.matches("[0-9a-zA-Z]{4,11}") ? links.click(code) : Optional.empty();
    }

    public Link disable(String code) {
        return links.disable(code).orElseThrow(() -> new LinkNotFoundException(code));
    }

    public List<Link> newest() {
        return links.newest(100);
    }

    /** Our links may only lead to our own pages. */
    private String checked(String url) {
        URI uri;
        try {
            uri = URI.create(url.trim());
        } catch (IllegalArgumentException ex) {
            throw new BadDestinationException("This isn't a valid address.");
        }
        if (!"https".equalsIgnoreCase(uri.getScheme())) {
            throw new BadDestinationException("The address must start with https://.");
        }
        if (uri.getRawUserInfo() != null || uri.getPort() != -1) {
            throw new BadDestinationException("The address can't have a user name or a port.");
        }
        if (uri.getHost() == null || !allowedHosts.contains(uri.getHost().toLowerCase(Locale.ROOT))) {
            throw new BadDestinationException("A short link can only lead to: " + String.join(", ", allowedHosts));
        }
        return uri.toASCIIString();   // a header can't hold letters like ọ
    }
}
```

**Why not just look whether the text contains `mamaput.example`?** Because all of these do:

| Address | Where it really leads |
|---|---|
| `https://evil.example/mamaput.example` | `evil.example` |
| `https://evilmamaput.example/pay` | another name. Anybody can buy one that looks like ours |
| `https://mamaput.example.evil.example/pay` | `evil.example` |
| `https://mamaput.example@evil.example/pay` | `evil.example`. The first part is a user name |

So `URI` takes the address apart, and we compare the *whole* host with our list. If `URI` can't read it, we refuse it. A browser is more patient there. It might read `https://mamaput.example\@evil.example` in its own way, so we don't let such an address in at all.

The two exceptions, `links/BadDestinationException.java` and `links/LinkNotFoundException.java`:

```java
package com.mamaput.mamaput.links;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadDestinationException extends ApiException {

    public BadDestinationException(String message) {
        super(ErrorKind.RULE_BROKEN, "bad-destination", message);
    }
}
```

```java
package com.mamaput.mamaput.links;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class LinkNotFoundException extends ApiException {

    public LinkNotFoundException(String code) {
        super(ErrorKind.NOT_FOUND, "link-not-found", "There's no short link " + code + ".");
    }
}
```

## Step 4: the staff makes links
<!-- bite: 6a75da03-16d1-4012-a0ad-119d1b1bec92 -->

A new permission in `auth/Action.java`: after `PAYMENTS_REFUND("payments:refund")`, add `LINKS_WRITE("links:write")`. In `auth/Policy.java`, the staff gets it:

```java
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL, JOBS_READ, JOBS_RUN, PAYMENTS_REFUND,
                 LINKS_WRITE -> isStaff(actor);
```

`links/NewLink.java` is what they send, and `links/LinkView.java` is what they see:

```java
package com.mamaput.mamaput.links;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;
import jakarta.validation.constraints.Future;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import java.time.OffsetDateTime;

@JsonIgnoreProperties(ignoreUnknown = true)
public record NewLink(
        @NotBlank @Size(max = 2000) String url,
        @Future OffsetDateTime expiresAt) {
}
```

```java
package com.mamaput.mamaput.links;

import com.fasterxml.jackson.annotation.JsonInclude;
import java.time.OffsetDateTime;

/** What the staff sees. */
@JsonInclude(JsonInclude.Include.NON_NULL)
public record LinkView(String code, String shortUrl, String url, OffsetDateTime createdAt,
                       OffsetDateTime expiresAt, OffsetDateTime disabledAt, long clicks) {

    public static LinkView of(Link link, String publicUrl) {
        return new LinkView(link.code(), publicUrl + "/l/" + link.code(), link.url(), link.createdAt(),
                link.expiresAt(), link.disabledAt(), link.clicks());
    }
}
```

`links/LinksController.java`:

```java
package com.mamaput.mamaput.links;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import com.mamaput.mamaput.shared.Envelope;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Short links")
@RestController
@RequestMapping("/links")
public class LinksController {

    private final LinksService linksService;
    private final String publicUrl;

    public LinksController(LinksService linksService, @Value("${mama.put.public-url}") String publicUrl) {
        this.linksService = linksService;
        this.publicUrl = publicUrl;
    }

    @Operation(summary = "Make a short link to one of our pages")
    @PostMapping
    @RequiresPermission(Action.LINKS_WRITE)
    public ResponseEntity<Envelope<LinkView>> create(AuthUser currentUser, @Valid @RequestBody NewLink input) {
        LinkView view = LinkView.of(linksService.create(input, currentUser.id()), publicUrl);
        return ResponseEntity.created(URI.create(view.shortUrl())).body(new Envelope<>(view, null));
    }

    @Operation(summary = "The newest 100 links, with their clicks")
    @GetMapping
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<List<LinkView>> list() {
        return new Envelope<>(linksService.newest().stream()
                .map(link -> LinkView.of(link, publicUrl)).toList(), null);
    }

    @Operation(summary = "Switch a link off, for good")
    @PostMapping("/{code}/disable")
    @RequiresPermission(Action.LINKS_WRITE)
    public Envelope<LinkView> disable(@PathVariable String code) {
        return new Envelope<>(LinkView.of(linksService.disable(code), publicUrl), null);
    }
}
```

## Step 5: following a link
<!-- bite: 95ebfb20-2132-4089-a89f-1cb31fc574b0 -->

`links/FollowLinkController.java`:

```java
package com.mamaput.mamaput.links;

import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.time.Clock;
import java.util.Optional;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RestController;

/** For people with a phone in their hand, so its errors are small pages and not JSON. */
@Tag(name = "Short links")
@RestController
public class FollowLinkController {

    private final LinksService linksService;
    private final Clock clock;

    public FollowLinkController(LinksService linksService, Clock clock) {
        this.linksService = linksService;
        this.clock = clock;
    }

    @Operation(summary = "Go where the short link leads")
    @GetMapping("/l/{code}")
    public ResponseEntity<String> follow(@PathVariable String code) {
        Optional<Link> link = linksService.click(code);
        if (link.isEmpty()) {
            return page(HttpStatus.NOT_FOUND, "We don't know this link. Is there a typing mistake in it?");
        }
        if (link.get().hasEnded(clock.instant())) {
            return page(HttpStatus.GONE, "This special is over.");
        }
        // 302 and not 301: the phone must ask us every time.
        return ResponseEntity.status(HttpStatus.FOUND).location(URI.create(link.get().url())).build();
    }

    private static ResponseEntity<String> page(HttpStatus status, String text) {
        return ResponseEntity.status(status)
                .contentType(new MediaType(MediaType.TEXT_HTML, StandardCharsets.UTF_8))
                .body("""
                        <!doctype html>
                        <html lang="en">
                        <meta name="viewport" content="width=device-width">
                        <title>Mama Put</title>
                        <p>%s</p>
                        <p><a href="/menu">See today's menu</a></p>
                        </html>
                        """.formatted(text));
    }
}
```

![What happens when somebody opens a short link: a code we don't know gives 404, a link that was switched off or is over gives 410, and all others give 302 with the address in Location. The phone comes back to us with every click. With a 301 it would remember the way, and we'd never hear of it again.](../../../images/sb8-redirect-answers.svg)

Four decisions:

1. **302, not 301.** `301` means "moved for good". The phone may remember that, and go to the old address without asking us. Then we can't count, and we can't switch the link off. `no-store` is already on every answer, because of Security 1.
2. **410, not 404, when it's over.** `404` means "never heard of it". `410` means "there was something, and it's gone on purpose".
3. **A small page, not JSON.** Everywhere else our errors are for programs. Here somebody is holding a phone.
4. **No login, and no version in the address.** A flyer hangs on a wall for years. `/l/1000` must never move.

## Step 6: the tests
<!-- bite: 34e355d4-4fc9-48a3-b4db-10af013ac36e -->

`links/LinksServiceTest.java`:

```java
package com.mamaput.mamaput.links;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.util.HashSet;
import java.util.Set;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class LinksServiceTest {

    private final LinksRepository links = new InMemoryLinksRepository();
    private final LinksService service = new LinksService(links, Set.of("mamaput.example", "www.mamaput.example"));

    @Test
    void numbersBecomeShortCodes() {
        assertEquals("0", Base62.of(0));
        assertEquals("Z", Base62.of(61));
        assertEquals("10", Base62.of(62));
        assertEquals("1000", Base62.of(238_328));
        assertEquals("4c92", Base62.of(1_000_000));
        assertEquals("ZZZZ", Base62.of(14_776_335));
    }

    @Test
    void noTwoNumbersHaveTheSameCode() {
        Set<String> codes = new HashSet<>();
        for (long number = 238_328; number < 338_328; number++) {
            codes.add(Base62.of(number));
        }
        assertEquals(100_000, codes.size());
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "https://mamaput.example/menu?promo=friday",
            "https://www.mamaput.example",
            "HTTPS://MamaPut.example/menu"})
    void ourOwnPagesAreFine(String url) {
        assertEquals(url, service.create(new NewLink(url, null), 1).url());
    }

    @ParameterizedTest
    @ValueSource(strings = {
            "https://mamaput.example.evil.example/pay",
            "https://evilmamaput.example/pay",
            "https://evil.example/mamaput.example",
            "https://mamaput.example@evil.example/pay",
            "https://mamaput.example\\@evil.example/pay",
            "https://evil.example#@mamaput.example/",
            "https://ada@mamaput.example/",
            "https://mamaput.example:8443/menu",
            "http://mamaput.example/menu",
            "//mamaput.example/menu",
            "/menu",
            "javascript:alert(1)",
            "https:mamaput.example",
            "https://mamaput.example/menu\r\nSet-Cookie: a=b",
            "https://"})
    void everythingElseIsRefused(String url) {
        assertThrows(BadDestinationException.class, () -> service.create(new NewLink(url, null), 1));
        assertEquals(0, links.newest(1).size());
    }

    @Test
    void lettersThatAHeaderCannotHoldAreWrittenInAnotherWay() {
        assertEquals("https://mamaput.example/%E1%BB%8Dbe", service.create(new NewLink("https://mamaput.example/ọbe", null), 1).url());
    }
}
```

`links/FollowLinkTest.java`:

```java
package com.mamaput.mamaput.links;

import static org.hamcrest.Matchers.containsString;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.header;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.Role;
import java.time.OffsetDateTime;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.web.servlet.MockMvc;

@SpringBootTest
@AutoConfigureMockMvc
@ActiveProfiles("postgres")
class FollowLinkTest {

    private static final String FRIDAY = "https://mamaput.example/menu?promo=friday";

    @Autowired
    MockMvc mockMvc;

    @Autowired
    TestUsers testUsers;

    @Autowired
    LinksRepository links;

    @Autowired
    JdbcTemplate jdbc;

    /** Other tests delete their users, and a user with links can't be deleted. */
    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM links");
    }

    private Link link(OffsetDateTime expiresAt) {
        return links.create(FRIDAY, testUsers.add(Role.STAFF).id(), expiresAt);
    }

    @Test
    void aLinkLeadsToItsPageAndIsCounted() throws Exception {
        Link link = link(OffsetDateTime.now().plusHours(1));
        mockMvc.perform(get("/l/" + link.code()))
                .andExpect(status().isFound())   // 302. With a 301 we'd never hear of this phone again
                .andExpect(header().string("Location", FRIDAY))
                .andExpect(header().string("Cache-Control", "no-store"));
        mockMvc.perform(get("/l/" + link.code()));
        assertEquals(3, links.click(link.code()).orElseThrow().clicks());
    }

    @Test
    void aLinkThatHasEndedSaysSo() throws Exception {
        Link over = link(OffsetDateTime.now().minusSeconds(1));
        Link disabled = link(null);
        String staff = testUsers.bearer(testUsers.add(Role.STAFF));
        mockMvc.perform(post("/links/" + disabled.code() + "/disable").header("Authorization", staff))
                .andExpect(jsonPath("$.data.disabledAt").exists());
        for (Link link : new Link[] {over, disabled}) {
            mockMvc.perform(get("/l/" + link.code()))
                    .andExpect(status().isGone())
                    .andExpect(header().doesNotExist("Location"))
                    .andExpect(content().contentTypeCompatibleWith(MediaType.TEXT_HTML))
                    .andExpect(content().string(containsString("This special is over.")));
        }
    }

    @Test
    void anUnknownLinkIsAPageForPeople() throws Exception {
        for (String code : new String[] {"zzzzzzz", "abc", "4c92!", "4c92\0"}) {
            mockMvc.perform(get("/l/{code}", code))
                    .andExpect(status().isNotFound())
                    .andExpect(content().contentTypeCompatibleWith(MediaType.TEXT_HTML));
        }
    }

    @Test
    void onlyTheStaffMakesLinks() throws Exception {
        String body = """
                {"url": "https://mamaput.example/menu?promo=friday"}""";
        String ada = testUsers.bearer(testUsers.add(Role.CUSTOMER));
        String tunde = testUsers.bearer(testUsers.add(Role.STAFF));
        mockMvc.perform(post("/links").header("Authorization", ada).contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().isForbidden());
        mockMvc.perform(post("/links").header("Authorization", tunde).contentType(MediaType.APPLICATION_JSON).content(body))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", containsString("/l/")));
        Link newest = links.newest(1).getFirst();
        assertEquals(FRIDAY, newest.url());
        assertTrue(newest.code().length() >= 4);
        assertFalse(newest.hasEnded(OffsetDateTime.now().plusYears(50).toInstant()));   // printed links live long
    }
}
```

Three old tests hold a list of all routes. We have four new ones, so they fail until you add them. That's their job.

1. `OpenApiContractTest`: 48 becomes 52.
2. `RouteAuditTest`: 48 becomes 52, and one line is new:

```java
                Action.LINKS_WRITE, Set.of("GET /links", "POST /links", "POST /links/{code}/disable"),
```

3. `PermissionsTableTest`:

```text
GET    /l/{code}                   | in     | in       | in    | in
GET    /links                      | 401    | 403      | in    | in
POST   /links                      | 401    | 403      | in    | in
POST   /links/{code}/disable       | 401    | 403      | in    | in
```

## Trying it
<!-- bite: 587cc465-c2bd-4ac1-b3dd-1a71703bcdea -->

We started the app with `PUBLIC_URL=https://mamaput.example` and made a link as Tunde:

```bash
curl -X POST http://localhost:8080/links -H "Authorization: Bearer $STAFF" -H 'Content-Type: application/json' \
  -d '{"url": "https://mamaput.example/menu?dish=jollof&utm_source=sms&utm_campaign=friday-special", "expiresAt": "2026-12-25T18:00:00+01:00"}'
curl -i http://localhost:8080/l/1000
```

```text
HTTP/1.1 302
Cache-Control: no-store
Location: https://mamaput.example/menu?dish=jollof&utm_source=sms&utm_campaign=friday-special
```

(We left out the other headers.) Then we tried some bad addresses. Each one gave a `422`:

```text
https://mamaput.example.evil.example/pay    A short link can only lead to: mamaput.example, www.mamaput.example
https://mamaput.example@evil.example/pay    The address can't have a user name or a port.
https://mamaput.example\@evil.example/pay   This isn't a valid address.
http://mamaput.example/                     The address must start with https://.
javascript:alert(1)                    The address must start with https://.
```

We switched the link off with `POST /links/1000/disable`. The next click got a `410` and the page "This special is over."

**A click isn't always a person.** We opened the link twice, and asked once with `curl -I`, which only wants the headers. The counter said 3. Some messengers open a link by themselves to show a small preview, and that counts, too. So "300 clicks" means "about 300", and never "300 customers".

## The Java in this lesson
<!-- bite: 6d391b9b-37dc-4805-8c73-1898b6cd895d -->

1. **`do { … } while (…)`**: Runs at least once. That's why `Base62.of(0)` gives `"0"` and not an empty text.
2. **`(int) (rest % 62)`**: `%` is what's left after dividing. The rest is less than 62, so it fits into an `int`.
3. **`@Value("…") Set<String>`**: Spring cuts the text at the commas and makes a set of it.
4. **`@Future`**: The time must be later than now. If there's no time at all, that's fine, too.
5. **`UnaryOperator<Link>`**: A function that takes a `Link` and returns a `Link`.
6. **`@ParameterizedTest`**: The same test, once for each value in the list.

## Your project so far
<!-- bite: 45d328b4-56f1-4bb9-b5f9-d7b24e6202a9 -->

```text
mama-put/src/
├── main/
│   ├── java/com/mamaput/mamaput/
│   │   ├── auth/Action · Policy                  ← + links:write
│   │   └── links/                                ← NEW
│   │       ├── Base62 · Link · NewLink · LinkView
│   │       ├── LinksRepository · PgLinksRepository · InMemoryLinksRepository
│   │       ├── LinksService                      ← where may a link lead?
│   │       ├── LinksController                   ← for the staff
│   │       ├── FollowLinkController              ← for everybody
│   │       └── BadDestinationException · LinkNotFoundException
│   └── resources/
│       ├── application.properties                ← + public-url, link-hosts
│       └── db/migration/V018__links.sql          ← NEW
└── test/java/com/mamaput/mamaput/
    ├── links/LinksServiceTest · FollowLinkTest   ← NEW
    └── OpenApiContractTest · RouteAuditTest · PermissionsTableTest   ← + four routes
```

## Common pitfalls
<!-- bite: 7f2d5839-5e44-41a3-aee7-32ea2f8df86c -->

1. **A link that may lead anywhere.** Then your good name works for thieves.
2. **Checking addresses with `contains`, `startsWith` or `endsWith`.** Take them apart, and compare the whole host.
3. **`301` "because it's faster".** You can't take it back. The phones remember it.
4. **Counting codes for something private.** Whoever has one can guess the next.
5. **Believing the counter.** Previews and robots click, too.

## Check your understanding
<!-- bite: 65cad9bf-db48-41e2-805c-2b11fd24dab6 -->

Try each one before you open the answer.

1. <!-- q: exact id="4f1b0651" answer="14776336" -->
   `ZZZZ` is the number 14,776,335. Which number is the first one with five characters? Write only the digits.

   <details><summary>Answer</summary>

   The next one, **14776336**. That's 62 × 62 × 62 × 62, and its code is `10000`.

   </details>

2. <!-- q: exact id="7f090752" answer="238329" -->
   The first link gets the number 238,328. Which number does the second one get? Write only the digits.

   <details><summary>Answer</summary>

   **238329**. Its code is `1001`.

   </details>

3. <!-- q: mcq id="fdc99998" -->
   Which address does `LinksService` accept?

   - [x] `https://mamaput.example/menu?promo=dec`
   - [ ] `https://mamaput.example.evil.example/pay`
   - [ ] `https://evilmamaput.example/pay`
   - [ ] `http://mamaput.example/menu`

   <details><summary>Answer</summary>

   Only the first. The hosts of the second and the third aren't on our list, and the last one isn't `https`.

   </details>

4. <!-- q: open id="29ff3183" -->
   For a week, a link was answered with `301`. Then the staff switched it off. Why do some customers still get to the old page?

   <details><summary>Answer</summary>

   Their phones have remembered the way, and don't ask us any more. So we can't tell them that it's over.

   </details>

5. <!-- q: mcq id="b617eafa" -->
   Bola opens a link for a special that ended yesterday. What does she get?

   - [x] `410 Gone`, and a page with a link to today's menu
   - [ ] `404 Not Found`
   - [ ] `302` to the old page
   - [ ] `400 Bad Request`

   <details><summary>Answer</summary>

   `410`. The link was real, and it ended on purpose.

   </details>

6. <!-- q: exact id="e39ac031" answer="4c92" -->
   Write 1,000,000 in base 62.

   <details><summary>Answer</summary>

   **4c92**. The remainders are 2, 9, 12 and 4, and you read them from the last to the first. The digit for 12 is `c`.

   </details>

## Practice
<!-- bite: d6f00857-dcd3-4fda-97ae-b19be9d21fff -->

1. Change the check to `uri.getHost().endsWith("mamaput.example")`. Which address gets through? What does the test say? Put it back.
2. Make a link that ends in one minute. Open it now, and again in two minutes.
3. What would happen in a browser if a short link leads to itself? Draw the requests. Should `checked` refuse that?

**Done when** the staff can make a link, a customer can't, and a link that's over says so in a way that Ada's grandmother would understand.

## Before moving on
<!-- bite: 7c687cda-ead2-4e38-ab5b-19ae9dc44632 -->

Mama has her links. On Friday at noon she sends one of them to 20,000 people. Then hundreds of clicks come in every second, and each one changes the *same* row in the database.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/049-short-links-2|Short Links 2]]. We make the most popular link the cheapest one.

## Related
<!-- bite: 39a756f3-5566-4084-922b-a266b9c7fa06 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Previous: Caching with Redis 2]]
- [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]]: permissions, and the tests that know all routes

## About this lesson
<!-- bite: 9b827df5-94a7-405e-bd8a-0c36ecbd06e0 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. "Trying it" is from a real run with `curl`. We didn't open a link in a real browser or on a phone, and what we say about previews and about phones that remember a `301` comes from how HTTP works, not from a test of ours. We broke it on purpose ten times (the host only has to end or to start with our name, `http` allowed, a user name allowed, the digits in the wrong order, `301`, links that never end, links that can't be switched off, everybody may make links, nothing is counted), and the tests noticed each one. One thing went wrong that you should know about: our first test program followed the redirects by itself. The links then still had a name that really exists, so it asked a stranger's site for a page a few dozen times. Since then it stops at the redirect, and we use `.example`.
- **Level:** Intermediate. Lesson 48, part 1 of 2 on short links, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers codes from a counter in base 62, open redirects, which status a redirect should have, and pages for people instead of JSON.
