---
id: ff95e817-34bc-4f5c-8bfa-01885018cc0f
---

# Capstone 2: The Hash Table

**The parser from [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]] hands over good lines one at a time; this lesson builds the hash table that aggregates them by path.**

## Before you start
<!-- bite: ac89244d-d7a2-4522-b98f-e68580c39b2e -->

You need [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]] done: `parse_check` printing its recorded run with the counters at $0$/$0$, and the stubs generated. You should be able to state the parser's return codes and say why a rejected line leaves nothing live. The table here is implemented by you, the learner, to a stated contract — spec first, code second, exactly the order an independent build demands.

After this lesson you will be able to:

1. State the table's operations, collision policy and growth rule before seeing code.
2. Predict the bucket count after a stated number of keys, one doubling at a time.
3. Read a measured growth row (buckets, collisions, longest chain) and explain each number.
4. Say why iteration order is never promised and what the report does about it instead.

## What this table is
<!-- bite: 4b4c4b0a-b874-4b10-b668-3f76222d6466 -->

The aggregate table is a hash table keyed by path string, storing for each path a hit count, a byte total and an error count (hits with status at least $400$). It is the capstone's one data structure, implemented from scratch in standard C with no external library: the collision policy, growth rule and hash walk are this project's own choices, stated in its header where a reader can hold them against the code.

## Think of it like this
<!-- bite: 60ab4b00-7978-4c21-94c6-2700aca6bd3c -->

Think of a coat check with numbered tickets. Your ticket number hashed by a fixed rule sends you to one row of hooks; if that row is taken, your coat hangs on the same row's chain and the attendant counts one collision. When the rows fill past three quarters, the hall doubles its rows and re-hangs every coat by the same rule — nobody's ticket changes.

**Where the analogy stops working.** Hooks do not re-sort themselves when a new hall opens, and a coat check never meets an attacker who picks tickets to collide. The table's hash walk is fixed and public, so adversarial keys can force long chains; that worst case is named in Tradeoffs, not solved here.

## Where we stopped
<!-- bite: 38182aab-624a-4930-8209-5a7e429b9478 -->

`logwatch-c/` holds the counting allocator, the parser, `parse_check.c` passing, and the two stub files with their six predicted good lines. Nothing aggregates yet: the parser's output has nowhere to go. This lesson adds the table pair (`aggtable.h`, `aggtable.c`) and a scratch `stats_check.c` that measures the table's growth on stated workloads before the final programme trusts it.

## Terms used in this lesson
<!-- bite: 69602204-4c80-4934-b766-b685b1975269 -->

1. **Bucket**: One slot of the table's array, holding the head of a chain. The bucket count is the table's capacity in slots, and it only ever doubles.
2. **Chain**: The short linked list hanging from one bucket, holding every key that hashed to that bucket. Chain length is where lookup cost lives.
3. **Collision**: This project's counted event — a new key whose bucket already holds a chain at insert time. Rehash moves during growth are not collisions; the header states this, because other texts count differently.
4. **Load factor**: Unique keys divided by bucket count, written $\lambda = \frac{n}{b}$ below. The growth rule triggers before a new key would push it past $\frac{3}{4}$.
5. **Rehash**: Re-linking every entry into a doubled bucket array by the same hash rule. Entries and their owned key strings move; nothing is re-allocated except the bucket array itself.

## The table before the code
<!-- bite: ab49ab82-6232-4312-bdaf-61671ef8e92a -->

The operations, what each is for, and what it costs on the average case this design targets:

- `agg_create(buckets)` — make a table; $0$ means $16$. Cost: the bucket array.
- `agg_add(t, path, status, bytes)` — add one hit; an existing path accumulates, a new path is inserted. Returns $0$, $-1$ on allocation failure, $-2$ on invalid argument (empty path, status outside $100$–$599$, negative bytes). Average cost: one hash walk plus a short chain scan.
- `agg_find(t, path, out)` — copy one path's counts out; $1$ found, $0$ absent. The copy-out shape matters: no pointer into the table's internals ever escapes.
- `agg_collect(t, out, cap)` — copy up to `cap` entry views out in bucket order, for sorting and reporting. Order is bucket order and is never promised.
- `agg_unique`, `agg_buckets`, `agg_collisions`, `agg_max_chain` — the measurement readers the statistics programme and the benchmark print.

