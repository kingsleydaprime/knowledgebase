# REST, GraphQL and gRPC 2 in Other Languages

> **[Intermediate]** · A companion to [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|REST, GraphQL and gRPC 2: What Each One Costs, and Choosing]], which watches one GraphQL menu of 20 dishes run 21 database queries where 2 would do, and fixes it with a batch loader that collects one tick's lookups into a single query. (REST is representational state transfer.) Every language below counts the same pretend database the same way — 21 queries naive, 2 batched, identical menus — and what changes is **how each language's concurrency model collects "all the lookups made in one moment" before the single fetch**.

## Before you start

You can already:

- Write the same menu request in REST, GraphQL and gRPC, and say what travels on the wire for each → [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/index|REST, GraphQL and gRPC 1: One Menu, Three Shapes]].
- Say what a resolver is and why one tidy GraphQL query can hide many database queries. Read §1, §2 and your languages.

After this lesson you will be able to:

1. Run the same 20-dish menu naive and batched in your language, and watch the query count fall from 21 to 2 with the menu unchanged.
2. Explain, in your language's own terms, what a batch loader collects, when it flushes, and where the "one moment" comes from.
3. Defend a choice of REST, GraphQL or gRPC for a given job by naming the cost you are accepting: round trips, caching, contract risk, or server load.

## Think of it like this

The GraphQL counter took your whole list at once, which felt quick. But behind the counter, the attendant runs to the store room separately for every single item: suya, run; jollof, run; puff-puff, run. Twenty dishes, twenty runs. A smart attendant reads the whole list first and makes one trip with a basket — that basket is the batch loader, and the examples below are five attendants each working out how to see the whole list before running.

**Where the analogy stops working.** In code, the "attendant" is many small resolver functions that do not know about each other, so none of them can see the whole list. The basket has to be a separate object that collects their requests — and "collects" needs a definition of the moment that ends collection. In the lesson's TypeScript that moment is the microtask tick: every resolver that runs this tick has asked before the flush. In a language with no tick — a synchronous Rust program qualifies — there is no moment to borrow, and the batch becomes explicit: gather the ids first, fetch once, map back. §1 is about that moment, language by language.

## 1. The collection moment, and the costs that do not move

| Language | What ends collection (the flush trigger) | How lookups arrive | The one query |
|---|---|---|---|
| TypeScript — Node | `queueMicrotask` after the current tick | each resolver's `load(id)` promise | `WHERE id = ANY(...)` over deduplicated ids |
| Python | `loop.call_soon` at the next loop turn | `asyncio.gather` over `load()` futures | the counting database's `vendors_by_ids` |
| Go | a 25 millisecond window timer in the collector goroutine | goroutines sending requests on a channel | `vendorsByIds` once per window |
| Java | a flush scheduled 25 milliseconds out | `CompletableFuture` handles returned by `load()` | `vendorsByIds` once per scheduled flush |
| Rust | none — the batch is explicit in one function | ids gathered from the already-fetched dishes | `vendors_by_ids` over deduplicated ids |
| C# | a 25 millisecond `Task.Delay` window | `Task` handles from `Load()`, awaited together | `VendorsByIds` once per window |

Three things are the same everywhere, because they are the lesson, not the language. The query count is always **1 for the dishes plus N for the vendors naive, and 1 plus 1 batched**: 21 becomes 2 for a 20-dish menu, and the two menus are byte-for-byte identical, which every example below asserts rather than assumes. Deduplication is part of the win and part of the correctness: five vendors serve twenty dishes, so the batch fetches five ids once and fans the answers back out to twenty waiters. And the counting database in every example is the lesson's pretend one — twenty dishes, five vendors, a counter — so the numbers compare across languages without a real database entering the story.

What genuinely changes is the collection moment. Python's `asyncio` loop and TypeScript's microtask queue both give the loader a free "end of this turn" signal, so collection is exact: every `load()` queued this turn is in, the flush runs next turn, and no timer is involved. Go and C# have no such turn to borrow inside a plain program, so their loaders open a short time window — the first request starts a 25 millisecond timer, requests arriving inside it join the batch, and the timer firing is the flush; that is also, honestly, how the popular Go and Java DataLoader libraries behave. Java schedules the same window on an executor and hands back `CompletableFuture`s. Synchronous Rust has neither a loop turn nor a reason to start threads for twenty lookups, so its batch is written out in the open: collect the vendor ids from the dishes already fetched, deduplicate, fetch once, map names back — the same query count, with the collection step visible instead of scheduled. In async Rust frameworks the loader library collects across one wave of tasks; the shape changes, the arithmetic does not.

