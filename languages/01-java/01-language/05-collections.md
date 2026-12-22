---
id: 40851f93-82e7-439a-870b-8a58908133df
---

# The Collections Framework

**The collections framework is Java's generic containers — `List`, `Set`, `Map`, `Queue` and `Deque` — where the interface promises the job and the implementation you pick sets the cost.**

## Before you start
<!-- bite: 663c44bc-2dc9-4c4f-9564-9937d42035f5 -->

You need [[languages/01-java/01-language/04-generics|04 — Generics]]: type parameters, wildcards, and why `List<String>` refuses a wrong-typed element at compile time. You also lean on [[languages/01-java/01-language/03-oop|03 — OOP]] for one rule collections assume everywhere: equal objects must hash equally, or a `HashMap` loses keys it holds. If `ArrayList` growth and `HashSet` deduplication are already familiar from the Fundamentals lesson's two lines, so much the better — this lesson makes both precise, with costs.

After this lesson you will be able to:

1. Choose an implementation for a stated job — indexed list, membership set, key→value map, ends-only deque, smallest-next queue — and give its cost shape.
2. Use the everyday `ArrayList` and `HashMap` surfaces correctly: index versus value removal, `set` versus `add`, `getOrDefault`, iteration over entries without a second lookup.
3. Iterate safely: remove through the `Iterator` or with `removeIf`, and explain the `ConcurrentModificationException` that a structural change mid-for-each earns.
4. Sort two ways on purpose: natural ordering through `Comparable` inside the type, external ordering through `Comparator` — composed, reversed, then compared further.
5. Say which claims in this lesson are measured run behaviour and which are reference costs carried from the JDK's documented shapes.

Study route: framework shape, then `List`, `Set`, `Map` with Worked example 1, queues and the iterator with Worked example 2, ordering with Worked example 3, and the choosing heuristic last.

## What the collections framework is
<!-- bite: 27229702-2b85-4b6e-b600-e9a3a59261c4 -->

An array fixed its length at creation and a `HashMap` in the last lessons appeared already typed — but what chooses between a list that shifts elements, a set that refuses duplicates, a map keyed by hash, and a queue that only touches its ends? The framework is that choice made explicit: two root interfaces, `Collection<E>` and `Map<K, V>`, and a shelf of implementations behind them, each trading ordering, duplicates and cost differently. You program to the interface, hold the implementation, and swap one line when the cost profile changes. This lesson tours the shelf with a runnable programme per family and names the cost of each choice — measured where the run shows it, labelled reference where the JDK's internals are the claim.

## Think of it like this
<!-- bite: 3d9c8559-8ac7-4bc4-9960-0a7760433d82 -->

Think of a warehouse. An `ArrayList` is a numbered aisle: any shelf by number instantly, but inserting a pallet in the middle means shifting everything after it down the aisle. A `HashSet` is a coat-check that refuses a second identical coat — show the ticket, get a yes or no, instantly, without seeing the pile. A `HashMap` is the same coat-check with a numbered ticket stub kept per coat: hand over the ticket, get your exact coat back. A deque is a counter open at both ends — serve from the front all day, or stack plates at the back.

**Where the analogy stops working.** The warehouse prices are the fiction: in Java the costs follow from the structure underneath — a resizable array, hash buckets, a balanced tree, a binary heap — and those costs are mostly *reference* claims about the JDK's implementations, not timings this lesson measured. What the runs here do measure are the behaviours: dedup actually refusing the second `SUB1`, iteration order actually holding, the iterator actually throwing. The picture keeps its bookkeeping; the numbers stay labelled.

## Where we stopped
<!-- bite: 8904b784-d0f5-4a7e-8273-274f3669e1b6 -->

Section 01 as written has no single threaded project, and this lesson keeps that shape: standalone scratch programmes — `CollectionsCheck`, `QueueIteratorCheck`, `SlotMachineCheck` — with no project tree. The ties to the SIWES projects are kept exactly where the original notes make them: `ArrayList`, `HashMap`, `ConcurrentHashMap` and `Set` were used heavily in the projects, the secondary-index and dedup work is real, and the `HashSet<>(8_000_000)` pre-sizing example comes from the ID-generation notes. The systematic framework tour — every interface, the implementation tradeoffs, the cost table — is `[reference]` material filled in from roadmap.sh Java because it is fundamental and interview-critical, run-verified as stated in About this lesson.

## Terms used in collections
<!-- bite: 11c9b7f3-8dd0-4ed0-95d0-90486e3faa0e -->

1. **`Collection<E>` and `Map<K, V>`**: The two root interfaces. `Collection` groups elements (`List`, `Set`, `Queue`, `Deque`); `Map` associates keys with values and is not technically a `Collection`.
2. **Program to the interface**: Declare `List<T> xs = new ArrayList<>()`, not `ArrayList<T> xs = ...`. Callers see the interface; swapping the implementation later is a one-line change.
3. **Amortised constant**: `ArrayList` append is $O(1)$ *on average* because growth copies — expensive occasionally, cheap usually, constant overall per element over a long run. The table writes "O(1) amortized at end" for exactly this.
4. **Bucket and chaining**: A `HashMap` sends each key to a bucket chosen by its `hashCode()`; keys colliding in one bucket are compared by `equals()` — which is why the OOP contract is load-bearing here.
5. **Fail-fast iterator**: An iterator that detects a structural change made outside it and throws `ConcurrentModificationException` instead of guessing. Iterating with a for-each is iterator sugar, so the same rule applies.

## Terms used in collections: continued
<!-- bite: a1bfc1b7-de87-40b0-b4c0-4f4bc7fef4e7 -->