## The collision policy, stated
<!-- bite: 01dbdd01-acbe-430c-a059-746378d96a96 -->

Separate chaining, growth at load $\frac{3}{4}$, doubling buckets, collisions counted only for new keys landing in a busy bucket after any growth that insert triggered. The hash is a fixed multiply-and-xor walk over the key bytes with published constants written in the code — chosen once, stated in the header, and honest about its limit: a fixed public hash admits adversarial collisions, which this capstone names rather than defends against.

One arithmetic thread to hold before the code: starting from $16$ buckets, a new key triggers growth exactly when $(unique + 1) \times 4 > buckets \times 3$. Walk it: with $12$ unique keys the next key checks $13 \times 4 = 52 > 48$, true, so the table doubles to $32$ before inserting the $13$th key. One operation at a time, same rule every doubling.

## The table: header
<!-- bite: 6a24328f-5cdb-4ea7-bb7a-e12bfca18e4f -->

Save as `logwatch-c/include/logwatch/aggtable.h`. The header carries the policy in its comment because the policy is part of the contract a caller depends on — iteration order, collision meaning, growth trigger — not implementation trivia:

```c
#ifndef LOGWATCH_AGGTABLE_H
#define LOGWATCH_AGGTABLE_H

#include <stddef.h>

/* Aggregate counts by path, in a hash table this project implements.
 *
 * Collision policy, stated honestly: separate chaining. Each bucket is
 * a short linked list; a new key whose bucket already holds a chain is
 * counted as one collision (agg_collisions) and linked at the head of
 * that chain. The bucket count starts at the caller's request (0 means
 * 16) and doubles whenever the unique-key count would pass a load
 * factor of 3/4, re-linking every entry into the new buckets; rehash
 * moves are not counted as collisions. The hash is a fixed
 * multiply-and-xor walk over the key bytes. Iteration order is bucket
 * order and is never promised; report.c sorts before printing. */

typedef struct {
    const char *path;      /* owned by the table; do not free */
    size_t hits;
    long long bytes;
    size_t errors;         /* hits with status >= 400 */
} AggEntry;

typedef struct AggTable AggTable;

AggTable *agg_create(size_t initial_buckets);
void agg_destroy(AggTable *t);

/* 0 ok, -1 allocation failure, -2 invalid argument
 * (NULL/empty path, status outside 100..599, negative bytes). */
int agg_add(AggTable *t, const char *path, int status, long long bytes);

/* 1 found (*out filled with a copy of the counts), 0 not found. */
int agg_find(const AggTable *t, const char *path, AggEntry *out);

size_t agg_unique(const AggTable *t);
size_t agg_buckets(const AggTable *t);
size_t agg_collisions(const AggTable *t);
size_t agg_max_chain(const AggTable *t);

/* Copy up to cap entry views into out (allocated by the caller with
 * lw_alloc); returns how many were filled. The path strings stay owned
 * by the table. */
size_t agg_collect(const AggTable *t, AggEntry *out, size_t cap);

#endif
```

## The table: code
<!-- bite: 775edb63-1de3-4e56-8017-8816e83151b9 -->

Save as `logwatch-c/src/aggtable.c`. Follow `agg_add`'s order, because the collision definition lives in it: search the chain first (an existing key accumulates and is never a collision), then grow if the new key would pass the load rule, then count a collision if the possibly-new bucket is busy, then link at the head. `agg_grow` re-links the same `Entry` nodes into a fresh `calloc`ed array — entries and key strings are not re-allocated, so nothing a caller copied out can dangle from a rehash:

```c
#include "logwatch/aggtable.h"

#include "logwatch/alloc.h"

#include <stdint.h>
#include <stdlib.h>
#include <string.h>

typedef struct Entry {
    char *path;
    size_t hits;
    long long bytes;
    size_t errors;
    struct Entry *next;
} Entry;

struct AggTable {
    Entry **buckets;
    size_t nbuckets;
    size_t unique;
    size_t collisions;
};

static unsigned long long hash_path(const char *s) {
    unsigned long long h = 1469598103934665603ULL;
    const unsigned char *p = (const unsigned char *)s;
    while (*p != '\0') {
        h ^= (unsigned long long)*p;
        h *= 1099511628211ULL;
        p++;
    }
    return h;
}

static char *dup_string(const char *s) {
    size_t len = strlen(s);
    if (len == SIZE_MAX) {
        return NULL;
    }
    char *copy = lw_alloc(len + 1);
    if (!copy) {
        return NULL;
    }
    memcpy(copy, s, len + 1);
    return copy;
}

AggTable *agg_create(size_t initial_buckets) {
    if (initial_buckets == 0) {
        initial_buckets = 16;
    }
    AggTable *t = lw_alloc(sizeof *t);
    if (!t) {
        return NULL;
    }
    t->buckets = lw_calloc(initial_buckets, sizeof *t->buckets);
    if (!t->buckets) {
        lw_release(t, sizeof *t);
        return NULL;
    }
    t->nbuckets = initial_buckets;
    t->unique = 0;
    t->collisions = 0;
    return t;
}

void agg_destroy(AggTable *t) {
    if (!t) {
        return;
    }
    for (size_t i = 0; i < t->nbuckets; i++) {
        Entry *e = t->buckets[i];
        while (e) {
            Entry *next = e->next;
            lw_release(e->path, strlen(e->path) + 1);
            lw_release(e, sizeof *e);
            e = next;
        }
    }
    lw_release(t->buckets, t->nbuckets * sizeof *t->buckets);
    lw_release(t, sizeof *t);
}

static int agg_grow(AggTable *t) {
    if (t->nbuckets > SIZE_MAX / 2) {
        return -1;
    }
    size_t bigger = t->nbuckets * 2;
    Entry **fresh = lw_calloc(bigger, sizeof *fresh);
    if (!fresh) {
        return -1;
    }
    for (size_t i = 0; i < t->nbuckets; i++) {
        Entry *e = t->buckets[i];
        while (e) {
            Entry *next = e->next;
            size_t at = (size_t)(hash_path(e->path) % bigger);
            e->next = fresh[at];
            fresh[at] = e;
            e = next;
        }
    }
    lw_release(t->buckets, t->nbuckets * sizeof *t->buckets);
    t->buckets = fresh;
    t->nbuckets = bigger;
    return 0;
}

int agg_add(AggTable *t, const char *path, int status, long long bytes) {
    if (!t || !path || path[0] == '\0' || status < 100 || status > 599 || bytes < 0) {
        return -2;
    }
    size_t at = (size_t)(hash_path(path) % t->nbuckets);
    for (Entry *e = t->buckets[at]; e; e = e->next) {
        if (strcmp(e->path, path) == 0) {
            e->hits += 1;
            e->bytes += bytes;
            if (status >= 400) {
                e->errors += 1;
            }
            return 0;
        }
    }
    /* New key: grow first if the next key would pass a load of 3/4,
     * then count a collision if the (possibly new) bucket is busy. */
    if ((t->unique + 1) * 4 > t->nbuckets * 3) {
        if (agg_grow(t) != 0) {
            return -1;
        }
        at = (size_t)(hash_path(path) % t->nbuckets);
    }
    if (t->buckets[at] != NULL) {
        t->collisions += 1;
    }
    Entry *e = lw_alloc(sizeof *e);
    if (!e) {
        return -1;
    }
    e->path = dup_string(path);
    if (!e->path) {
        lw_release(e, sizeof *e);
        return -1;
    }
    e->hits = 1;
    e->bytes = bytes;
    e->errors = (status >= 400) ? 1 : 0;
    e->next = t->buckets[at];
    t->buckets[at] = e;
    t->unique += 1;
    return 0;
}

int agg_find(const AggTable *t, const char *path, AggEntry *out) {
    if (!t || !path || !out) {
        return 0;
    }
    size_t at = (size_t)(hash_path(path) % t->nbuckets);
    for (Entry *e = t->buckets[at]; e; e = e->next) {
        if (strcmp(e->path, path) == 0) {
            out->path = e->path;
            out->hits = e->hits;
            out->bytes = e->bytes;
            out->errors = e->errors;
            return 1;
        }
    }
    return 0;
}

size_t agg_unique(const AggTable *t) {
    return t ? t->unique : 0;
}

size_t agg_buckets(const AggTable *t) {
    return t ? t->nbuckets : 0;
}

size_t agg_collisions(const AggTable *t) {
    return t ? t->collisions : 0;
}

size_t agg_max_chain(const AggTable *t) {
    if (!t) {
        return 0;
    }
    size_t best = 0;
    for (size_t i = 0; i < t->nbuckets; i++) {
        size_t len = 0;
        for (Entry *e = t->buckets[i]; e; e = e->next) {
            len += 1;
        }
        if (len > best) {
            best = len;
        }
    }
    return best;
}

size_t agg_collect(const AggTable *t, AggEntry *out, size_t cap) {
    if (!t || !out) {
        return 0;
    }
    size_t filled = 0;
    for (size_t i = 0; i < t->nbuckets && filled < cap; i++) {
        for (Entry *e = t->buckets[i]; e && filled < cap; e = e->next) {
            out[filled].path = e->path;
            out[filled].hits = e->hits;
            out[filled].bytes = e->bytes;
            out[filled].errors = e->errors;
            filled += 1;
        }
    }
    return filled;
}
```