The other costs from the lesson do not move with language at all, so they are stated once here. **Caching:** a REST `GET` is the same URL for everyone, so browsers, proxies and a CDN — a content delivery network's edge caches — keep copies keyed by URL for free; GraphQL queries are POSTs to one URL with the query in the body, which HTTP caches will not store, and gRPC is likewise HTTP/2 POSTs, so both cache in your own code or not at all. **Abuse:** a public GraphQL client can nest a query ten deep and ask for millions of rows in one request, so production servers set depth limits and query cost limits and rate-limit by cost, not by request count; REST's possible requests are exactly the endpoints you wrote. **Evolution:** REST adds fields freely and versions by publishing a new route when a change truly breaks; GraphQL adds fields, deprecates old ones, and removes them only when logs show nobody asks; gRPC never reuses or retypes a field number, because old clients still read that number with the old type and get garbage, while renaming a field is safe since names never travel. **Reach:** REST and GraphQL work from anything that speaks HTTP; gRPC needs generated code and HTTP/2 end to end, browsers need gRPC-Web through a proxy, and partners need your `.proto` file. Choosing a style is choosing who pays which of these.

## Terms used in this lesson

1. **Resolver**: This is the function a GraphQL server runs to get one field's value, such as a dish's vendor. Resolvers run independently, which is exactly why the same lookup happens twenty times.
2. **N+1 problem**: This is one query for a list, followed by one more query per item in it, when one or two queries could have fetched everything. A 20-dish menu with a vendor resolver per dish makes 21 queries.
3. **Batch loader**: This is a helper, commonly called DataLoader, that collects all the lookups made in one moment, deduplicates their keys, and sends them as one query, then fans the answers back to every waiter.
4. **HTTP caching**: This is browsers, proxies and CDNs keeping a copy of a GET response, keyed by its URL, using headers such as `Cache-Control` and `ETag`. POSTs to one shared URL, GraphQL-style, get almost none of it for free.
5. **Breaking change**: This is a change that makes existing clients fail, such as removing or renaming a field in REST or GraphQL, or reusing a protobuf field number for a different type.
6. **Query cost limit**: This is a GraphQL server refusing a query that is too deep or would fetch too much, paired with rate limiting that counts estimated cost rather than counting requests.
7. **gRPC-Web**: This is the variant of gRPC a browser can speak, translated by a proxy into real gRPC. Without it, a browser cannot call a gRPC service directly at all.

## 2. Python

Python's batching moment is the event loop turn. The loader below is the lesson's TypeScript loader re-dressed: `load()` returns a future, the first call of a turn schedules `flush` with `loop.call_soon`, and every `load()` made before the loop reaches that callback joins the batch — the precise analogue of `queueMicrotask`. Resolvers here are the coroutines behind `asyncio.gather`: gathering twenty `load()` calls runs them all in the same turn, so the flush sees the whole menu's worth of vendor ids, deduplicates five vendors out of twenty asks, and makes the one counting query. Two Python details carry weight: the futures are resolved from the fetch task's done-callback, so a database failure reaches every waiter as the same exception instead of stranding some of them; and the naive version's twenty `vendor()` calls are `await`ed through `gather` too, which is why it still counts 21 — batching is about *when* lookups combine, not about concurrency itself.

Save as `main.py`, run with `python3 main.py`:

```python
import asyncio
from collections.abc import Awaitable, Callable


class FakeDb:
    """A pretend database that counts how many queries it is sent."""

    def __init__(self) -> None:
        self.queries = 0
        self.dishes = [
            {"id": i + 1, "name": f"dish {i + 1}", "vendorId": (i % 5) + 1}
            for i in range(20)
        ]
        self.vendors = {i + 1: f"vendor {i + 1}" for i in range(5)}

    async def all_dishes(self) -> list[dict]:
        self.queries += 1
        return self.dishes

    async def vendor(self, vendor_id: int) -> str:
        self.queries += 1
        return self.vendors[vendor_id]

    async def vendors_by_ids(self, ids: list[int]) -> list[str]:
        self.queries += 1  # SELECT ... WHERE id = ANY($1)
        return [self.vendors[i] for i in ids]


class BatchLoader:
    """Collects every load() made before the next loop turn, then fetches them in ONE call."""

    def __init__(self, fetch_many: Callable[[list[int]], Awaitable[list[str]]]) -> None:
        self.fetch_many = fetch_many
        self.waiting: list[tuple[int, asyncio.Future]] = []

    def load(self, key: int) -> asyncio.Future:
        loop = asyncio.get_running_loop()
        future: asyncio.Future = loop.create_future()
        if not self.waiting:
            loop.call_soon(self.flush)  # after every load() already queued this turn
        self.waiting.append((key, future))
        return future

    def flush(self) -> None:
        batch, self.waiting = self.waiting, []
        unique = list(dict.fromkeys(key for key, _ in batch))
        task = asyncio.ensure_future(self.fetch_many(unique))

        def done(done_task: asyncio.Task) -> None:
            try:
                values = done_task.result()
            except Exception as exc:  # every waiter gets the same failure
                for _, future in batch:
                    future.set_exception(exc)
                return
            by_key = dict(zip(unique, values))
            for key, future in batch:
                future.set_result(by_key[key])

        task.add_done_callback(done)


async def menu_naive(db: FakeDb) -> list[str]:
    dishes = await db.all_dishes()
    vendors = await asyncio.gather(*(db.vendor(d["vendorId"]) for d in dishes))
    return [f"{d['name']} by {v}" for d, v in zip(dishes, vendors)]


async def menu_batched(db: FakeDb) -> list[str]:
    vendors = BatchLoader(db.vendors_by_ids)
    dishes = await db.all_dishes()
    # Every load() below runs this turn, before the scheduled flush.
    names = await asyncio.gather(*(vendors.load(d["vendorId"]) for d in dishes))
    return [f"{d['name']} by {v}" for d, v in zip(dishes, names)]


async def main() -> None:
    naive_db = FakeDb()
    naive = await menu_naive(naive_db)
    batched_db = FakeDb()
    batched = await menu_batched(batched_db)

    assert naive == batched
    assert len(naive) == 20
    print(f"naive queries: {naive_db.queries}")
    print(f"batched queries: {batched_db.queries}")
    print("ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2")


if __name__ == "__main__":
    asyncio.run(main())
```

```text
naive queries: 21
batched queries: 2
ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2
```

**Verified here:** `python3 main.py` — checked with Python 3.14.10. Note the naive path also uses `gather`, and still makes 21 queries: concurrency without collection is just twenty faster trips to the store room.

## 3. Go

Go has no event-loop tick inside a plain program, so the loader manufactures its own moment: a collector goroutine owns a channel of requests, the first request to arrive opens a 25 millisecond window, every request sent inside the window joins the batch, and the timer firing is the flush — then one `vendorsByIds` call, a map back from id to name, and every waiter's channel answered. Resolvers become goroutines behind a `sync.WaitGroup`, each doing `load(id)`: send the request, block on its reply channel. This is also the honest description of the popular Go DataLoader libraries: a timer-shaped window (some expose it as a configurable delay) standing in for the tick Go does not have. The cost of the window is latency — a batch that completes instantly in Python waits out the timer here — which is why the window is short, and why a loader, not resolvers, owns the tradeoff. The naive path runs sequentially and counts 21, as it should: the point is the collector, not goroutine count.

Save as `main.go`, run with `go run main.go`:

```go
package main

import (
	"fmt"
	"log"
	"sync"
	"time"
)

type dish struct {
	name     string
	vendorID int
}

type fakeDb struct {
	queries int
	dishes  []dish
	vendors map[int]string
}

func newFakeDb() *fakeDb {
	db := &fakeDb{vendors: map[int]string{}}
	for i := 0; i < 20; i++ {
		db.dishes = append(db.dishes, dish{fmt.Sprintf("dish %d", i+1), (i % 5) + 1})
	}
	for i := 0; i < 5; i++ {
		db.vendors[i+1] = fmt.Sprintf("vendor %d", i+1)
	}
	return db
}

func (db *fakeDb) allDishes() []dish {
	db.queries++
	return db.dishes
}

func (db *fakeDb) vendor(id int) string {
	db.queries++
	return db.vendors[id]
}

func (db *fakeDb) vendorsByIds(ids []int) []string {
	db.queries++ // SELECT ... WHERE id = ANY($1)
	out := make([]string, len(ids))
	for i, id := range ids {
		out[i] = db.vendors[id]
	}
	return out
}

// A batch loader with no event loop to borrow a tick from: the first Load
// opens a short window, every Load that arrives inside it joins the batch,
// and the window closing is the flush. Production Go DataLoader libraries
// (the ones gqlgen can use) play the same trick with a timer.
type vendorRequest struct {
	id   int
	resp chan string
}

type batchLoader struct {
	in    chan vendorRequest
	fetch func([]int) []string
}

func newBatchLoader(fetch func([]int) []string) *batchLoader {
	loader := &batchLoader{in: make(chan vendorRequest), fetch: fetch}
	go loader.run()
	return loader
}

func (loader *batchLoader) load(id int) string {
	resp := make(chan string, 1)
	loader.in <- vendorRequest{id, resp} // hand the request to the collector
	return <-resp                        // then wait for the batch to come back
}

func (loader *batchLoader) run() {
	for {
		batch := []vendorRequest{<-loader.in} // the first request opens the window
		window := time.NewTimer(25 * time.Millisecond)
	collect:
		for {
			select {
			case req := <-loader.in:
				batch = append(batch, req)
			case <-window.C:
				break collect
			}
		}
		seen := map[int]bool{}
		var unique []int
		for _, req := range batch {
			if !seen[req.id] {
				seen[req.id] = true
				unique = append(unique, req.id)
			}
		}
		values := loader.fetch(unique) // ONE query for the whole window
		byID := map[int]string{}
		for i, id := range unique {
			byID[id] = values[i]
		}
		for _, req := range batch {
			req.resp <- byID[req.id]
		}
	}
}

func menuNaive(db *fakeDb) []string {
	dishes := db.allDishes()
	out := make([]string, len(dishes))
	for i, d := range dishes {
		out[i] = fmt.Sprintf("%s by %s", d.name, db.vendor(d.vendorID))
	}
	return out
}

func menuBatched(db *fakeDb) []string {
	loader := newBatchLoader(db.vendorsByIds)
	dishes := db.allDishes()
	out := make([]string, len(dishes))
	var wg sync.WaitGroup
	for i, d := range dishes {
		wg.Add(1)
		go func(i int, d dish) {
			defer wg.Done()
			out[i] = fmt.Sprintf("%s by %s", d.name, loader.load(d.vendorID))
		}(i, d)
	}
	wg.Wait()
	return out
}

func main() {
	naiveDb := newFakeDb()
	naive := menuNaive(naiveDb)
	batchedDb := newFakeDb()
	batched := menuBatched(batchedDb)

	if len(naive) != len(batched) {
		log.Fatal("menus differ in length")
	}
	for i := range naive {
		if naive[i] != batched[i] {
			log.Fatalf("menus differ at %d: %q vs %q", i, naive[i], batched[i])
		}
	}
	fmt.Printf("naive queries: %d\n", naiveDb.queries)
	fmt.Printf("batched queries: %d\n", batchedDb.queries)
	fmt.Println("ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2")
}
```

```text
naive queries: 21
batched queries: 2
ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2
```

**Verified here:** `go run main.go` — checked with Go 1.26, three runs back to back with the same counts. The window is a timer, not a tick: a resolver that arrives after 25 milliseconds starts the next batch and pays a second query, which is the stated tradeoff of this shape.

## 4. Java

Java's loader is the scheduled version of the same idea. There is no microtask queue to borrow, so the first `load()` schedules the flush 25 milliseconds out on a `ScheduledExecutorService`; every `load()` before it fires joins the waiting list under the monitor; the flush deduplicates with a `LinkedHashSet` (preserving first-seen order, as the lesson's `Set` does), makes the one `vendorsByIds` call, and completes every waiter's `CompletableFuture`. Callers register all twenty loads synchronously, then `join` the futures — the futures are the resolvers' handles, and `join` is where a resolver waits. Production Java GraphQL servers use the DataLoader library, whose dispatch() is called by the engine at exactly the analogous moment in each execution wave; the hand-rolled timer here stands in for that dispatch so the counting stays visible. The counting database uses an `AtomicInteger` because the naive and batched paths touch the counter from different threads across the program's life.

Save as `Api2.java`, run with `javac Api2.java && java Api2`:

```java
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Function;

public final class Api2 {
    record Dish(String name, int vendorId) {}
    record Vendor(String name) {}

    // A pretend database that counts how many queries it is sent.
    static final class FakeDb {
        final AtomicInteger queries = new AtomicInteger();
        final List<Dish> dishes = new ArrayList<>();
        final Map<Integer, Vendor> vendors = new LinkedHashMap<>();

        FakeDb() {
            for (int i = 0; i < 20; i++) {
                dishes.add(new Dish("dish " + (i + 1), (i % 5) + 1));
            }
            for (int i = 0; i < 5; i++) {
                vendors.put(i + 1, new Vendor("vendor " + (i + 1)));
            }
        }

        List<Dish> allDishes() {
            queries.incrementAndGet();
            return dishes;
        }

        Vendor vendor(int id) {
            queries.incrementAndGet();
            return vendors.get(id);
        }

        List<Vendor> vendorsByIds(List<Integer> ids) {
            queries.incrementAndGet(); // SELECT ... WHERE id = ANY($1)
            List<Vendor> out = new ArrayList<>();
            for (int id : ids) out.add(vendors.get(id));
            return out;
        }
    }

    // Java has no microtask tick to borrow, so the first load() schedules the
    // flush a few milliseconds out; every load() before it fires joins the
    // batch. Production Java servers use the DataLoader library for this
    // same collect-then-dispatch shape.
    static final class BatchLoader {
        record Waiting(int key, CompletableFuture<Vendor> future) {}
        private final Function<List<Integer>, List<Vendor>> fetchMany;
        private final ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(1);
        private List<Waiting> waiting = new ArrayList<>();

        BatchLoader(Function<List<Integer>, List<Vendor>> fetchMany) {
            this.fetchMany = fetchMany;
        }

        synchronized CompletableFuture<Vendor> load(int key) {
            CompletableFuture<Vendor> future = new CompletableFuture<>();
            if (waiting.isEmpty()) {
                scheduler.schedule(this::flush, 25, TimeUnit.MILLISECONDS);
            }
            waiting.add(new Waiting(key, future));
            return future;
        }

        private void flush() {
            List<Waiting> batch;
            synchronized (this) {
                batch = waiting;
                waiting = new ArrayList<>();
            }
            try {
                List<Integer> unique = new ArrayList<>(new LinkedHashSet<>(
                        batch.stream().map(Waiting::key).toList()));
                List<Vendor> values = fetchMany.apply(unique); // ONE query
                Map<Integer, Vendor> byKey = new LinkedHashMap<>();
                for (int i = 0; i < unique.size(); i++) byKey.put(unique.get(i), values.get(i));
                for (Waiting w : batch) w.future().complete(byKey.get(w.key()));
            } catch (RuntimeException e) {
                for (Waiting w : batch) w.future().completeExceptionally(e);
            }
        }

        void close() {
            scheduler.shutdownNow();
        }
    }

    static List<String> menuNaive(FakeDb db) {
        List<String> out = new ArrayList<>();
        for (Dish d : db.allDishes()) {
            out.add(d.name() + " by " + db.vendor(d.vendorId()).name());
        }
        return out;
    }

    static List<String> menuBatched(FakeDb db) {
        BatchLoader vendors = new BatchLoader(db::vendorsByIds);
        try {
            List<Dish> dishes = db.allDishes();
            List<CompletableFuture<Vendor>> pending = new ArrayList<>();
            for (Dish d : dishes) pending.add(vendors.load(d.vendorId()));
            List<String> out = new ArrayList<>();
            for (int i = 0; i < dishes.size(); i++) {
                out.add(dishes.get(i).name() + " by " + pending.get(i).join().name());
            }
            return out;
        } finally {
            vendors.close();
        }
    }

    public static void main(String[] args) {
        FakeDb naiveDb = new FakeDb();
        List<String> naive = menuNaive(naiveDb);
        FakeDb batchedDb = new FakeDb();
        List<String> batched = menuBatched(batchedDb);

        if (!naive.equals(batched)) throw new AssertionError("menus differ");
        if (naive.size() != 20) throw new AssertionError("want 20 dishes");
        System.out.println("naive queries: " + naiveDb.queries.get());
        System.out.println("batched queries: " + batchedDb.queries.get());
        System.out.println("ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2");
    }
}
```

```text
naive queries: 21
batched queries: 2
ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2
```

**Verified here:** `javac Api2.java && java Api2` — checked with Java 21.0.13. The scheduler is shut down in a `finally`, because a non-daemon executor thread would otherwise keep the teaching program alive after `main` returns.

## 5. Rust

Synchronous Rust has no event loop, no microtask queue, and no resolver wave — so there is no collection moment to hook, and the honest shape is the explicit one below: fetch the dishes, gather every vendor id they need, deduplicate preserving order, fetch once, then map each dish to its vendor's name by position in the deduplicated list. The query arithmetic is identical (21 naive, 2 batched, menus equal — asserted), and the collection step that other languages schedule is written out in the open where you can see it. Two Rust details are worth naming. The dish rows are cloned out of the database by `all_dishes` into owned `(name, vendorId)` pairs, because holding a borrow of the database's dish list while calling its mutable counting methods would not compile — ownership is what forces the menu builder to take its snapshot before asking questions. And in async Rust the picture changes shape without changing arithmetic: frameworks such as async-graphql run resolvers as tasks and their dataloader collects keys across one wave of those tasks before dispatching, which is the tick this synchronous program does not have. No crate is needed or used here; the standard library alone makes the point.