6. **`Deque`**: A double-ended queue — take from or put to *both* ends. One `ArrayDeque` serves as a FIFO queue (`offer`/`poll`) and as a stack (`push`/`pop`).
7. **Natural ordering, `Comparable<T>`**: A type's own built-in order, via `int compareTo(T other)` on the class itself — negative, zero or positive for less, equal, greater.
8. **`Comparator<T>`**: An external, swappable ordering object. One type, many orders: sort by amount, then by id, reversed — without touching the class.
9. **Structural modification**: Adding, removing or clearing elements (changing the size), as distinct from replacing a value in place with `set`. Structural changes during iteration are what fail-fast iterators police.

**Done when** each term can be pointed at in a programme below — the bucket in the `HashMap` bite, fail-fast in the iterator failure, both orderings in Worked example 3.

## The shape of the framework
<!-- bite: 57da115f-1c05-40d2-a45e-6b1c79d3f487 -->

Two root interfaces, both generic:

- **`Collection<E>`** → `List`, `Set`, `Queue`/`Deque` — a group of elements.
- **`Map<K,V>`** → key→value associations (not technically a `Collection`).

You **program to the interface, hold the implementation**: `List<T> xs = new ArrayList<>()`, not `ArrayList<T> xs = ...`. That way swapping the implementation is a one-line change and method signatures stay general.

The costs in the tables that follow — $O(1)$, $O(n)$, $O(\log n)$ — are **reference claims** about the JDK implementations, carried from the original notes: the standard shapes of a resizable array, a hash table, a tree, a heap. No timing in this lesson asserts them; the worked examples measure behaviours (order, dedup, exceptions, comparison counts) and the pictures label the boundary.

## List — ordered, indexed, allows duplicates
<!-- bite: 92455f2a-cfaf-425d-a3d0-8ee8a79278c5 -->

| Implementation | Backed by | Random access `get(i)` | Insert/remove at ends | Insert/remove in middle |
|---|---|---|---|---|
| `ArrayList` | resizable array | **O(1)** | O(1) amortized at end | O(n) (shifts elements) |
| `LinkedList` | doubly-linked nodes | O(n) | O(1) | O(1) *if you already hold the node* |

**Default to `ArrayList`.** `LinkedList`'s theoretical O(1) middle-insert requires already having a reference to the node; reaching it is O(n), and its per-node pointer overhead and cache-unfriendly layout make it slower than `ArrayList` in most real workloads. Reach for `LinkedList` essentially only when you need `Deque`/queue semantics — and even then `ArrayDeque` is usually better (below).

`ArrayList` grows by reallocating a larger backing array (typically ~1.5×) and copying — which is why `new ArrayList<>(expectedSize)` matters for large loads: it avoids repeated reallocation, the same reason the bulk-dedup `HashSet<>(8_000_000)` in [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation]] is pre-sized.

## List: the everyday ArrayList surface
<!-- bite: d40b14b3-2a2f-47fc-80b2-4a0cbaeca11c -->

The resizable array that (unlike a plain `int[]`) grows on demand and only holds objects (boxed primitives). Fragment lines, run complete as `foods` in Worked example 1:

```java
List<String> foods = new ArrayList<>();
foods.add("apple");                 // append
foods.add(0, "banana");             // insert at index (shifts the rest)
foods.get(0);                       // "banana" — read by index
foods.set(0, "orange");             // overwrite in place
foods.size();                       // 2 — a method, unlike array.length
foods.contains("apple");            // true — and indexOf("apple") → 1, or -1 if absent
foods.remove("apple");              // remove by value; remove(0) removes by index
for (String f : foods) { ... }      // for-each walk
```

Two traps hide in that surface, both visible in the run below. `remove("apple")` removes by value; `remove(0)` removes by index — on a `List<String>` the two overloads are told apart by the argument type, and passing the wrong shape compiles to the wrong meaning. And `contains` on an `ArrayList` is a linear scan: Worked example 1 counts the comparisons to reach the fifth element — five — which is the $O(n)$ surprise the choosing heuristic at the end exists to prevent in hot loops.

## Set — no duplicates
<!-- bite: 206a8332-8021-4fe7-9b5a-374c46f17825 -->

| Implementation | Ordering | `add`/`contains`/`remove` |
|---|---|---|
| `HashSet` | none (hash order) | O(1) average |
| `LinkedHashSet` | insertion order | O(1) average |
| `TreeSet` | sorted (natural or `Comparator`) | O(log n) |

`Set` membership is why the cross-consumer ID dedup uses `ConcurrentHashMap.newKeySet()` — an O(1) "have I seen this ID?" check. Correct `Set` behavior depends entirely on `equals`/`hashCode` ([[languages/01-java/01-language/03-oop|OOP]]): a broken `hashCode` lets duplicates slip in because they land in different buckets.

The run below shows the three orderings side by side on equal input: `HashSet` refusing the second `SUB1` (`add` returns `false`, size stays $1$), `LinkedHashSet` printing `[SUB2, SUB1, SUB3]` in insertion order, `TreeSet` printing `[SUB1, SUB2, SUB3]` sorted. Only the first behaviour is hash-dependent; the other two orders are promises the implementations keep.

## Map — key → value
<!-- bite: ad635962-a411-47c0-b4d7-4e4a169db14d -->

