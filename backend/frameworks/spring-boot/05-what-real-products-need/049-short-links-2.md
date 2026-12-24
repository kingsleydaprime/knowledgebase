---
id: 7df60c70-ed2f-49f4-9100-11f92414bc9e
---

# Short Links 2: Hot Keys and Counting Clicks

**A hot key is one thing that everybody wants at the same moment.**

## Before you start
<!-- bite: b0b42b0d-1b7e-4122-9516-faf9c2d02c61 -->

You should have the short links from [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|Short Links 1]], and you should know why copies need an end from [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]].

After this lesson you will be able to:

1. Keep the most popular things in the app's own memory, without filling it up.
2. Count thousands of clicks with one write a second.
3. Say exactly what gets lost when the app crashes, and when that's fine.

## What a hot key is
<!-- bite: e556a175-41fe-4daa-9174-0ec56876e41f -->

On Friday at noon, Mama's message reaches 20,000 phones. For some minutes, one link gets hundreds of clicks every second. Each click runs this:

```sql
UPDATE links SET clicks = clicks + 1 WHERE code = '1000' RETURNING *
```

Only one of them at a time may change a row, so they all stand in a line. And PostgreSQL never changes a row in place. It writes a new one each time, and somebody has to clean up the old ones later.

There are two jobs in this one statement: *finding* the address, and *counting* the click. The first needs the same answer again and again. The second changes something each time. So they need two different ideas.

## Think of it like this
<!-- bite: 1c184777-2298-4680-b5ab-33411d02341f -->

Two helpers stand at Mama's door on Friday. All day long people ask: "Where's the special?" The helpers don't run to Mama's notebook each time. They remember the answer, and look again every now and then.

Mama also wants to know how many people asked. The helpers don't walk to the notebook for each one, either. They make marks on a piece of paper, and from time to time they add the number to the notebook.

**Where the picture stops working.** If a helper loses the paper, the marks are gone. For counting people that's all right. For counting money it isn't.

## Terms used in this lesson
<!-- bite: 17fa9633-e8c1-4614-8b98-d2e3adfc4a4a -->

1. **Hot key**: One row or one key that gets most of the requests.
2. **LRU** (least recently used): When there's no more room, throw out what nobody has used for the longest time.
3. **Write-behind**: Note the change in memory first, and write it to the database later, many at once.

## Step 1: remember the popular links
<!-- bite: 8b5f0b8f-e3fc-4402-9868-966f2782a64b -->

`links/LinkCopies.java`:

```java
package com.mamaput.mamaput.links;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;
import java.util.function.Function;
import org.springframework.stereotype.Component;

/** The links that people are opening right now, in the memory of this copy of the app. */
@Component
public class LinkCopies {

    static final int MOST = 1000;
    static final Duration KEEP_FOR = Duration.ofSeconds(10);

    /** An empty link means: there's no such code. We remember that, too. */
    private record Copy(Optional<Link> link, Instant until) {
    }

    // true: whatever is used moves to the end, so the first one is the one that nobody has used for longest
    private final Map<String, Copy> copies = new LinkedHashMap<>(16, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<String, Copy> eldest) {
            return size() > MOST;
        }
    };
    private final Clock clock;

    public LinkCopies(Clock clock) {
        this.clock = clock;
    }

    public Optional<Link> get(String code, Function<String, Optional<Link>> load) {
        Instant now = clock.instant();
        synchronized (copies) {
            Copy copy = copies.get(code);
            if (copy != null && now.isBefore(copy.until())) {
                return copy.link();
            }
        }
        Optional<Link> link = load.apply(code);   // not inside the lock: nobody should wait for the database
        synchronized (copies) {
            copies.put(code, new Copy(link, now.plus(KEEP_FOR)));
        }
        return link;
    }

    public void forget(String code) {
        synchronized (copies) {
            copies.remove(code);
        }
    }

    int size() {
        synchronized (copies) {
            return copies.size();
        }
    }
}
```

1. **Why not in Redis?** We could. But then each click asks Redis over the network, and the hot key is just in another place. In its own memory, the app asks nobody. Each copy of the app looks into the database once every 10 seconds, and finding one row by its key costs PostgreSQL almost nothing.
2. **There must be a most.** Without the limit of 1,000, somebody could try a million codes, and our memory would be full. With the limit, the popular link stays, because it's used all the time.
3. **"There's no such link" is an answer, too.** We remember it for 10 seconds. If we didn't, everybody who tries out codes would reach the database each time.
4. **We remember the link, not the decision.** `expiresAt` is part of the copy, and every click compares it with the clock. A special that ends at 18:00 ends at 18:00.