## Worked example: measuring growth before trusting it
<!-- bite: a8277f34-e666-4541-8408-c48c31d53924 -->

Save as `logwatch-c/stats_check.c`, another scratch programme. It inserts the keys `/item/0` up to the stated count into fresh tables at stated starting sizes and prints the four measurement readers — the same sequential workload shape the tests and the benchmark reuse:

```c
#include "logwatch/aggtable.h"
#include "logwatch/alloc.h"

#include <stdio.h>

static int run_for(size_t keys, size_t start_buckets) {
    AggTable *t = agg_create(start_buckets);
    if (!t) {
        return 1;
    }
    char path[32];
    for (size_t i = 0; i < keys; i++) {
        int n = snprintf(path, sizeof path, "/item/%zu", i);
        if (n < 0 || (size_t)n >= sizeof path) {
            agg_destroy(t);
            return 1;
        }
        if (agg_add(t, path, 200, 10) != 0) {
            agg_destroy(t);
            return 1;
        }
    }
    printf("keys=%zu start=%zu unique=%zu buckets=%zu collisions=%zu max_chain=%zu\n",
           keys, start_buckets, agg_unique(t), agg_buckets(t),
           agg_collisions(t), agg_max_chain(t));
    agg_destroy(t);
    return 0;
}

int main(void) {
    if (run_for(40, 4) != 0) {
        return 1;
    }
    if (run_for(40, 16) != 0) {
        return 1;
    }
    if (run_for(200, 16) != 0) {
        return 1;
    }
    if (run_for(1024, 16) != 0) {
        return 1;
    }
    if (lw_live_blocks() != 0) {
        printf("leak: %ld blocks live\n", lw_live_blocks());
        return 1;
    }
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -Iinclude stats_check.c src/aggtable.c src/alloc.c -o stats_check && ./stats_check
```

## Worked example: reading the growth rows
<!-- bite: 59b0d56c-c0cd-4eb0-892d-3ee4b342c9f3 -->

The recorded run:

```text
keys=40 start=4 unique=40 buckets=64 collisions=14 max_chain=2
keys=40 start=16 unique=40 buckets=64 collisions=14 max_chain=2
keys=200 start=16 unique=200 buckets=512 collisions=96 max_chain=2
keys=1024 start=16 unique=1024 buckets=2048 collisions=338 max_chain=3
```

## Worked example: reading one row fully
<!-- bite: ea2f4305-7500-48ca-b991-10b181ac98d6 -->

Read the $40$-key row from $16$ buckets one doubling at a time: growth fires before the $13$th key ($13 \times 4 = 52 > 48$, doubling to $32$), again before the $25$th ($25 \times 4 = 100 > 96$, doubling to $64$), and $40$ keys never threaten $64 \times 3 / 4 = 48$ slots. Final load $\lambda = \frac{40}{64} = 0.625$, under the $\frac{3}{4}$ trigger. The $14$ collisions are new keys whose bucket was already busy when they arrived; the longest chain stayed at $2$, so no lookup ever walked more than two entries on this workload.

The first two rows agreeing is itself the lesson: starting at $4$ or $16$ buckets, the doubling sequence converges to the same $64$ before the $40$th key, and because growth rehashes by the same hash, the collision count lands the same. Starting size changes *when* you grow, not where you end up at this scale. Predict the $200$-key row the same way before trusting it: doublings at the $13$th, $25$th, $49$th, $97$th and $193$rd keys take $16$ to $512$ buckets, and $\lambda = \frac{200}{512} \approx 0.39$ at the end.

**Done when** your run prints these four rows and you predicted each final bucket count before running.