| Implementation | Ordering | Lookup | Notes |
|---|---|---|---|
| `HashMap` | none | O(1) average | The default; one null key allowed |
| `LinkedHashMap` | insertion (or access) order | O(1) average | Deterministic iteration — why the API response builder uses it ([[languages/01-java/03-tooling/03-lombok-and-builders\|Lombok & Builders]]) |
| `TreeMap` | sorted keys | O(log n) | Range queries (`headMap`, `subMap`, `firstKey`) |
| `ConcurrentHashMap` | none | O(1) average | Thread-safe without locking the whole map ([[languages/01-java/02-jvm-and-concurrency/02-concurrency\|Concurrency]]) |

## Map: the everyday HashMap surface and its internals
<!-- bite: fcf6b42a-fd0d-4792-9bfb-6fd62e8e3064 -->

The everyday `HashMap` method surface — a set of unique **keys**, each mapped to a **value**. Both type parameters must be reference types (`Integer`, not `int`); `put` on an existing key **overwrites** it. Fragment lines, run complete in Worked example 1:

```java
Map<String, Double> prices = new HashMap<>();
prices.put("apple", 0.50);          // add / overwrite
prices.put("banana", 0.25);
prices.get("apple");                // 0.50 — or null if the key is absent
prices.getOrDefault("pear", 0.0);   // 0.0 — null-safe read with a fallback
prices.containsKey("apple");        // true — and containsValue(0.25)
prices.remove("apple");             // delete by key
prices.size();                      // number of entries
for (String key : prices.keySet())          // iterate keys...
    System.out.println(key + ": $" + prices.get(key));
for (var entry : prices.entrySet())          // ...or key+value together (avoids a second lookup)
    System.out.println(entry.getKey() + " -> " + entry.getValue());
```

## Map: internals worth knowing
<!-- bite: f5c10a6e-c466-41f3-bffd-2c78117967c2 -->

`HashMap` internals worth knowing: keys are bucketed by `hashCode()`, and within a bucket compared by `equals()`. Collisions chain in a linked list that **converts to a balanced tree once a bucket exceeds 8 entries** (Java 8+), bounding worst-case lookup at O(log n) instead of O(n) under adversarial hashing. `computeIfAbsent(key, k -> ...)` atomically gets-or-creates — the idiom behind one-to-many secondary indexes (`Map<String, Set<String>>`).

The treeification sentence and the $O(\log n)$ worst-case bound are **JDK-internal reference claims** — this lesson asserts no bucket counts and no timings. What is measured below is the surface behaviour the table promises: overwrite wins, absent gives `null`, the fallback answers $0.0$, removal holds, insertion order iterates as put, and sorted keys answer `firstKey` correctly.

## Worked example 1: lists, sets and maps behaving as tabled
<!-- bite: 6a0196b9-1596-4bc8-a80a-10c70bfbc2cd -->

**Step 1** — save as `CollectionsCheck.java` and run it. One programme walks the everyday surfaces above; predict each printed line from the tables before running:

```java
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;

public class CollectionsCheck {
    public static void main(String[] args) {
        List<String> foods = new ArrayList<>();
        foods.add("apple");
        foods.add(0, "banana");
        System.out.println("get0=" + foods.get(0) + " size=" + foods.size() + " contains apple=" + foods.contains("apple")
                + " indexOf apple=" + foods.indexOf("apple"));
        foods.set(0, "orange");
        foods.remove("apple");
        System.out.println("after set+remove=" + foods);

        Set<String> ids = new HashSet<>();
        System.out.println("HashSet add SUB1=" + ids.add("SUB1") + " again=" + ids.add("SUB1") + " size=" + ids.size());
        Set<String> orderedIds = new LinkedHashSet<>(List.of("SUB2", "SUB1", "SUB3"));
        System.out.println("LinkedHashSet order=" + orderedIds);
        Set<String> sortedIds = new TreeSet<>(List.of("SUB2", "SUB1", "SUB3"));
        System.out.println("TreeSet sorted=" + sortedIds);

        Map<String, Double> prices = new HashMap<>();
        prices.put("apple", 0.50);
        prices.put("banana", 0.25);
        prices.put("apple", 0.75);
        System.out.println("apple after overwrite=" + prices.get("apple") + " pear=" + prices.get("pear")
                + " pear default=" + prices.getOrDefault("pear", 0.0) + " contains apple=" + prices.containsKey("apple"));
        prices.remove("apple");
        System.out.println("after remove apple contains=" + prices.containsKey("apple") + " size=" + prices.size());

        Map<String, Integer> ordered = new LinkedHashMap<>();
        ordered.put("second-put-first", 2);
        ordered.put("first-put-second", 1);
        System.out.print("LinkedHashMap entry order: ");
        for (var entry : ordered.entrySet()) System.out.print(entry.getKey() + "=" + entry.getValue() + " ");
        System.out.println();

        TreeMap<String, Integer> sorted = new TreeMap<>();
        sorted.put("banana", 2);
        sorted.put("apple", 1);
        System.out.println("TreeMap firstKey=" + sorted.firstKey() + " keys=" + sorted.keySet());

        List<String> big = new ArrayList<>();
        for (int i = 0; i < 5; i++) big.add("id" + i);
        int steps = 0;
        for (String x : big) { steps++; if (x.equals("id4")) break; }
        System.out.println("manual contains scan to id4 took comparisons=" + steps + " (= index+1)");
    }
}
```

It printed `get0=banana size=2 contains apple=true indexOf apple=1`, then `after set+remove=[orange]` — index $0$ overwritten, then `apple` removed by value. Sets printed `HashSet add SUB1=true again=false size=1`, `LinkedHashSet order=[SUB2, SUB1, SUB3]`, `TreeSet sorted=[SUB1, SUB2, SUB3]`. The map printed `apple after overwrite=0.75 pear=null pear default=0.0 contains apple=true`, then after removal `after remove apple contains=false size=1`. Ordered iteration printed `LinkedHashMap entry order: second-put-first=2 first-put-second=1` — put order, not sorted order, despite the names. The tree map printed `TreeMap firstKey=apple keys=[apple, banana]`. And the $O(n)$ surprise, measured as a count rather than a timing: `manual contains scan to id4 took comparisons=5 (= index+1)` — a linear scan costs one comparison per element passed, here $5$ to reach index $4$.