**What it costs.** When the staff switches a link off, this copy of the app forgets it at once. The others may send people there for up to 10 seconds more. And a link made right after somebody guessed its code may be "not found" for 10 seconds.

![One minute of the Friday special, with 300 clicks a second and three copies of the app. 18,000 clicks come in. Each copy of the app looks into PostgreSQL once every 10 seconds, so the database is asked 18 times.](../../../images/sb8-hot-link.svg)

## Step 2: count now, write later
<!-- bite: c584c3f5-3e8f-4f7c-8005-218fe2ad71a6 -->

`links/ClickCounter.java`:

```java
package com.mamaput.mamaput.links;

import jakarta.annotation.PreDestroy;
import java.util.SortedMap;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.EnableScheduling;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Counts in memory, and writes the numbers down once a second. */
@Component
@EnableScheduling   // until now, only the worker had something to do by the clock
public class ClickCounter {

    private static final Logger LOG = LoggerFactory.getLogger(ClickCounter.class);

    private final ConcurrentHashMap<String, Long> clicks = new ConcurrentHashMap<>();
    private final LinksRepository links;

    public ClickCounter(LinksRepository links) {
        this.links = links;
    }

    public void count(String code) {
        clicks.merge(code, 1L, Long::sum);
    }

    /** The last clicks are written when the app stops. */
    @PreDestroy
    @Scheduled(fixedDelay = 1000)
    public synchronized void writeDown() {
        SortedMap<String, Long> taken = new TreeMap<>();
        for (String code : clicks.keySet()) {
            taken.put(code, clicks.remove(code));   // a click after this starts a new number
        }
        if (taken.isEmpty()) {
            return;
        }
        try {
            links.addClicks(taken);
        } catch (RuntimeException ex) {
            taken.forEach((code, number) -> clicks.merge(code, number, Long::sum));
            LOG.warn("can't write down the clicks, trying again in a second: {}", ex.getClass().getSimpleName());
        }
    }
}
```

1. **Nobody waits.** `count` adds one to a number in memory. The customer is on the way already.
2. **`remove` gives us the number and takes it out, in one step.** A click in the next moment starts again at 1, and is written in the next second. If we first read the number and then removed it, all clicks in between would be gone.
3. **If the database is down**, the numbers go back into the map, and we try again.
4. **When the app stops**, `@PreDestroy` writes the last ones.

In `links/LinksRepository.java`, two methods take the place of `click`:

```java
    Optional<Link> find(String code);
```

```java
    /** Adds these numbers, all of them or none. They're sorted, so two copies of the app never block each other. */
    void addClicks(SortedMap<String, Long> clicks);
```

In `links/PgLinksRepository.java`:

```java
    @Override
    public Optional<Link> find(String code) {
        return jdbc.query("SELECT * FROM links WHERE code = :code", Map.of("code", code), LINK).stream().findFirst();
    }
```

```java
    @Override
    @Transactional
    public void addClicks(SortedMap<String, Long> clicks) {
        SqlParameterSource[] rows = clicks.entrySet().stream()
                .map(entry -> new MapSqlParameterSource(Map.of("code", entry.getKey(), "number", entry.getValue())))
                .toArray(SqlParameterSource[]::new);
        jdbc.batchUpdate("UPDATE links SET clicks = clicks + :number WHERE code = :code", rows);
    }
```

**Why sorted?** Say one copy of the app writes link A and then B, and the other one B and then A. Each holds one row and waits for the other, for ever. PostgreSQL notices such a **deadlock** and throws one of them out. If everybody goes in the same order, it can't happen.

In `links/InMemoryLinksRepository.java`:

```java
    @Override
    public synchronized Optional<Link> find(String code) {
        return Optional.ofNullable(links.get(code));
    }
```

```java
    @Override
    public void addClicks(SortedMap<String, Long> clicks) {
        clicks.forEach((code, number) -> change(code, link -> new Link(link.code(), link.url(), link.createdAt(),
                link.expiresAt(), link.disabledAt(), link.clicks() + number)));
    }
```