## Seeing growth and collisions measured
<!-- bite: 9ac99ca8-d70c-4aa3-bdcc-d3659f931a2b -->

The measured rows as one picture — doubling buckets, collision counts and longest chains for the sequential workloads, plus the randomised-order bench row the last capstone lesson records ($313$ collisions at the same $2048$ buckets, because insertion order changes which arrivals collide):

![Measured hash table growth and collisions for sequential item keys: 40 keys from 4 or 16 starting buckets both end at 64 buckets with 14 collisions and max chain 2, 200 keys end at 512 buckets with 96 collisions and max chain 2, and 1024 keys end at 2048 buckets with 338 collisions and max chain 3, doubling whenever a new key would pass a three quarter load](images/c-hash-growth.svg)

## Step 1: build the table, predict the first row
<!-- bite: 460d3c6d-2a70-4a98-b460-1ba307df87b1 -->

Save the table pair, compile `stats_check.c`, and — before running — write your predicted bucket count for $40$ keys starting from $16$, doubling one step per line as in the policy section.

**Done when** the printed row matches your prediction and the counters end at $0$ live blocks after every `agg_destroy`.

## Step 2: predict, then measure, the large row
<!-- bite: f2e642b2-11ce-42a5-9066-fd92f93a9289 -->

Write the doublings for $1024$ keys from $16$ (seven doublings: count them on the rule), predict final buckets, then run and compare. Record collisions and max chain from the run and say in one sentence each what they mean.

**Done when** all four rows match the recorded run and each of your four bucket predictions was written before its run.

## The C in this lesson
<!-- bite: 5ee71d21-b82f-404c-b903-c8f12e4d8338 -->

1. **Policy before code**: separate chaining, load trigger $\lambda > \frac{3}{4}$ checked before inserting a new key, doubling growth, collisions counted on busy-bucket arrivals only — every number in the run can be re-derived from those four sentences.
2. **Copy-out views**: `agg_find` and `agg_collect` fill caller storage with copies of the counts; the table's `Entry` nodes and key strings never escape, so a rehash cannot dangle a view's numbers (the borrowed path string still belongs to the table, and the header says so).
3. **Growth without re-allocation**: `agg_grow` re-links existing nodes into a `calloc`ed bucket array; on allocation failure it returns $-1$ and the table keeps its old buckets untouched.
4. **Measured, not asserted**: the $14 / 96 / 338$ collision counts and $2 / 2 / 3$ longest chains came from running the printed programme; the diagram script re-simulates the same hash constants and growth rule in Python and asserts the same rows before drawing.

## Common pitfalls and traps
<!-- bite: 6f516bd3-6fe6-41d1-8761-d2611acc37e2 -->

1. **Counting collisions your own way, silently.** Rehash moves, probes and busy-bucket arrivals are three different events in three different designs. If the header does not define the counter, the number means whatever the reader guesses.
2. **Growing after the load is already past.** Checking growth after insertion lets $\lambda$ overshoot on the crossing insert; the rule here checks before, on the would-be count.
3. **Handing out interior pointers.** A returned `Entry *` dangles when the table grows or an entry is freed. Copy the counts out; the header's ownership sentence is the contract.
4. **Trusting bucket order.** Iteration follows the bucket array, so the same keys print in different orders at different sizes. Any output that must be stable sorts first — the report lesson does exactly this.
5. **Believing the hash is a defence.** A fixed public hash walk is predictable; hostile keys chain-collide on purpose. Naming that limit is part of the design, not an embarrassment after it.

## Check your understanding
<!-- bite: bb608a89-31c5-4bd5-a2d4-abe9009565ee -->

Try each one before you open the answer.

1. <!-- q: mcq id="caee349f" -->
   A new key arrives whose bucket already holds two entries. What does the table do, and what happens to the collision counter?

   - [ ] Rejects the key until the table grows
   - [x] Links it at the head of that chain and counts one collision
   - [ ] Probes the next buckets until a free slot appears

   <details><summary>Answer</summary>

   Head-link and count. Separate chaining stores colliding keys on the bucket's list; the counter records this arrival as one collision under the stated definition.

   </details>

2. <!-- q: exact id="f000c1a5" answer="32" -->
   Starting from $16$ buckets, the $13$th unique key triggers growth before it is inserted. Type the bucket count after that growth.

   <details><summary>Answer</summary>

   $32$: $13 \times 4 = 52 > 48 = 16 \times 3$, so the rule doubles $16$ to $32$ first, then inserts.

   </details>