**Done when** every line matched a prediction you made from the tables, and you can say which lines are promises (insertion order, sorted order, dedup refusal) and which are the reference cost shapes behind them.

## Seeing the collection cost map
<!-- bite: 1e2567fd-72d3-4a75-abb9-84ae89d1f9ba -->

The shelf as one picture: each family's job and its reference cost shape. The ordering and dedup behaviours pictured are the measured lines above; the Big-O costs are labelled reference claims, drawn as shapes and not as timings.

![The collection implementation cost map from the lesson: ArrayList is an indexed list with constant time get and linear middle insert, HashMap is the unordered key to value default with average constant lookup, TreeMap sorts keys at log cost with range queries, ArrayDeque works at both ends as stack or queue, and PriorityQueue always polls the smallest, with Big-O costs labelled reference and ordering behaviours measured in the run](images/java-collection-cost-map.svg)

## Queue and Deque — ends, not indices
<!-- bite: 906a099e-c1e8-4f64-8de8-41dea554b7b5 -->

- **`Queue<E>`** — FIFO; `offer`/`poll`/`peek`.
- **`Deque<E>`** — double-ended; push/pop/peek at *both* ends. Serves as both a stack and a queue.
- **`PriorityQueue<E>`** — not FIFO; `poll` returns the smallest element by natural order or a `Comparator`, backed by a binary heap (O(log n) insert/poll). This is the structure behind Dijkstra and top-K ([[dsa/index|DSA]]).