Save as `main.rs`, run with `rustc main.rs -o main && ./main`:

```rust
struct Dish {
    name: String,
    vendor_id: usize,
}

// A pretend database that counts how many queries it is sent.
struct FakeDb {
    queries: usize,
    dishes: Vec<Dish>,
    vendors: Vec<String>, // index 0 is vendor 1, and so on
}

impl FakeDb {
    fn new() -> Self {
        let dishes = (0..20)
            .map(|i| Dish {
                name: format!("dish {}", i + 1),
                vendor_id: (i % 5) + 1,
            })
            .collect();
        let vendors = (0..5).map(|i| format!("vendor {}", i + 1)).collect();
        FakeDb { queries: 0, dishes, vendors }
    }

    fn all_dishes(&mut self) -> Vec<(String, usize)> {
        self.queries += 1;
        self.dishes.iter().map(|d| (d.name.clone(), d.vendor_id)).collect()
    }

    fn vendor(&mut self, id: usize) -> String {
        self.queries += 1;
        self.vendors[id - 1].clone()
    }

    fn vendors_by_ids(&mut self, ids: &[usize]) -> Vec<String> {
        self.queries += 1; // SELECT ... WHERE id = ANY($1)
        ids.iter().map(|id| self.vendors[id - 1].clone()).collect()
    }
}

fn menu_naive(db: &mut FakeDb) -> Vec<String> {
    db.all_dishes()
        .iter()
        .map(|(name, id)| format!("{name} by {}", db.vendor(*id)))
        .collect()
}

fn menu_batched(db: &mut FakeDb) -> Vec<String> {
    // Synchronous Rust has no event-loop tick for a loader to collect into,
    // so the batch is explicit: gather every vendor id the menu needs,
    // deduplicate it, fetch once, then map names back onto the dishes.
    // Async Rust frameworks (async-graphql and its dataloader) collect the
    // same ids across one wave of tasks instead of one function.
    let dishes = db.all_dishes();
    let mut unique: Vec<usize> = Vec::new();
    for (_, id) in &dishes {
        if !unique.contains(id) {
            unique.push(*id);
        }
    }
    let vendors = db.vendors_by_ids(&unique); // ONE query for 20 dishes
    dishes
        .iter()
        .map(|(name, id)| {
            let at = unique.iter().position(|u| u == id).expect("vendor fetched");
            format!("{name} by {}", vendors[at])
        })
        .collect()
}

fn main() {
    let mut naive_db = FakeDb::new();
    let naive = menu_naive(&mut naive_db);
    let mut batched_db = FakeDb::new();
    let batched = menu_batched(&mut batched_db);

    assert_eq!(naive, batched);
    assert_eq!(naive.len(), 20);
    println!("naive queries: {}", naive_db.queries);
    println!("batched queries: {}", batched_db.queries);
    println!("ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2");
}
```

```text
naive queries: 21
batched queries: 2
ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2
```

**Verified here:** `rustc main.rs -o main && ./main` — checked with Rust 1.96.0. The explicit batch needs no threads and no timers, which is precisely its appeal in synchronous code: the collection step is ordinary control flow you can step through.

## 6. C#

C# is an async language without a tick: `Load` returns a `Task` immediately, and the caller awaits it whenever it suits the resolver — which means, as in Go and Java, the loader manufactures its moment. Here the first `Load` of a window starts a flush task that waits 25 milliseconds (`Task.Delay`); every `Load` in the window registers a `TaskCompletionSource`, and the flush deduplicates the keys, makes the one `VendorsByIds` call, and completes every source. The detail that makes the count come out at 2 is an async one worth stating: each per-dish helper is an `async` method, and calling it runs synchronously until its first `await` — so building the array of twenty pending tasks registers all twenty loads back-to-back, inside one window, before any of them is awaited. Await each helper in a `foreach` instead, and the window closes after the first dish: sequential awaits are how a batch loader silently turns back into twenty trips. In production ASP.NET Core GraphQL servers use a DataLoader-style helper dispatched by the engine per execution wave; the timer window here is its stand-in.

Save as `Program.cs` (any modern .NET project: `dotnet new console`, replace its `Program.cs`, then `dotnet run`):