3. <!-- q: gap id="1d1b9181" answers="order" -->
   `agg_collect` copies entries in bucket ___, which the header says is never promised to the caller.

   <details><summary>Answer</summary>

   Order. Bucket order depends on hash values and current size; stable output must sort, which is the report's job in the next lesson.

   </details>

4. <!-- q: open id="47f4514f" -->
   Why do the $40$-key rows starting at $4$ and at $16$ buckets both end at $64$ buckets with the same collision count?

   <details><summary>Answer</summary>

   Model answer: both doubling sequences pass through $64$ before the $40$th key (from $4$: $8, 16, 32, 64$; from $16$: $32, 64$), and rehashing by the same hash rebuilds the same chains, so by $40$ keys the tables are in the same state.

   </details>

5. <!-- q: mcq id="082eb704" -->
   `agg_add` is called with status $99$. What returns, and is anything stored?

   - [ ] $0$, stored with an error count
   - [x] $-2$, and nothing is stored
   - [ ] $-1$, an allocation failure

   <details><summary>Answer</summary>

   $-2$ invalid argument. Range validation happens before any allocation or insertion, so the table is untouched.

   </details>

6. <!-- q: exact id="90d0e45d" answer="3" -->
   For $1024$ sequential keys the recorded longest chain is $3$. Type that longest chain length.

   <details><summary>Answer</summary>

   $3$: the measured row reads `max_chain=3` — no lookup on that workload walked more than three entries.

   </details>

## Check your understanding: worked problems
<!-- bite: 1973ab87-4e96-4d15-a0b2-dc0ae36ebccc -->

1. <!-- q: exact id="9ecb09a9" answer="96" -->
   A table holds $24$ unique keys in $32$ buckets. The next new key checks $25 \times 4$ against $32 \times 3$. Type the right-hand side it compares against.

   <details><summary>Answer</summary>

   $96$: $32 \times 3 = 96$, and $25 \times 4 = 100 > 96$, so that $25$th key grows the table to $64$ buckets first.

   </details>

2. <!-- q: mcq id="0123e21f" -->
   Starting from $32$ buckets, before which unique-key number does the first doubling fire?

   - [ ] The $24$th key ($24 \times 4 = 96$, not greater than $32 \times 3 = 96$)
   - [x] The $25$th key ($25 \times 4 = 100 > 96$)
   - [ ] The $33$rd key (one per bucket)

   <details><summary>Answer</summary>

   The $25$th. The rule is strict inequality against $3/4$ of the bucket count: $24$ keys exactly meet the load and stay; the $25$th would pass it, so growth fires first.

   </details>

3. <!-- q: exact id="cb9b9103" answer="64" -->
   $40$ keys end in $64$ buckets. Type the final bucket count for $40$ sequential keys starting from $16$ buckets.

   <details><summary>Answer</summary>

   $64$: doublings before the $13$th and $25$th keys take $16 \to 32 \to 64$, and $40$ keys stay under $\frac{3}{4}$ of $64$.

   </details>

4. <!-- q: open id="888cb48b" -->
   A row reads `keys=200 start=16 unique=200 buckets=512 collisions=96 max_chain=2`. Explain the $96$ in one sentence that a reader could check against the header's definition.

   <details><summary>Answer</summary>

   Model answer: of the $200$ first-time insertions, $96$ found their (possibly just-grown) bucket already holding a chain and were counted as collisions; rehash moves during the five doublings are not in that number.

   </details>

## Practice — independent task
<!-- bite: d538c0b0-3fb4-4350-ae3a-a3db1ece4d88 -->

Extend your `stats_check.c` with one row of your own choosing — for example $500$ keys from $16$ buckets. Predict the final bucket count on paper first (doubling by doubling), then run and compare; record collisions and max chain from the run.

**Done when** your predicted bucket count matches the printed row, the counters end at zero, and you can say which insert number triggered the last doubling.

## Your project so far
<!-- bite: 5a350cf5-643d-4a78-90c7-8540d383022b -->