**Use `ArrayDeque`, not `Stack` or `LinkedList`.** The legacy `Stack` class is synchronized and effectively deprecated; `ArrayDeque` is the modern choice for both stack (`push`/`pop`) and queue (`offer`/`poll`) semantics, with better locality than `LinkedList`. (`BlockingQueue`, the concurrent producer/consumer variant, is in [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — and re-implementing one by hand is one of the [[languages/01-java/02-jvm-and-concurrency/exercises/index|exercises]].)

## Iterator
<!-- bite: 5970d74b-0405-4562-b740-fc9c28bfd687 -->

Every `Collection` is iterable; the enhanced for-loop is `Iterator` sugar. The one rule that bites: **you cannot structurally modify a collection while iterating it** with a for-each, or you get `ConcurrentModificationException`. Remove through the iterator itself, or collect-then-remove:

```java
Iterator<Transaction> it = list.iterator();
while (it.hasNext()) {
    if (it.next().isExpired()) it.remove();   // safe — via the iterator
}
// list.removeIf(Transaction::isExpired);      // cleaner, same effect
```

## Iterator: the fail-fast failure, run (intentional failure)
<!-- bite: 1937893b-4683-405d-95eb-af286f3ce747 -->

**Step 2** — save as `FailConcurrentModification.java` and run it. This is the for-each version of the same loop, removing by value mid-walk. Predict the exception before running:

```java
import java.util.ArrayList;
import java.util.List;

public class FailConcurrentModification {
    public static void main(String[] args) {
        List<String> xs = new ArrayList<>(List.of("T1", "T2", "T3"));
        for (String x : xs) {
            if (x.equals("T1")) xs.remove(x);
        }
        System.out.println(xs);
    }
}
```

Trimmed real output:

```text
Exception in thread "main" java.util.ConcurrentModificationException
	at java.base/java.util.ArrayList$Itr.checkForComodification(ArrayList.java:1095)
	at FailConcurrentModification.main(FailConcurrentModification.java:7)
```

The line that changed the list (`xs.remove(x)`) compiled happily — the failure is the iterator's next `next()` call discovering the size changed behind its back. That discovery is **fail-fast**: the iterator throws instead of silently skipping or repeating elements. The safe shapes are the two in the Iterator bite above — `it.remove()` through the iterator itself, which keeps the iterator's bookkeeping in step, or `list.removeIf(...)`, which owns the whole traversal. Worked example 2 runs both and prints the survivors.

**Done when** you can name the exact line that throws (the iterator's check, not the `remove` line), and write the `removeIf` one-liner that avoids it.

## Worked example 2: queues, deques, priority and safe removal
<!-- bite: f1d43f1f-ec0a-4be2-8115-7fe90beef60a -->

**Step 3** — save as `QueueIteratorCheck.java` and run it. One `ArrayDeque` is worked as a queue and then as a stack; `PriorityQueue` ignores arrival order; expired transactions leave two ways, by iterator and by `removeIf`:

```java
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.Iterator;
import java.util.List;
import java.util.PriorityQueue;
import java.util.Queue;

class Txn2 {
    private final String id;
    private final double amount;
    private final boolean expired;
    Txn2(String id, double amount, boolean expired) { this.id = id; this.amount = amount; this.expired = expired; }
    public String getId() { return id; }
    public double getAmount() { return amount; }
    public boolean isExpired() { return expired; }
    @Override public String toString() { return id; }
}

public class QueueIteratorCheck {
    public static void main(String[] args) {
        Queue<String> queue = new ArrayDeque<>();
        System.out.println("offer a=" + queue.offer("a") + " b=" + queue.offer("b") + " peek=" + queue.peek());
        System.out.println("poll=" + queue.poll() + " poll=" + queue.poll() + " poll empty=" + queue.poll());

        Deque<String> deque = new ArrayDeque<>();
        deque.push("first");
        deque.push("second");
        deque.addLast("last");
        System.out.println("stack pop=" + deque.pop() + " peek=" + deque.peek() + " removeLast=" + deque.removeLast());

        PriorityQueue<Integer> pq = new PriorityQueue<>(List.of(30, 10, 20));
        System.out.println("priority poll=" + pq.poll() + " poll=" + pq.poll() + " poll=" + pq.poll());

        List<Txn2> list = new ArrayList<>(List.of(
                new Txn2("T1", 10, true), new Txn2("T2", 20, false), new Txn2("T3", 30, true)));
        Iterator<Txn2> it = list.iterator();
        while (it.hasNext()) {
            if (it.next().isExpired()) it.remove();
        }
        System.out.println("after iterator.remove expired=" + list);

        List<Txn2> list2 = new ArrayList<>(List.of(
                new Txn2("T1", 10, true), new Txn2("T2", 20, false), new Txn2("T3", 30, true)));
        list2.removeIf(Txn2::isExpired);
        System.out.println("after removeIf expired=" + list2);
    }
}
```

It printed `offer a=true b=true peek=a` and `poll=a poll=b poll empty=null` — first in, first out, and an empty `poll` answering `null` rather than throwing (the `offer`/`poll`/`peek` family is the null-returning one; the `add`/`remove` family throws). As a stack it printed `stack pop=second peek=first removeLast=last`: $pop$ took the most recent push, $removeLast$ the far end — both ends, one structure. The priority queue printed `priority poll=10 poll=20 poll=30` from input $30, 10, 20$ — smallest next, not first in. Both removals printed the same survivor list: `after iterator.remove expired=[T2]` and `after removeIf expired=[T2]`.

**Done when** you predicted the priority order before the first `poll`, and can say why `[T2]` is the whole answer both times — expired means removed, order of the survivors kept.

## Comparable vs Comparator
<!-- bite: cc5451da-f13b-4e35-ae69-dae065380554 -->

- **`Comparable<T>`** — a type's *natural* order, via `int compareTo(T other)` on the class itself. Returns negative/zero/positive for less/equal/greater.
- **`Comparator<T>`** — an *external*, swappable ordering, ideal for sorting the same type multiple ways:

```java
list.sort(Comparator.comparing(Transaction::getAmount).reversed()
                     .thenComparing(Transaction::getId));
```

`Collections.sort` / `List.sort` use these; `TreeMap`/`TreeSet`/`PriorityQueue` take a `Comparator` to define their ordering.

Natural ordering lives *inside* the type: every `TreeSet<Txn>` with no comparator and every bare `Collections.sort(list)` asks `compareTo`. A `Comparator` is supplied at the sorting site, so the same transaction list sorts by amount ascending at one call and amount-descending-then-id at another, with the class untouched. The run below prints both orderings of one list.

## Worked example 3: a slot machine, then two orderings of one list
<!-- bite: 2964ebac-46f1-4418-94b0-29848349d2f7 -->

**Step 4** — save as `SlotMachineCheck.java` and run it. The slot machine is the original notes' worked example — a `Map` as a lookup table plus `getOrDefault` for the "no win" case — with one change for reproducibility: the `Random` is seeded (`new Random(42)`, the Fundamentals lesson's own advice), so the spin below is the spin every reader gets:

```java
import java.math.BigDecimal;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Random;

class Txn3 implements Comparable<Txn3> {
    private final String id;
    private final BigDecimal amount;
    Txn3(String id, String amount) { this.id = id; this.amount = new BigDecimal(amount); }
    public String getId() { return id; }
    public BigDecimal getAmount() { return amount; }
    @Override public int compareTo(Txn3 other) { return this.amount.compareTo(other.amount); }
    @Override public String toString() { return id + ":" + amount.toPlainString(); }
}

public class SlotMachineCheck {
    public static void main(String[] args) {
        String[] reel = {"cherry", "melon", "bell", "star", "seven"};
        Map<String, Integer> payouts = Map.of("cherry", 10, "melon", 20, "bell", 30, "star", 40, "seven", 50);

        Random random = new Random(42);
        String[] spin = new String[3];
        for (int i = 0; i < 3; i++) spin[i] = reel[random.nextInt(reel.length)];
        System.out.println(String.join(" | ", spin));

        int payout = spin[0].equals(spin[1]) && spin[1].equals(spin[2])   // all three match
                ? payouts.getOrDefault(spin[0], 0)
                : 0;
        System.out.println(payout > 0 ? "You win " + payout : "You lose");

        List<Txn3> txns = new ArrayList<>(List.of(
                new Txn3("T2", "20.00"), new Txn3("T1", "30.00"), new Txn3("T3", "20.00")));
        List<Txn3> natural = new ArrayList<>(txns);
        java.util.Collections.sort(natural);
        System.out.println("natural compareTo (amount asc)= " + natural);

        List<Txn3> byAmountDescThenId = new ArrayList<>(txns);
        byAmountDescThenId.sort(Comparator.comparing(Txn3::getAmount).reversed().thenComparing(Txn3::getId));
        System.out.println("amount desc, id asc= " + byAmountDescThenId);
    }
}
```

It printed `cherry | star | star` and `You lose` — no three-of-a-kind on this seeded spin, so the ternary picked $0$ without ever consulting `getOrDefault`; the lookup table itself is the `Map.of(...)` line. The orderings printed `natural compareTo (amount asc)= [T2:20.00, T3:20.00, T1:30.00]` — equal amounts keep input order in a stable sort — and `amount desc, id asc= [T1:30.00, T2:20.00, T3:20.00]`, the external comparator reversing the amount key and then breaking the $20.00$ tie by id.

**Done when** you said the spin verdict before running (not a win), and can point at the one line that defines natural order inside `Txn3` and the one line that imposes an outside order on the same list.

## Choosing — the one-line heuristic
<!-- bite: 7cb7448c-346e-45e9-bb28-0d1ce01f0490 -->

- Ordered, indexed, duplicates OK → **`ArrayList`**
- Uniqueness / membership test → **`HashSet`** (insertion order → `LinkedHashSet`; sorted → `TreeSet`)
- Key→value → **`HashMap`** (deterministic iteration → `LinkedHashMap`; sorted/range → `TreeMap`; concurrent → `ConcurrentHashMap`)
- Stack or queue → **`ArrayDeque`**
- "Smallest/largest next" → **`PriorityQueue`**

Getting this choice right is often a bigger performance win than any micro-optimization — an O(n) `list.contains()` in a hot loop that should have been an O(1) `set.contains()` is a classic, and exactly the secondary-index insight in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC & Data Modeling]].