```csharp
using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

static class Program
{
    record Dish(string Name, int VendorId);
    record Vendor(string Name);

    // A pretend database that counts how many queries it is sent.
    sealed class FakeDb
    {
        public int Queries;
        public List<Dish> Dishes { get; } = new();
        public Dictionary<int, Vendor> Vendors { get; } = new();

        public FakeDb()
        {
            for (int i = 0; i < 20; i++) Dishes.Add(new Dish($"dish {i + 1}", (i % 5) + 1));
            for (int i = 0; i < 5; i++) Vendors[i + 1] = new Vendor($"vendor {i + 1}");
        }

        public Task<List<Dish>> AllDishes()
        {
            Interlocked.Increment(ref Queries);
            return Task.FromResult(Dishes);
        }

        public Task<Vendor> Vendor(int id)
        {
            Interlocked.Increment(ref Queries);
            return Task.FromResult(Vendors[id]);
        }

        public Task<List<Vendor>> VendorsByIds(List<int> ids)
        {
            Interlocked.Increment(ref Queries); // SELECT ... WHERE id = ANY($1)
            return Task.FromResult(ids.Select(id => Vendors[id]).ToList());
        }
    }

    // C# has no microtask queue to borrow, so the first Load() starts a
    // short window; every Load() that arrives inside it joins the batch,
    // and the window closing is the flush. GreenPipes' Batching or a
    // DataLoader-style helper in ASP.NET Core plays the same trick.
    sealed class BatchLoader
    {
        record Waiting(int Key, TaskCompletionSource<Vendor> Source);
        private readonly Func<List<int>, Task<List<Vendor>>> fetchMany;
        private readonly List<Waiting> waiting = new();
        private readonly object gate = new();

        public BatchLoader(Func<List<int>, Task<List<Vendor>>> fetchMany)
        {
            this.fetchMany = fetchMany;
        }

        public Task<Vendor> Load(int key)
        {
            var source = new TaskCompletionSource<Vendor>();
            bool first;
            lock (gate)
            {
                first = waiting.Count == 0;
                waiting.Add(new Waiting(key, source));
            }
            if (first) _ = FlushAfterWindow();
            return source.Task;
        }

        async Task FlushAfterWindow()
        {
            await Task.Delay(25);
            List<Waiting> batch;
            lock (gate)
            {
                batch = new List<Waiting>(waiting);
                waiting.Clear();
            }
            try
            {
                var unique = new List<int>();
                foreach (Waiting w in batch)
                {
                    if (!unique.Contains(w.Key)) unique.Add(w.Key);
                }
                List<Vendor> values = await fetchMany(unique); // ONE query
                var byKey = new Dictionary<int, Vendor>();
                for (int i = 0; i < unique.Count; i++) byKey[unique[i]] = values[i];
                foreach (Waiting w in batch) w.Source.TrySetResult(byKey[w.Key]);
            }
            catch (Exception e)
            {
                foreach (Waiting w in batch) w.Source.TrySetException(e);
            }
        }
    }

    static async Task<List<string>> MenuNaive(FakeDb db)
    {
        var outLines = new List<string>();
        foreach (Dish d in await db.AllDishes())
        {
            Vendor vendor = await db.Vendor(d.VendorId);
            outLines.Add($"{d.Name} by {vendor.Name}");
        }
        return outLines;
    }

    static async Task<List<string>> MenuBatched(FakeDb db)
    {
        var vendors = new BatchLoader(db.VendorsByIds);
        List<Dish> dishes = await db.AllDishes();
        // Each async helper below runs synchronously until its first await,
        // so every Load() lands in the same 25 ms window.
        Task<string>[] pending = dishes.Select(async d =>
            $"{d.Name} by {(await vendors.Load(d.VendorId)).Name}").ToArray();
        return (await Task.WhenAll(pending)).ToList();
    }

    static async Task Main()
    {
        var naiveDb = new FakeDb();
        List<string> naive = await MenuNaive(naiveDb);
        var batchedDb = new FakeDb();
        List<string> batched = await MenuBatched(batchedDb);

        if (!naive.SequenceEqual(batched)) throw new Exception("menus differ");
        if (naive.Count != 20) throw new Exception("want 20 dishes");
        Console.WriteLine($"naive queries: {naiveDb.Queries}");
        Console.WriteLine($"batched queries: {batchedDb.Queries}");
        Console.WriteLine("ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2");
    }
}
```

```text
naive queries: 21
batched queries: 2
ok: both menus identical, 20 dishes, batch loader turned 21 queries into 2
```

**Not run here:** no .NET SDK is installed on the machine this companion was checked on (`dotnet` is not found), so this example is shown unrun and the block above is its expected output, not a captured one. Its Python, Go, Java and Rust twins above print exactly those three lines.

## Why there is no C section