```text
menu/
├── CMakeLists.txt          ← lesson 13: prices and stack libraries, menu and test_stack executables, extensions off
├── Makefile                ← lesson 13: pattern rule, -MMD -MP deps, phony all/clean/test
├── include/
│   └── menu/
│       ├── prices.h          ← lesson 05: int32_t prices and int64_t total, self-contained via <stdint.h>
│       └── stack.h           ← lesson 12: opaque Stack with the five stack functions
├── src/
│   ├── main.c                ← lesson 12: bills pushed, popped 1800 2500 3000, both totals 7300
│   ├── prices.c              ← lesson 05: definitions at exact widths; static helper total_of in int64_t
│   └── stack.c               ← lesson 12: struct Stack defined here only; static grow doubles from 8
├── tests/
│   └── test_stack.c          ← lesson 12: plain main, assert-driven, prints ok
└── third_party/              ← empty: vendored code lands here when a build needs it
logwatch-c/
├── include/logwatch/
│   ├── aggtable.h            ← lesson 16: AggEntry copy-out views and the stated collision policy
│   ├── alloc.h               ← lesson 15: counting wrappers lw_alloc/lw_calloc/lw_grow/lw_release
│   └── logline.h             ← lesson 15: LogLine struct and the one accepted line shape
├── src/
│   ├── aggtable.c            ← lesson 16: chaining table, doubling at load 3/4, counted collisions
│   ├── alloc.c               ← lesson 15: live block/byte counters behind the wrappers
│   └── logline.c             ← lesson 15: parser with owned copies, failure labels free partials
└── stubs/
    ├── fetch1.log            ← lesson 15: generated, 4 lines including 1 malformed
    └── fetch2.log            ← lesson 15: generated, 4 lines including 1 blank
```

`menu/` remains untouched beside the gathering capstone; the table's copy-out discipline is [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s opaque-module habit applied to a structure the lessons had not yet built. `parse_check.c` and `stats_check.c` are scratch programmes in the folder and appear in no tree.

## Tradeoffs, limits and extensions
<!-- bite: 7b724e5f-7a8c-4044-a06c-0262bc7b1b49 -->

Chaining was chosen over open addressing for one reason: growth re-links nodes without moving entry storage, and the collision definition stays readable. The costs are named with it — per-entry allocation (two counted blocks per key: node plus key copy), pointer-chasing lookups, and a fixed public hash that hostile keys can pile into one chain. Worst-case behaviour is therefore linear in the chain, and nothing here defends it; a production table would randomise the hash seed or bound the chain, both outside this subject's scope. Iteration order is bucket order by design; stability is the report's problem, solved by sorting there.

## Before moving on
<!-- bite: 0c8f90f2-88bc-4bdd-b57e-ada5a6b15f47 -->

The middle station stands: good lines accumulate by path, growth is predictable to the insert, and the measured rows say what the policy costs on stated workloads.

**Next:** [[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|17 — Capstone 3: The Report, Tests and Benchmark]] — the atomic report, the assert test programme, both build files run for real, and the one measured optimisation pass.

## Related
<!-- bite: a689cd6b-f953-43fc-a778-721301b400d7 -->

- [[languages/04-c/09-structs-unions-and-layout|Structs, Unions and Layout]] — the record this table stores and the padding it pays
- [[languages/04-c/12-modular-c-and-project-structure|Modular C and Project Structure]] — opaque modules and copy-out ownership
- [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|Capstone 1: The logwatch-c Pipeline]] — the parser feeding this table
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 88654a6a-df92-43c1-9b09-443a7741c80b -->

- **Run-verified:** `stats_check.c` compiled with gcc 16.2.1 `-std=c17 -Wall -Wextra -Wpedantic` against the printed `aggtable.c`/`alloc.c` and run: the four rows quoted exactly ($40$ keys to $64$ buckets with $14$ collisions from either start; $200$ to $512$ with $96$; $1024$ to $2048$ with $338$; longest chains $2/2/3$), counters returning to zero after every destroy. The diagram script's hash-growth model re-simulates the same constants and growth rule and asserts those rows before drawing. The report writer, final `main`, tests and benchmark arrive in the next capstone lesson; the extraction verdict over all three lessons is recorded there.
- **Level:** Intermediate → Advanced (capstone part 2 of 3). **Covers:** an independently implemented hash table — stated collision policy, growth arithmetic, copy-out ownership, measured behaviour — assembled from the subject's memory and module lessons. `[reference]` material in the subject's sense; concurrency remains the named gap: the table is single-threaded by design, and no thread-safety is claimed or needed by the sequential fetch.