That last sentence is the lesson in one line: Worked example 1 counted five comparisons to find the fifth element of a list. In a `HashSet` the same question — "seen this ID?" — is the bucket question the dedup work already answered in $O(1)$ average-shaped time. The heuristic is the choice; the costs behind it are the reference shapes drawn in the cost-map picture.

## The Java in this lesson
<!-- bite: debb01cc-cef1-4eb3-b1f7-090d109215d6 -->

1. **Framework shape**: `Collection<E>` and `Map<K, V>` roots; program to the interface (`List<T> xs = new ArrayList<>()`), hold the implementation.
2. **List**: `ArrayList` by default — indexed `get` reference $O(1)$, middle insert shifting, linear `contains` counted at $5$ comparisons to index $4$; `LinkedList` only when the node is already in hand, which it rarely is.
3. **Set**: `HashSet` dedup measured (`add` second `SUB1` returns `false`), `LinkedHashSet` insertion order, `TreeSet` sorted order — all three printed on the same input.
4. **Map**: `put` overwrites ($0.50 \to 0.75$ measured), absent reads `null`, `getOrDefault` answers the fallback, `entrySet` walks key and value together; `LinkedHashMap` iterates in put order, `TreeMap` answers `firstKey` sorted; bucket treeification at $8$ is a labelled JDK-internal reference claim.
## The Java in this lesson: continued
<!-- bite: 6ef8bd30-4400-4e40-afd8-cee87e08a37d -->

5. **Queue/Deque**: `ArrayDeque` is the modern stack and queue — FIFO `offer`/`poll`/`peek` returning `null` when empty, `push`/`pop` at one end, `removeLast` at the other; `PriorityQueue` polls smallest by heap, not FIFO. Legacy `Stack` is avoided.
6. **Iterator**: fail-fast — removing by value inside a for-each threw `ConcurrentModificationException` at the iterator's check; `it.remove()` and `removeIf` both left `[T2]`.
7. **Ordering**: `Comparable` is the type's own natural order (`compareTo`, negative/zero/positive); `Comparator` is external and composable — `comparing(...).reversed().thenComparing(...)` reorders the same list without touching its class.

## Common pitfalls and traps
<!-- bite: 07bb0702-0eb4-4f4f-bf08-bd91aaac0794 -->

1. **Removing by the wrong overload.** `remove("apple")` removes a value; `remove(0)` removes index $0$. On a `List<String>` both compile where the argument type decides — passing an index-looking string or a value-looking int silently means the other thing.
2. **Modifying a collection inside a for-each.** The iterator is fail-fast: `xs.remove(x)` inside the loop threw `ConcurrentModificationException` at the next `next()` call. Remove through the iterator or with `removeIf`.
3. **Linear `contains` in a hot loop.** The count in Worked example 1 — index-plus-one comparisons — is the $O(n)$ every `list.contains(...)` pays. Membership questions belong to a `Set`.
4. **Trusting `HashMap` iteration order.** There is none promised. The run's map printed its overwrite and removal correctly and could print keys in any order on another JVM — need order, use `LinkedHashMap` or `TreeMap` and say so.
## Common pitfalls and traps: continued
<!-- bite: 22dc470b-e8eb-4a6f-b0d2-196824344d58 -->

5. **Reaching for `LinkedList` for its middle-insert $O(1)$.** Reaching the node is $O(n)$ and the per-node overhead loses to `ArrayList` in most real workloads; the table's asterisk is the whole story.
6. **Using `Stack` or `LinkedList` as a deque.** Legacy `Stack` is synchronized and effectively deprecated; `ArrayDeque` is the modern stack/queue with better locality — Worked example 2 ran one instance as both.
7. **Expecting FIFO from `PriorityQueue`.** `poll` returns the smallest by natural order or comparator — $10$ before $20$ before $30$ in the run, whatever the arrival order was.
8. **Broken `hashCode` letting duplicates into a `Set`.** Equal objects hashing differently land in different buckets and both stay — the OOP lesson's contract, with money on it here.
9. **Re-sorting with a comparator when the type already has a natural order** — or editing the class to add a second order. `Comparable` is one order inside the type; every further order is a `Comparator` at the call site.