![300 clicks a second on three copies of the app. Each one counts in its memory and writes the numbers down once a second, so PostgreSQL gets 3 writes a second instead of 300. A copy that's asked to stop writes its last numbers first. One that crashes loses what it counted since its last write.](../../../images/sb8-click-flush.svg)

## Step 3: put it together
<!-- bite: 58de92a7-b3c0-4006-a8f7-a289b020eaf0 -->

`links/LinksService.java` gets both. Codes that don't exist aren't counted, but clicks on a link that's over are. Mama may want to know that people still read the flyer.

```java
    public LinksService(LinksRepository links, LinkCopies copies, ClickCounter counter,
```

```java
    public Optional<Link> click(String code) {
        // Whatever else somebody types, the database needn't see it.
        Optional<Link> link = code.matches("[0-9a-zA-Z]{4,11}") ? copies.get(code, links::find) : Optional.empty();
        link.ifPresent(found -> counter.count(code));
        return link;
    }
```

```java
    public Link disable(String code) {
        Link link = links.disable(code).orElseThrow(() -> new LinkNotFoundException(code));
        copies.forget(code);   // the other copies of the app need up to 10 seconds more
        return link;
    }
```

**One more thing would have spoiled the Friday.** In Security 1 we allowed 600 requests for each address in 15 minutes. But in a phone network, thousands of phones often share *one* address. After 600 clicks, everybody else would have read "You're sending requests too quickly". So short links don't count, in `shared/RateLimitFilter.java`:

```java
    @Override
    protected boolean shouldNotFilter(HttpServletRequest request) {
        String path = request.getRequestURI();
        return path.startsWith("/webhooks/")   // all of Paystack's news comes from a few addresses
                || path.startsWith("/l/");     // and thousands of phones share one address of their network
    }
```

Somebody could now send us a flood of clicks. Each one costs us very little, because it's all in memory. A really big flood has to be stopped before it reaches our app, by the company that carries our traffic.

## Step 4: the tests
<!-- bite: c096303b-710c-45e2-aa95-ae06e78e091a -->

`links/PopularLinkTest.java`:

```java
package com.mamaput.mamaput.links;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.util.Optional;
import java.util.Set;
import java.util.SortedMap;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;

class PopularLinkTest {

    private final FakeClock clock = new FakeClock();
    private final AtomicInteger looks = new AtomicInteger();
    private boolean databaseIsDown;

    private final LinksRepository links = new InMemoryLinksRepository() {
        @Override
        public Optional<Link> find(String code) {
            looks.incrementAndGet();
            return super.find(code);
        }

        @Override
        public void addClicks(SortedMap<String, Long> clicks) {
            if (databaseIsDown) {
                throw new IllegalStateException("no database");
            }
            super.addClicks(clicks);
        }
    };
    private final LinkCopies copies = new LinkCopies(clock);
    private final ClickCounter counter = new ClickCounter(links);
    private final LinksService service = new LinksService(links, copies, counter, Set.of("mamaput.example"));
    private final String code = service.create(new NewLink("https://mamaput.example/menu", null), 1).code();

    private long clicks() {
        return links.newest(1).getFirst().clicks();
    }

    @Test
    void aHundredClicksAreOneLook() {
        for (int i = 0; i < 100; i++) {
            assertTrue(service.click(code).isPresent());
            assertTrue(service.click("zzzz").isEmpty());   // somebody tries codes
        }
        assertEquals(2, looks.get());
        clock.forward(Duration.ofSeconds(10));
        service.click(code);
        assertEquals(3, looks.get());
    }

    @Test
    void switchedOffIsOffAtOnce() {
        service.click(code);
        service.disable(code);
        assertTrue(service.click(code).orElseThrow().hasEnded(clock.instant()));
    }

    @Test
    void thePopularOneStaysWhenThereIsNoMoreRoom() {
        service.click(code);
        for (int i = 0; i < 3 * LinkCopies.MOST; i++) {
            service.click("%05d".formatted(i));   // somebody tries thousands of codes
            service.click(code);
        }
        assertEquals(LinkCopies.MOST, copies.size());
        assertEquals(1 + 3 * LinkCopies.MOST, looks.get());   // one look for each of them, and one for ours
    }

    @Test
    void noClickIsLostWhileWeWrite() throws Exception {
        try (var threads = Executors.newFixedThreadPool(9)) {
            for (int thread = 0; thread < 8; thread++) {
                threads.submit(() -> {
                    for (int i = 0; i < 100_000; i++) {
                        counter.count(code);
                    }
                });
            }
            threads.submit(() -> {
                for (int i = 0; i < 2_000; i++) {
                    counter.writeDown();
                }
            });
            threads.shutdown();
            assertTrue(threads.awaitTermination(30, TimeUnit.SECONDS));
        }
        counter.writeDown();
        assertEquals(800_000, clicks());
    }

    @Test
    void clicksWaitForTheDatabase() {
        counter.count(code);
        databaseIsDown = true;
        counter.writeDown();
        counter.count(code);
        assertEquals(0, clicks());
        databaseIsDown = false;
        counter.writeDown();
        counter.writeDown();
        assertEquals(2, clicks());
    }
}
```

Look at `noClickIsLostWhileWeWrite`. Eight threads count to 100,000 while a ninth one writes all the time. In the end it must be exactly 800,000. You can't find such a mistake by clicking around.

Two old tests change a little:

1. `LinksServiceTest`: `new LinksService(links, new LinkCopies(Clock.systemUTC()), new ClickCounter(links), Set.of(…))`.
2. `FollowLinkTest`: add an `@Autowired ClickCounter counter`. At the end of the first test:

```java
        counter.writeDown();   // or wait for a second
        assertEquals(2, links.find(link.code()).orElseThrow().clicks());
```

## Trying it
<!-- bite: 6993352b-d4ec-46a8-bdb6-489cb86f3e83 -->

We sent 20,000 clicks to one link, always 50 at the same time, first to the app from the last lesson and then to this one. We used `ab`, a small program for such tests:

```bash
ab -n 20000 -c 50 http://localhost:8080/l/1000
```

| | One `UPDATE` for each click | Copies, and one write a second |
|---|---|---|
| Clicks a second | 2,991 | 5,665 |
| Half of them were faster than | 15 ms | 8 ms |
| 99 of 100 were faster than | 39 ms | 18 ms |
| Changed rows in the table | 19,794 | 6 |
| Clicks in the table afterwards | all | all |

The app, the database and `ab` all shared one laptop, so the times only say which one is better. (PostgreSQL's statistics come a bit late. That's why the first number isn't exactly 20,000.) What matters most is the row with the changes. On Friday the database has to take orders, too.

Then we stopped the app right after 3,000 more clicks:

```text
asked to stop:            43000 clicks, table says 43000
killed with kill -9:      10000 clicks, table says 6630
```

**So a crash lost 3,370 clicks.** At that speed, that's a bit more than half a second. For Mama's flyer that's fine. She wants to know whether it's 300 or 30,000. For payments we'd never do it like this: each one is in the database before we say "thank you".

There's one more case. If the connection breaks at the very moment when the database says "saved", we don't hear it, and write the same numbers again. Then the count is a little too high.

## The Java in this lesson
<!-- bite: 4ef71e0b-15b5-4569-a19c-385509bb00e2 -->

1. **`LinkedHashMap` with `true` at the end**: Whatever you use moves to the end. So the first one is always the one that nobody has used for longest.
2. **`removeEldestEntry`**: The map asks this after each `put`. If you say `true`, it throws out the first one.
3. **`synchronized (copies) { … }`**: Only one thread at a time gets in. We load outside of it, so that a slow database doesn't stop everybody.
4. **`clicks.merge(code, 1L, Long::sum)`**: If there's no number yet, put 1. Otherwise add 1. All in one step, even with many threads.
5. **`TreeMap`**: A map that's always sorted by its keys.
6. **`@Scheduled(fixedDelay = 1000)`**: Runs again one second after the last run has *finished*.

## Your project so far
<!-- bite: aa3dae8e-8ef6-4c9d-83f6-6e4e2c3bb771 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── links/
│   │   ├── LinkCopies.java                       ← NEW
│   │   ├── ClickCounter.java                     ← NEW
│   │   ├── LinksService.java                     ← asks the copies, tells the counter
│   │   └── LinksRepository · PgLinksRepository · InMemoryLinksRepository   ← find, addClicks
│   └── shared/RateLimitFilter.java               ← lets /l/ through
└── test/java/com/mamaput/mamaput/links/
    ├── PopularLinkTest.java                      ← NEW
    └── LinksServiceTest · FollowLinkTest         ← changed
```

## Common pitfalls
<!-- bite: bd309c9e-1ec7-4300-a2f0-16569a12f917 -->

1. **A map in memory without a most.** It grows until the app dies.
2. **Remembering the decision instead of the facts.** "OK, go there" stays true for 10 seconds too long. The date doesn't.
3. **Forgetting to remember "no".** Then everybody who guesses reaches the database.
4. **Reading a number and then deleting it.** Whatever comes in between is lost.
5. **Write-behind for something that mustn't get lost.** Clicks yes, money no.
6. **Limits for each address where many people share one.** Think of phone networks, schools and offices.

## Check your understanding
<!-- bite: a797ebfb-f35b-4ae0-87bf-bea0546ded71 -->

Try each one before you open the answer.

1. <!-- q: exact id="4aae0424" answer="15" -->
   The app runs 5 times. For 30 seconds, one link gets 200 clicks a second. Each copy of the app keeps its copy for 10 seconds. How often is the database asked for the link?

   <details><summary>Answer</summary>

   Each one asks 30 ÷ 10 = 3 times, and 5 × 3 = **15**. It doesn't matter how many clicks there are.

   </details>

2. <!-- q: mcq id="84dbd099" -->
   The staff switches a link off. Copy A of the app gets the request. How long can copies B and C still send people there?

   - [x] Up to 10 seconds
   - [ ] Up to an hour
   - [ ] Not at all
   - [ ] Until somebody restarts them

   <details><summary>Answer</summary>

   Up to 10 seconds, until their copies end. A has forgotten the link at once.

   </details>

3. <!-- q: exact id="29615521" answer="3" -->
   900 clicks a second reach three copies of the app. How many times a second does somebody write to the database?

   <details><summary>Answer</summary>

   **3** times. Each copy of the app writes once a second, whether it's 3 clicks or 300.

   </details>

4. <!-- q: mcq id="4bf264bc" -->
   Why do we remember that a code *doesn't* exist?

   - [x] So that somebody who tries codes doesn't reach the database every time
   - [ ] So that the page looks nicer
   - [ ] Because a map can't hold empty values
   - [ ] So that old links come back

   <details><summary>Answer</summary>

   The answer "no" costs the database as much as the answer "yes".

   </details>

5. <!-- q: mcq id="22da4ae8" -->
   A special ends at 18:00. The app made its copy of the link at 17:59:58. What does Ada get at 18:00:01?

   - [x] `410`, because every click looks at the end date
   - [ ] `302`, until the copy ends at 18:00:08
   - [ ] `404`
   - [ ] `302`, because copies never end

   <details><summary>Answer</summary>

   `410`. The end date is part of the copy, and we compare it with the clock each time.

   </details>

6. <!-- q: open id="7453f569" -->
   The app has 40 clicks for one link and wants to write them down, but the database doesn't answer. In the meantime 15 more come in. A second later it works again. Which number is added, and why?

   <details><summary>Answer</summary>

   55. The 15 started a new number in the map. When the write failed, the 40 were added back to it.

   </details>

## Practice
<!-- bite: ac0ef3bb-d383-44c3-bdc6-013c92093ef5 -->

1. Change `true` to `false` in the `LinkedHashMap`. Which test fails, and what does that mean for the Friday special?
2. In `writeDown`, use `clicks.get(code)` and then `clicks.remove(code)`. How many of the 800,000 clicks are left? Put it back.
3. Mama wants to see the clicks for each hour. Is one number still enough? Write down what the table would look like.

**Done when** thousands of clicks change only a few rows, stopping the app loses nothing, and you can say what a crash loses.

## Before moving on
<!-- bite: dd75a519-d6c9-4549-858d-6add9023c70c -->

The most popular link is now the cheapest one.

Look into the kitchen. The cook has a screen with the paid orders, and presses "reload" every few seconds. Most of the time nothing is new. And sometimes an order waits, because nobody pressed it.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|Real-time Updates 1]]. The server speaks first.

## Related
<!-- bite: fcf92aef-5ec9-4a57-bdf9-b8ef6ebea0e4 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/048-short-links-1|Previous: Short Links 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]]: copies that several programs share

## About this lesson
<!-- bite: df8452f8-a14c-4b98-8b70-d8a64b71dd7d -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. The numbers in "Trying it" are from one run on one laptop. The database there was a throwaway one that doesn't wait for the disk, so a real one would be slower, most of all with one `UPDATE` for each click. Only one copy of the app ran. What we say about three copies is worked out, not measured, and so is the deadlock. We broke it on purpose eight times (no limit for the map, the wrong one is thrown out, copies without an end, "not found" isn't remembered, a link that's switched off stays, clicks lost while writing, clicks lost when the database is down, the number replaces the old one), and the tests noticed each one.
- **Level:** Advanced. Lesson 49, part 2 of 2 on short links, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers hot keys, a small LRU cache in the app's own memory, remembering "not found", write-behind counters, and what a crash loses.