This lesson's mechanism is a shape inside an async runtime: resolvers that ask in the same moment, a collection point that moment defines, and futures or tasks to fan answers back through. C has none of that machinery in its standard library — no futures, no event loop, no microtask or task wave, and no GraphQL resolver model to batch for. A C batch loader would mean hand-built threads, queues and condition variables re-deriving a scheduler, and the lesson's counting idea would drown in thread-management code long before the query arithmetic showed. C is therefore left out here deliberately. If you needed the same trick in C, you would first choose the concurrency model (an event loop library, a thread pool) and then implement collection on top of it — a real project, but a different lesson from this one.

## Check your understanding

1. A GraphQL query lists 50 orders, and each order's customer field has its own resolver running one database query. With no batch loader, how many database queries does the request make — and with one?
2. Why can a CDN cache a REST menu response but not, in the usual setup, a GraphQL one?
3. In a `.proto` file, which change breaks existing clients: renaming a field, adding a field with a fresh number, or giving a new field an old field's number?
4. A public GraphQL API must refuse some queries outright. Which two limits does the lesson name, and what does its rate limiting count instead of requests?
5. A team proposes switching its public REST API to gRPC "because it is faster". Give two reasons, from the lesson's cost list, that this might be a bad trade.

<details>
<summary>Answers — after your attempt</summary>

1. 51 queries: one for the list of orders, then one per order for its customer. A batch loader collects the fifty customer lookups made in one moment into a single query, for 2 in all — the same arithmetic as the 21-to-2 menu.
2. HTTP caches key on the URL and store safe methods such as GET. A REST menu is one URL with one answer, cacheable by browsers, proxies and the CDN alike. GraphQL sends every query as a POST to one URL with the choice of fields in the body, which no HTTP cache stores — caching moves into the client and into your resolvers, written by hand.
3. Reusing the number. Old clients still decode that number with the old field's type and read garbage. Renaming is safe because names never travel, and adding a field with a fresh number is safe because old clients skip numbers they do not know.
4. A depth limit, refusing queries nested too deep, and a query cost limit, refusing queries that would fetch too much. Rate limiting then counts estimated query cost per client, not raw request count, because one deep query can cost more than a thousand shallow ones.
5. Browsers cannot call gRPC directly without gRPC-Web and a proxy, and outside developers and webhook partners expect plain HTTP with JSON, not a `.proto` contract and generated stubs. HTTP caching of GETs, usually worth more than the protobuf saving, is also lost. gRPC's speed pays best between your own services, where both ends are yours.

</details>

## Practice — independent task

**In the language you'd most like to use after TypeScript:** rebuild the counting database and both menus from memory until they print 21 and 2 with identical output. Then break the batching on purpose: change the batched path to await each `load()` one at a time before asking for the next, and watch the count climb back toward 21. Put the concurrent version back.

**Done when:** you can make the count read 2 and then 21 on demand, both menus still identical, and you can say in one sentence which moment your loader collects in — and what you removed when the count rose.

## Before moving on

You can count an N+1 in your language, collapse it with a loader shaped to your runtime, and name the cost you accept for each API style.

**Recap.** The N+1 hides behind resolvers: one query for the list, one per item, 21 where 2 would do. A batch loader collects one moment's lookups, deduplicates the keys, fetches once, and fans the answers back — with the moment being a loop tick in Python, a timer window in Go, Java and C#, and an explicit gather-ids step in synchronous Rust. Around that fix sit the standing costs: REST caches by URL and GraphQL and gRPC mostly do not; GraphQL needs depth and cost limits in public; evolving means new fields and deprecations there, versioned routes in REST, and never-reused field numbers in gRPC. Choose per job, and say who pays.

**Next.** Back to the course: [[backend/02-networking-and-protocols/10-real-time-1/index|Real-time 1: Polling, Long Polling, Server-Sent Events and WebSockets]] — and its companion in other languages is [[backend/02-networking-and-protocols/10-real-time-1/in-other-languages|Real-time 1 in Other Languages]], written.

## Related
- [[backend/02-networking-and-protocols/09-rest-graphql-and-grpc-2/index|REST, GraphQL and gRPC 2]] — the main lesson
- [[backend/02-networking-and-protocols/08-rest-graphql-and-grpc-1/in-other-languages|REST, GraphQL and gRPC 1 in Other Languages]] — the three shapes these costs belong to
- [[backend/frameworks/express/06-other-ways-to-talk/052-graphql-1|Express: GraphQL]] — a full GraphQL API for Mama Put, with DataLoader
- [[backend/frameworks/express/06-other-ways-to-talk/054-grpc-1|Express: gRPC]] — the kitchen service over gRPC