## Check your understanding
<!-- bite: 47db4851-0ce0-4a9f-a483-7d89a264f959 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3f1951e1" -->
   You need "have I seen this subscription ID before?" thousands of times per second, order irrelevant. Which structure answers it?

   - [ ] `ArrayList`, scanned with `contains`
   - [x] `HashSet` (or `ConcurrentHashMap.newKeySet()` when threads share it)
   - [ ] `TreeSet`, for the sorted order

   <details><summary>Answer</summary>

   `HashSet`. Membership is the bucket question — average $O(1)$ — where the list scan costs one comparison per element passed (Worked example 1 counted $5$ to reach index $4$). Sorted order buys nothing here and costs $O(\log n)$; the projects' dedup uses the concurrent key-set form of the same idea.

   </details>

2. <!-- q: exact id="814c502a" answer="second-put-first" -->
   A `LinkedHashMap` is fed `put("second-put-first", 2)` then `put("first-put-second", 1)`. Iterating `entrySet()` in order, type the first key printed.

   <details><summary>Answer</summary>

   `second-put-first`. Insertion-ordered maps iterate in put order however the names read — Worked example 1 printed exactly this pair in exactly this order.

   </details>

3. <!-- q: gap id="08fa6ef6" answers="false" -->
   `Set<String> ids = new HashSet<>(); ids.add("SUB1");` then `ids.add("SUB1")` again returns ___.

   <details><summary>Answer</summary>

   `false`. The second add finds the bucket already holding an equal element, refuses the duplicate and reports `false` — the run printed `add SUB1=true again=false size=1`.

   </details>

4. <!-- q: mcq id="832b739c" -->
   Inside a for-each over an `ArrayList`, you remove the current element with `xs.remove(x)`. What happens?

   - [x] `ConcurrentModificationException` at the iterator's next check
   - [ ] The loop quietly skips the following element and finishes
   - [ ] A compile error: collections cannot change during iteration

   <details><summary>Answer</summary>

   The fail-fast iterator throws on its next `next()` — run and quoted in this lesson. Use `it.remove()` through the iterator, or `list.removeIf(...)` after the walk, both of which printed `[T2]` in Worked example 2.

   </details>

5. <!-- q: exact id="02a56db2" answer="10" -->
   `PriorityQueue<Integer> pq = new PriorityQueue<>(List.of(30, 10, 20));` Type `pq.poll()`.

   <details><summary>Answer</summary>

   $10$. A priority queue polls the smallest element by natural order, not the first inserted — Worked example 2 polled $10$, then $20$, then $30$ from the same input.

   </details>

6. <!-- q: open id="b52c3ae5" -->
   What is the difference between `Comparable` and `Comparator`, and when does each belong?

   <details><summary>Answer</summary>

   Model answer: `Comparable<T>` is a type's single natural order, written inside the class as `int compareTo(T other)` returning negative/zero/positive; sorting, `TreeSet` and `PriorityQueue` use it by default. `Comparator<T>` is an external, swappable ordering supplied at the sorting site — `comparing(getAmount).reversed().thenComparing(getId)` — so one type sorts many ways without the class changing. Natural order inside the type for the one true order; comparators for every additional order.

   </details>

## Check your understanding: worked problems
<!-- bite: a99bbeb1-9c72-466c-99a4-7eea22c0d27c -->

1. <!-- q: exact id="02cd95e6" answer="3" -->
   A manual scan walks `["id0", "id1", "id2", "id3", "id4"]` counting one comparison per element until it matches `"id2"`. Type the comparison count.

   <details><summary>Answer</summary>

   $3$. One step at a time: `"id0"` compared, count $1$; `"id1"` compared, count $2$; `"id2"` compared, count $3$ — stop. The count is index-plus-one, exactly as Worked example 1 measured for `"id4"` at $5$.

   </details>

2. <!-- q: exact id="c2e805d0" answer="2" -->
   `Set<String> ids = new TreeSet<>(); ids.add("SUB2"); ids.add("SUB1"); ids.add("SUB2");` Type `ids.size()`.

   <details><summary>Answer</summary>

   $2$. The first `SUB2` enters; `SUB1` enters; the second `SUB2` finds an equal element already present and is refused. A set holds unique elements only — size $2$, iterating as `[SUB1, SUB2]`.

   </details>

3. <!-- q: exact id="cac4d613" answer="0.75" -->
   `Map<String, Double> prices = new HashMap<>(); prices.put("apple", 0.50); prices.put("apple", 0.75);` Type `prices.get("apple")`.

   <details><summary>Answer</summary>

   $0.75$. `put` on an existing key overwrites its value — there is one entry per key, holding the most recent put. Worked example 1 printed `apple after overwrite=0.75`.

   </details>

4. <!-- q: open id="23625038" -->
   A for-each loop over a list of transactions removes expired ones with `list.remove(t)` and crashes intermittently — sometimes it finishes, sometimes it throws. Diagnose the intermittency risk and give the two safe rewrites from this lesson.

   <details><summary>Answer</summary>

   Model answer: the loop is an `Iterator` in disguise, and the iterator is fail-fast — it checks the modification count on `next()`, so whether the change is caught depends on where in the walk it happens and which iterator implementation is underneath; either way the program is relying on unspecified behaviour. The safe rewrites: walk with an explicit `Iterator` and call `it.remove()` (the iterator's own bookkeeping stays in step), or collect the decision into `list.removeIf(Txn::isExpired)`, which owns the traversal. Worked example 2 ran both; each left `[T2]` and neither threw.

   </details>

## Practice — independent task
<!-- bite: 897a9095-a4d6-4172-915f-cdacb6442acf -->

In your own scratch folder:

1. Write `HeuristicCheck.java`: given a list of IDs with duplicates you invent, dedup them with a `HashSet`, then print them sorted with a `TreeSet` built from the set — and in a comment, give the one-line heuristic reason for each choice.
2. Write `SafeRemoveCheck.java`: filter a list of expired transaction IDs two ways — explicit `Iterator.remove()` and `removeIf` — on two fresh copies, printing both survivor lists. Then, in a separate file you keep only until it throws, run the for-each removal and paste the trimmed `ConcurrentModificationException` into a comment in `SafeRemoveCheck.java`.
## Practice — independent task: continued
<!-- bite: 1c6eeb21-d8c7-420b-bcad-e4bc1f3586f1 -->

3. Write `OrderCheck.java`: one list of transactions (id, amount), sorted three ways — natural `Comparable` order, amount descending, then amount ascending with id breaking ties through a `Comparator` — printing all three. Say in a comment which order lives inside the type and which two live at the call site.

**Done when** the dedup and the sort print in the orders the heuristic predicts, both safe removals agree with each other and your comment quotes your own machine's fail-fast exception, and the three transaction orderings differ exactly where the comparators say they should — each programme compiled and run.

## Tradeoffs, limits and extensions
<!-- bite: 2ae96c0c-3052-4fbd-b615-99050c07e72c -->

Every implementation on the shelf trades the same currencies: order, duplicates, and cost. `ArrayList` buys indexed access and pays linear scans and middle shifts; `HashMap` buys average-constant buckets and pays order away entirely, with `LinkedHashMap` and `TreeMap` buying ordered iteration back at their own prices; `TreeMap`'s range queries (`headMap`, `subMap`, `firstKey`) are the sorted dividend. The cost figures throughout are reference shapes — array, hash table, tree, heap — while the behaviours (dedup refusal, insertion order, sorted order, fail-fast throwing, smallest-first polling) are the measured lines of the worked examples; no timing in this lesson converts one into the other. Thread-safety is the standing extension: `ConcurrentHashMap` and its key-set view are the concurrent forms, and their guarantees belong to the concurrency lessons. Choosing the right structure, as the heuristic bite puts it, is often a bigger win than micro-optimising the wrong one.

## Before moving on
<!-- bite: daebf7ba-4e75-4baf-ab38-872178d9556b -->

Lists shift, sets refuse duplicates, maps overwrite and iterate as chosen, deques work both ends, priority queues poll the smallest, iterators police their own walks, and orderings live inside types or beside them. What none of those structures do yet is *transform* their contents declaratively — filter, map, group, reduce — as a lazy pipeline explained once and run on demand.

**Next:** [[languages/01-java/01-language/06-functional-programming|06 — Functional Programming]]. Functional interfaces, lambdas with their capture rules, method references, the Stream API traced element by element, composition, and `Optional` — absence as a type.

## Related
<!-- bite: ed081914-1a76-4c61-bc9b-0817c21b4a65 -->
- [[languages/01-java/01-language/04-generics|Generics]] — every collection is generic
- [[languages/01-java/01-language/06-functional-programming|Functional Programming]] — streams operate over collections
- [[languages/01-java/02-jvm-and-concurrency/02-concurrency|Concurrency]] — the thread-safe collection variants
- [[dsa/index|DSA]] — the data structures and their Big-O, language-agnostic

## About this lesson
<!-- bite: 438204a7-eb66-496a-9e41-ac933011f630 -->

- **Source:** the projects used `ArrayList`, `HashMap`, `ConcurrentHashMap`, and `Set` heavily (the secondary-index and dedup work in [[languages/01-java/04-persistence/01-jdbc-and-data-modeling|JDBC & Data Modeling]] and [[languages/01-java/06-applied-systems/02-id-generation-and-idempotency|ID Generation]] is real). The systematic framework tour — every interface, the implementation tradeoffs, Big-O — is filled in from [roadmap.sh Java](https://roadmap.sh/java) because it's fundamental and interview-critical, and choosing the right structure is a genuine performance lever.
- **Run-verified:** every complete programme printed here was compiled and run on the authoring machine with `javac 21.0.13` / Temurin OpenJDK `21.0.13` (LTS), standard library only, each with `javac -Xlint:all -d out <file>.java` and `java -cp out <Class>` — `CollectionsCheck` (dedup `false` on second `SUB1`, `LinkedHashSet` insertion order `[SUB2, SUB1, SUB3]`, `TreeSet` sorted, overwrite to $0.75$, `LinkedHashMap` put order, `TreeMap.firstKey` `apple`, manual scan $5$ comparisons to index $4$), `QueueIteratorCheck` (FIFO polls, stack/deque both-ends, priority polls $10$/$20$/$30$, both removals leaving `[T2]`), and `SlotMachineCheck` (seeded spin `cherry | star | star`, `You lose`, natural and comparator orderings printed). The intentional failure `FailConcurrentModification` was compiled with `-Xlint:all` and run to capture the trimmed `ConcurrentModificationException` quoted in place. Corrections made against the original fragments, both run-verified in the printed programmes: the slot machine's `Random` is seeded with $42$ for reproducibility (the original left the spin nondeterministic — the lesson now says so and states the seeded spin), and `TreeMap` is declared with its concrete type where `firstKey()` is called, since the `Map` interface does not declare that method. Cost figures ($O(1)$, $O(n)$, $O(\log n)$), the ~1.5× growth typicality, and the bucket-treeification-at-$8$ bound are labelled reference claims in place; no timing asserts them.
- **Level:** Beginner-to-intermediate. **Covers:** the framework shape and programming to the interface, `List` and `Set` implementations with their orderings, `Map` implementations with the everyday surface and labelled internals, `Queue`/`Deque`/`PriorityQueue`, fail-fast `Iterator` semantics with safe removal, `Comparable` against `Comparator`, and the choosing heuristic.
