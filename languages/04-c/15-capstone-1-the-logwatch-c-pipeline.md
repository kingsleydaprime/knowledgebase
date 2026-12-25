---
id: 6d34a4e8-ec84-4f13-ba52-26ce3fea964c
---

# Capstone 1: The logwatch-c Pipeline

**[[languages/04-c/14-debugging-and-tooling|Lesson 14]] ended by naming each failure's stage; the capstone now assembles the whole subject into one programme you build yourself, starting with its parser.**

## Before you start
<!-- bite: 0ee357ca-70e1-4835-a9c0-db54eaa55674 -->

You need [[languages/04-c/08-memory-management|lesson 08]] to [[languages/04-c/14-debugging-and-tooling|lesson 14]] done: `menu/` building under Make and CMake, the allocation contracts and counting harness from [[languages/04-c/08-memory-management|lesson 08]], the parser's library pieces from [[languages/04-c/10-the-standard-library|lesson 10]], and [[languages/04-c/14-debugging-and-tooling|lesson 14]]'s stage-naming discipline. You should be able to say what `malloc` returns on failure and why a trace belongs on `stderr`. This is the first of three capstone lessons; it builds the front half of the programme and leaves the rest explicitly for the lessons after it.

After this lesson you will be able to:

1. State the exact log-line shape the capstone accepts, and nothing wider.
2. Build the counting allocator that every later allocation in the project goes through.
3. Parse one line into owned fields, rejecting malformed lines without leaking the partial copy.
4. Generate the stub fetch files and say, before running anything, how many good and bad lines they hold.

## What logwatch-c is
<!-- bite: 682f6543-8dff-4ba3-ad91-d780856d007b -->

`logwatch-c` is a small standard-library-only C programme, built beside `menu/` in its own folder, that reads log lines, aggregates them by path, and writes a sorted report. This lesson builds the first two stations of that pipeline: the counting allocator underneath everything, and the parser that turns one text line into owned fields or a clean refusal. The aggregate table, the atomic report, the tests and the benchmark arrive in the two capstone lessons after this one, in that order.

## Think of it like this
<!-- bite: 9b08b750-7487-4b86-928d-cb4c754ff2bb -->

Think of a post room. Letters arrive in trays from the vans outside — here the trays are local stub files this lesson generates, standing in for fetched logs. Someone opens each letter, reads the address fields onto a slip, and throws the slips that make no sense into a counted reject tray instead of guessing. Counting every tray at the end is how you know nothing vanished.

**Where the analogy stops working.** A post room can fetch from real vans in parallel; this programme may not. There is no network code and no threading in the capstone — fetch is sequential over local stub files, and concurrent fetch stays a named gap of the subject, stated wherever the design mentions it.

## Where we stopped
<!-- bite: c157177d-9f56-4f5a-bc5b-b540efe00083 -->

`menu/` is finished and stays finished: Make and CMake build it, `test_stack` passes, and nothing in the capstone edits it. Beside it you now create `logwatch-c/` with the `include/logwatch/` and `src/` folders from [[languages/04-c/12-modular-c-and-project-structure|lesson 12]]'s layout, and this lesson fills four files: the counting allocator pair and the parser pair. A scratch programme, `parse_check.c`, proves the parser; it is an experiment, not a project file.

## Terms used in this lesson
<!-- bite: 56d0768b-4b22-47dc-8ea4-c4a68f6194f0 -->

1. **Common Log Format (CLF)**: The text shape web server logs have used for decades — address, two dashes, a bracketed time, a quoted request, a status and a byte count. A line is `192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "GET /menu HTTP/1.1" 200 1234`. This capstone accepts exactly that shape, stated in the contract below.
2. **Stub**: A local file standing in for data fetched from elsewhere. The lessons generate two stub log files; nothing in the programme touches a network.
3. **Malformed line**: A line that does not match the accepted shape — wrong punctuation, a status outside $100$ to $599$, a negative byte count, a missing field. Malformed lines are counted and skipped, never guessed at.
4. **Counting allocator**: [[languages/04-c/08-memory-management|Lesson 08]]'s harness grown into project code — wrappers around allocation that count live blocks and bytes, so any run can prove "nothing live" by reading two counters.
5. **Owned copy**: A string the parser allocated itself (`malloc` plus `memcpy`) rather than a pointer into the caller's line buffer, so the field survives after the buffer is reused.

## The contract for one line
<!-- bite: a239418b-3c3d-4bb1-a0e2-6afc1b3f6024 -->

The parser accepts one shape and no other: an address token, the fixed text ` - - [`, a non-empty bracketed time up to `]`, a space, a quoted request holding a method token and a path token (an optional protocol token after the path is skipped up to the closing quote), a space, a status from $100$ to $599$, a space, and a byte count that is either a non-negative number or the single `-` meaning $0$. Trailing spaces and the newline are tolerated; anything else after the byte count is malformed.

`logline_parse` returns $0$ on success and the output then owns three strings; $-1$ for a malformed line; $-2$ for an allocation failure. On any failure the output is left zeroed and every partial copy is freed inside the parser — the caller never cleans up after a rejection. The caller owns a successful line and hands it back with `logline_free`.

## The counting allocator: header
<!-- bite: 93b42c02-2b39-44ff-bea4-090bcd218788 -->

Save as `logwatch-c/include/logwatch/alloc.h`. Four functions wrap the allocator, and two readers report the counters. `calloc`'s overflow check and `grow`'s old/new byte accounting are [[languages/04-c/08-memory-management|lesson 08]]'s harness with the size difference made explicit, because a realloc wrapper that does not know the old size cannot keep the byte count honest:

```c
#ifndef LOGWATCH_ALLOC_H
#define LOGWATCH_ALLOC_H

#include <stddef.h>

/* Counting allocation wrappers (lesson 08's harness, grown into the
 * project): every block the capstone takes through these three functions
 * is counted, so a test or a run can prove "nothing live" by reading the
 * counters instead of hoping. Only calls routed through here are counted. */

void *lw_alloc(size_t bytes);
void *lw_calloc(size_t count, size_t each);
void *lw_grow(void *p, size_t old_bytes, size_t new_bytes);
void lw_release(void *p, size_t bytes);

long lw_live_blocks(void);
long long lw_live_bytes(void);

#endif
```

## The counting allocator: code
<!-- bite: 31251dda-779f-48d1-9f96-18f33256ae7d -->

Save as `logwatch-c/src/alloc.c`. `lw_grow` is [[languages/04-c/08-memory-management|lesson 08]]'s temporary-pointer discipline inside the wrapper: on failure `realloc` returns `NULL`, the counters do not move, and the caller's original block is still valid — the wrapper never eats a leak on your behalf:

```c
#include "logwatch/alloc.h"

#include <stdint.h>
#include <stdlib.h>

static long live_blocks;
static long long live_bytes;

void *lw_alloc(size_t bytes) {
    void *p = malloc(bytes ? bytes : 1);
    if (!p) {
        return NULL;
    }
    live_blocks += 1;
    live_bytes += (long long)bytes;
    return p;
}

void *lw_calloc(size_t count, size_t each) {
    if (each != 0 && count > SIZE_MAX / each) {
        return NULL;
    }
    void *p = calloc(count ? count : 1, each ? each : 1);
    if (!p) {
        return NULL;
    }
    live_blocks += 1;
    live_bytes += (long long)(count * each);
    return p;
}

void *lw_grow(void *p, size_t old_bytes, size_t new_bytes) {
    void *tmp = realloc(p, new_bytes ? new_bytes : 1);
    if (!tmp) {
        return NULL;
    }
    if (!p) {
        live_blocks += 1;
    }
    live_bytes += (long long)new_bytes - (long long)old_bytes;
    return tmp;
}

void lw_release(void *p, size_t bytes) {
    if (!p) {
        return;
    }
    live_blocks -= 1;
    live_bytes -= (long long)bytes;
    free(p);
}

long lw_live_blocks(void) {
    return live_blocks;
}

long long lw_live_bytes(void) {
    return live_bytes;
}
```

## The parser: header
<!-- bite: a61b8278-23e6-453c-afe4-a07ad44e048e -->

Save as `logwatch-c/include/logwatch/logline.h`. The struct is the contract from the section above in type form — three owned strings, a status `int`, a byte count `long long` because a log line can claim more bytes than an `int` holds:

```c
#ifndef LOGWATCH_LOGLINE_H
#define LOGWATCH_LOGLINE_H

/* One parsed log line, in the Common Log Format shape this capstone
 * accepts (and nothing wider):
 *
 *   192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "GET /menu HTTP/1.1" 200 1234
 *
 * ip, method and path are owned copies made by the parser; the caller
 * frees them with logline_free. status must be 100..599 and bytes >= 0,
 * or the literal "-" meaning 0 bytes. Anything else is malformed. */

typedef struct {
    char *ip;
    char *method;
    char *path;
    int status;
    long long bytes;
} LogLine;

/* Returns 0 on success (out owns three strings), -1 malformed,
 * -2 allocation failure. On any failure *out is left zeroed. */
int logline_parse(const char *line, LogLine *out);
void logline_free(LogLine *line);

#endif
```

## The parser: code
<!-- bite: c71c3c55-00e8-4029-8b16-ea2b447d9d71 -->

Save as `logwatch-c/src/logline.c`. Read it in the order it runs: copy helper first, token helpers, then the walk through the fixed punctuation. Every number goes through `strtoll` with an end-pointer check and an `errno` range check, so `12x` and overflow-sized numbers are malformed, not truncated silently. Every failure path falls into the two labels at the bottom, which free whatever partial copies exist — that is what "rejected without leaking" means mechanically:

```c
#include "logwatch/logline.h"

#include "logwatch/alloc.h"

#include <errno.h>
#include <limits.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

static char *dup_range(const char *start, size_t len) {
    if (len == SIZE_MAX) {
        return NULL;
    }
    char *copy = lw_alloc(len + 1);
    if (!copy) {
        return NULL;
    }
    memcpy(copy, start, len);
    copy[len] = '\0';
    return copy;
}

/* Parse the token at *cursor up to (not including) one of the delimiters.
 * On success *cursor points at the delimiter and the two out
 * parameters describe the token. Returns 0, or -1 if empty. */
static int take_token(const char **cursor, const char *delims,
                      const char **start_out, size_t *len_out) {
    const char *start = *cursor;
    const char *p = start;
    while (*p != '\0' && strchr(delims, *p) == NULL) {
        p++;
    }
    if (p == start) {
        return -1;
    }
    *start_out = start;
    *len_out = (size_t)(p - start);
    *cursor = p;
    return 0;
}

static int take_long(const char **cursor, const char *delims, long long *value_out) {
    const char *start = *cursor;
    const char *end = NULL;
    errno = 0;
    long long value = strtoll(start, (char **)&end, 10);
    if (errno == ERANGE || end == start) {
        return -1;
    }
    if (*end != '\0' && strchr(delims, *end) == NULL) {
        return -1;
    }
    *value_out = value;
    *cursor = end;
    return 0;
}

int logline_parse(const char *line, LogLine *out) {
    if (!line || !out) {
        return -1;
    }
    *out = (LogLine){NULL, NULL, NULL, 0, 0};
    const char *p = line;
    const char *tok = NULL;
    size_t tok_len = 0;

    /* ip: one token, then the fixed " - - [" that follows it. */
    if (take_token(&p, " ", &tok, &tok_len) != 0) {
        return -1;
    }
    out->ip = dup_range(tok, tok_len);
    if (!out->ip) {
        goto nomem;
    }
    if (strncmp(p, " - - [", 6) != 0) {
        goto malformed;
    }
    p += 6;
    const char *close_bracket = strchr(p, ']');
    if (!close_bracket || close_bracket == p) {
        goto malformed;
    }
    p = close_bracket + 1;
    if (strncmp(p, " \"", 2) != 0) {
        goto malformed;
    }
    p += 2;

    if (take_token(&p, " ", &tok, &tok_len) != 0) {
        goto malformed;
    }
    out->method = dup_range(tok, tok_len);
    if (!out->method) {
        goto nomem;
    }
    if (*p != ' ') {
        goto malformed;
    }
    p += 1;
    if (take_token(&p, " \"", &tok, &tok_len) != 0) {
        goto malformed;
    }
    out->path = dup_range(tok, tok_len);
    if (!out->path) {
        goto nomem;
    }
    /* Skip any protocol token up to the closing quote. */
    const char *close_quote = strchr(p, '"');
    if (!close_quote) {
        goto malformed;
    }
    p = close_quote + 1;
    if (*p != ' ') {
        goto malformed;
    }
    p += 1;
    long long status = 0;
    if (take_long(&p, " ", &status) != 0 || status < 100 || status > 599) {
        goto malformed;
    }
    out->status = (int)status;
    if (*p != ' ') {
        goto malformed;
    }
    p += 1;
    if (*p == '-' && (p[1] == '\n' || p[1] == '\0')) {
        out->bytes = 0;
        p += 1;
    } else {
        long long nbytes = 0;
        if (take_long(&p, " \n", &nbytes) != 0 || nbytes < 0) {
            goto malformed;
        }
        out->bytes = nbytes;
    }
    while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') {
        p++;
    }
    if (*p != '\0') {
        goto malformed;
    }
    return 0;

malformed:
    logline_free(out);
    return -1;
nomem:
    logline_free(out);
    return -2;
}

void logline_free(LogLine *line) {
    if (!line) {
        return;
    }
    if (line->ip) {
        lw_release(line->ip, strlen(line->ip) + 1);
    }
    if (line->method) {
        lw_release(line->method, strlen(line->method) + 1);
    }
    if (line->path) {
        lw_release(line->path, strlen(line->path) + 1);
    }
    *line = (LogLine){NULL, NULL, NULL, 0, 0};
}
```

One helper deserves a prediction before you build it: `take_long` on the token `12x` — `strtoll` happily returns $12$ with its end pointer at the `x`. The delimiter check is what makes that malformed instead of silently accepting a prefix. The same guard is what `strtol` wrappers in [[languages/04-c/10-the-standard-library|lesson 10]] existed to teach.

## Worked example: the parser check programme
<!-- bite: 1a1d327d-e18a-41b5-84c7-07b0aa6f14fd -->

Save as `logwatch-c/parse_check.c` — a scratch programme in the project folder, like [[languages/04-c/14-debugging-and-tooling|lesson 14]]'s scratch copies, not a kept source. It feeds the parser two good lines (one with a real byte count, one with the `-` form) and two bad ones, then reads the counters:

```c
#include "logwatch/alloc.h"
#include "logwatch/logline.h"

#include <stdio.h>

static void show(const char *text) {
    LogLine line;
    int rc = logline_parse(text, &line);
    if (rc != 0) {
        printf("rc=%d (rejected)\n", rc);
        return;
    }
    printf("ip=%s method=%s path=%s status=%d bytes=%lld\n",
           line.ip, line.method, line.path, line.status, line.bytes);
    logline_free(&line);
}

int main(void) {
    show("192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] \"GET /menu HTTP/1.1\" 200 1234\n");
    show("192.0.2.2 - - [10/Oct/2025:13:56:01 +0000] \"POST /orders HTTP/1.1\" 404 -\n");
    show("bad line here\n");
    show("192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] \"GET /menu HTTP/1.1\" 999 10\n");
    if (lw_live_blocks() != 0) {
        printf("leak: %ld blocks live\n", lw_live_blocks());
        return 1;
    }
    printf("live blocks=%ld live bytes=%lld\n", lw_live_blocks(), lw_live_bytes());
    return 0;
}
```

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -Iinclude parse_check.c src/logline.c src/alloc.c -o parse_check && ./parse_check
```

## Worked example: reading the parser check run
<!-- bite: 98cd097f-a09e-4265-805c-18341dc0704b -->

The run, exactly as recorded on the building machine:

```text
ip=192.0.2.1 method=GET path=/menu status=200 bytes=1234
ip=192.0.2.2 method=POST path=/orders status=404 bytes=0
rc=-1 (rejected)
rc=-1 (rejected)
live blocks=0 live bytes=0
```

Trace it line by line. The `-` byte count becomes $0$ (the second line). `bad line here` fails at the fixed ` - - [` check. The $999$ status line is rejected by the $100$–$599$ range after `take_long` succeeded — range checking is the parser's job, not the number reader's. And the last line is the quiet proof: two rejections allocated partial copies on the way in, and the counters still read $0$/$0$, because both failure labels free before returning.

**Done when** your run matches this output line for line and you can point at the two labels that keep the rejections leak-free.

## The stub fetch files
<!-- bite: 3873edfb-3a43-4249-add1-6ad9b74b5882 -->

Generate the two stub logs the whole capstone reads. They are data, written by typed commands in the `logwatch-c/` folder, and they deliberately contain one malformed line (in the first file), one blank line (in the second) and one `-` byte count, so every later stage has something real to count:

```bash
mkdir -p stubs
printf '%s\n' '192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "GET /menu HTTP/1.1" 200 1234' \
  '192.0.2.2 - - [10/Oct/2025:13:55:40 +0000] "GET /orders HTTP/1.1" 200 640' \
  '192.0.2.1 - - [10/Oct/2025:13:56:02 +0000] "GET /menu HTTP/1.1" 500 0' \
  'bad line here' > stubs/fetch1.log
printf '%s\n' '192.0.2.3 - - [10/Oct/2025:14:01:10 +0000] "POST /orders HTTP/1.1" 404 -' \
  '192.0.2.4 - - [10/Oct/2025:14:01:12 +0000] "GET /specials HTTP/1.1" 200 96' \
  '' \
  '192.0.2.1 - - [10/Oct/2025:14:02:00 +0000] "GET /menu HTTP/1.1" 200 100' > stubs/fetch2.log
wc -l stubs/fetch1.log stubs/fetch2.log
```

```text
 4 stubs/fetch1.log
 4 stubs/fetch2.log
 8 total
```

## The stub files: predicting every later total
<!-- bite: fca1256b-9b4c-4b97-89df-1ec3222812c9 -->

Predict before the later lessons run these files: $8$ physical lines, of which $1$ is blank, $1$ is malformed, and $6$ are good lines over $3$ paths. The final programme's own summary will check your prediction at the end of the capstone.

## Seeing the pipeline
<!-- bite: 7c58af4c-012a-49cb-b1e7-4ada4f121302 -->

The five stations of the finished programme, with this lesson's parser in the second position — the picture the remaining capstone lessons fill in one station at a time:

![The logwatch-c capstone pipeline: stub log files are fetched sequentially with no threads and no network, each line is parsed in the common log shape, hits are aggregated by path in a hash table this project implements, the paths are sorted for the report, and the report is written to a temp file then renamed over the destination, the two stub files counting 7 lines with 1 malformed and totalling 6 hits, 2070 bytes and 2 errors over 3 paths](images/c-capstone-pipeline.svg)

## Step 1: build the parser stage
<!-- bite: 13956088-07df-46a3-9174-f7b6e8f123ed -->

Create `logwatch-c/include/logwatch/` and `logwatch-c/src/`, save the four files exactly as printed, then compile and run `parse_check.c` with the command above. Predict the two rejected lines' return codes before running.

**Done when** the output matches the recorded run, the counters end at $0$/$0$, and you can name the single check that rejects the $999$ status.

## Step 2: generate the stubs, predict every later total
<!-- bite: cd0e929f-aeda-444f-afd1-61e6c967f3b6 -->

Run the generation commands, then write down your predictions: good lines, malformed lines, blank lines, and the per-path hit counts (/menu, /orders, /specials) the finished programme must report.

**Done when** `wc -l` shows $4$ and $4$, and your written predictions are on paper before any aggregating code exists — the capstone's last lesson checks them against the real report.

## The C in this lesson
<!-- bite: 17727c6a-5cf1-47a5-b54f-4dba3cde9431 -->

1. **Owned copies, freed on every path**: `dup_range` allocates `len + 1`, copies, terminates; both failure labels call `logline_free`, so a rejection halfway through (after `ip` and `method` exist) still ends at $0$ live blocks.
2. **Numbers checked, not trusted**: `strtoll` plus end-pointer and `errno` checks reject `12x`, empty tokens and out-of-range values; the $100$–$599$ status range and the non-negative byte rule are parser policy applied after parsing.
3. **Counting allocator**: `lw_alloc`/`lw_calloc`/`lw_grow`/`lw_release` keep live blocks and bytes exact for every block routed through them — the evidence instrument for the whole capstone, since no sanitizer or Valgrind runs on this machine.
4. **Stub fetch, sequential**: the generation commands produce inert local files; concurrency and networking are named gaps the capstone defers out loud, not features smuggled in.

## Common pitfalls and traps
<!-- bite: 4b843907-c615-43f9-9a9d-3343dfb3eba5 -->

1. **Pointing into the caller's buffer.** Returning slices of the input line instead of owned copies means the fields change — or dangle — the moment the buffer is reused for the next line. Copies cost bytes and buy a lifetime.
2. **Accepting a numeric prefix.** `strtoll("12x")` returns $12$ happily. Without the end-pointer delimiter check, corrupted fields parse as plausible numbers.
3. **Forgetting the terminator byte.** `dup_range` allocates length plus one; `malloc(strlen(s))` for a copy is the off-by-one from [[languages/04-c/08-memory-management|lesson 08]] wearing a parser's clothes.
4. **Leaking the partial line.** Freeing only on the success path leaves `ip` and `method` copies live for every line that fails late. One cleanup label, reached from every failure, is the shape that cannot forget.
5. **Parsing what you wish were there.** Accepting any status or any bytes value makes the aggregator's error counts meaningless. The contract's ranges are the programme's honesty, written down.

## Check your understanding
<!-- bite: 7b2a88b9-894d-4856-804e-5e056ddfe402 -->

Try each one before you open the answer.

1. <!-- q: mcq id="674450f1" -->
   `logline_parse` returns $-1$ for a line. What does the caller owe the parser for that line afterwards?

   - [ ] Free the three strings it may have filled
   - [x] Nothing — the output is zeroed and partial copies were freed inside
   - [ ] Retry the line with a wider buffer

   <details><summary>Answer</summary>

   Nothing. The contract is zeroed output plus internal cleanup on every failure; the recorded run's counters ending at $0$/$0$ after two rejections prove the partial copies were freed inside.

   </details>

2. <!-- q: exact id="1a11ab85" answer="0" -->
   A good line ends with the byte count written as a single `-`. Type the `bytes` value the parser stores.

   <details><summary>Answer</summary>

   $0$: the `-` form is the contract's spelling of zero bytes, as the second parsed line in the run shows (`status=404 bytes=0`).

   </details>

3. <!-- q: gap id="826ed094" answers="1" -->
   `dup_range` allocates `len + ___` bytes for a token of length `len`, the extra byte holding the terminator.

   <details><summary>Answer</summary>

   $1$: length plus one is the whole discipline — the copy gets its `'\0'` without writing past the block.

   </details>

4. <!-- q: open id="ff16c368" -->
   The $999$-status line is rejected even though `take_long` read the number successfully. Which layer rejected it, and why is that the right layering?

   <details><summary>Answer</summary>

   Model answer: the parser's range policy, applied after `take_long` returns $999$. Number reading answers "is this a number"; the contract answers "is this number a legal status", and keeping the layers separate lets the same reader serve byte counts with a different rule.

   </details>

5. <!-- q: mcq id="952c318b" -->
   How does the capstone's fetch step work in this lesson's design?

   - [ ] Threads pull lines from a socket pool
   - [x] Sequentially, over local stub files the lesson generates
   - [ ] The parser downloads each file it parses

   <details><summary>Answer</summary>

   Sequentially over stub files. Concurrent fetch is the subject's named pthreads gap — a real omission, stated in the design, not a feature quietly absent.

   </details>

6. <!-- q: exact id="f670b507" answer="200" -->
   For the line `192.0.2.9 - - [10/Oct/2025:15:00:00 +0000] "GET /tea HTTP/1.1" 200 55`, type the status the parser stores.

   <details><summary>Answer</summary>

   $200$: the token after the closing quote, range-checked against $100$–$599$ and stored as `int`.

   </details>

## Check your understanding: worked problems
<!-- bite: c15366c1-012a-49cb-b1e7-4ada4f121302 -->

1. <!-- q: exact id="ab8b6820" answer="8" -->
   The path token is `/orders` ($7$ characters). How many bytes does `dup_range` allocate for its owned copy, terminator included? Type the byte count.

   <details><summary>Answer</summary>

   $8$: $7$ characters plus the $1$ terminator byte — the `len + 1` rule applied to a fresh token.

   </details>

2. <!-- q: exact id="b5163d98" answer="100" -->
   A check programme holds a kept $6$-byte block and loses a $100$-byte block (pointer overwritten), then frees the kept block. Type the live bytes the counting allocator then reports.

   <details><summary>Answer</summary>

   $100$: $6 + 100 = 106$ live bytes before the free; freeing the kept block subtracts its $6$, leaving exactly the lost $100$ counted.

   </details>

3. <!-- q: mcq id="119e0591" -->
   Which line is malformed under the contract?

   - [x] `192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "GET /menu HTTP/1.1" 200 12x`
   - [ ] `192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "GET /menu HTTP/1.1" 200 -`
   - [ ] `192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "GET /menu HTTP/1.1" 301 0`

   <details><summary>Answer</summary>

   The first. `take_long` reads $12$ but its end pointer stops at `x`, which is not a legal delimiter — the line is rejected instead of silently accepting the numeric prefix. The `-` byte count and the $301$ status are both inside the contract.

   </details>

4. <!-- q: exact id="d041238c" answer="6" -->
   The two stub files hold $8$ physical lines: $1$ blank and $1$ malformed. Type how many good lines the finished programme will aggregate.

   <details><summary>Answer</summary>

   $6$: $8 - 1 - 1 = 6$ — the prediction Step 2 wrote down, and the total the final report's hit count must match.

   </details>

## Practice — independent task
<!-- bite: a8b05928-8cab-4c50-a68b-2614409720be -->

Extend your own `parse_check.c` (it is yours to break) with three lines of your choosing that the contract should reject — for example a missing closing bracket, a negative byte count spelled with digits, or an empty path. Predict each return code before running, then run.

**Done when** all three predictions match the printed return codes, the counters still end at $0$ blocks and $0$ bytes, and you can name the check that rejected each line.

## Your project so far
<!-- bite: bc675a85-5a98-4f34-8e77-b7306d4127bd -->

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
│   ├── alloc.h               ← lesson 15: counting wrappers lw_alloc/lw_calloc/lw_grow/lw_release
│   └── logline.h             ← lesson 15: LogLine struct and the one accepted line shape
├── src/
│   ├── alloc.c               ← lesson 15: live block/byte counters behind the wrappers
│   └── logline.c             ← lesson 15: parser with owned copies, failure labels free partials
└── stubs/
    ├── fetch1.log            ← lesson 15: generated, 4 lines including 1 malformed
    └── fetch2.log            ← lesson 15: generated, 4 lines including 1 blank
```

`menu/` is untouched by the capstone — it gathers beside it, and every mechanism lesson 15 uses (`malloc` contracts, `strtol` discipline, opaque headers) is one the `menu/` thread already taught. `parse_check.c` sits in the `logwatch-c/` folder as a scratch programme and appears in no tree: experiments are not project files.

## Tradeoffs, limits and extensions
<!-- bite: 096d27b3-dcd7-406e-a917-826cadec375a -->

The parser is deliberately narrow: one line shape, stated ranges, $1024$-byte line handling deferred to the driver in the last capstone lesson. Anything the contract does not name is malformed, which is the honest default for a teaching parser but means real-world log variants (combined format trailing fields, IPv6 addresses with spaces never occurring, HTTP/2 pseudo-headers) are out of scope until the contract is widened on purpose. Fetch is sequential over stub files: concurrent fetching with pthreads, signals, and embedded targets remain the subject's named gaps, and the design says so rather than implying coverage. The counting allocator counts only routed calls, by construction.

## Before moving on
<!-- bite: d4fca9ac-2092-457c-8d5d-f0418ee66220 -->

The front of the pipeline stands: lines become owned fields or counted refusals, the stubs hold six good lines over three paths, and the counters prove nothing leaks through a rejection.

**Next:** [[languages/04-c/16-capstone-2-the-hash-table|16 — Capstone 2: The Hash Table]] — the aggregate structure the parser's output feeds, with its collision policy stated and measured.

## Related
<!-- bite: ed4dfc41-a612-4697-9a25-5d443b367019 -->

- [[languages/04-c/08-memory-management|Memory Management]] — the allocator contracts and harness this lesson productises
- [[languages/04-c/10-the-standard-library|The Standard Library]] — `strtol` discipline and tokenising traps
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]] — naming the stage before reaching for a tool
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 298e2c94-e127-42bd-abd8-962b3c0668ed -->

- **Run-verified:** the complete programme was built for real in scratch before extraction (see [[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|lesson 17]] for the extraction verdict over all three capstone lessons): `parse_check.c` compiled with gcc 16.2.1 `-std=c17 -Wall -Wextra -Wpedantic` and run — two good lines parsed (`bytes=1234`, and the `-` form as $0$), two rejections at return $-1$, counters ending $0$/$0$. The stub generation commands printed here were run as written (`wc -l` $4$ and $4$). The aggregate table, report writer, test programme and benchmark do not exist at this lesson's stage; they are built in the next two capstone lessons, and nothing here claims otherwise.
- **Level:** Intermediate → Advanced (capstone part 1 of 3). **Covers:** the subject's mechanisms gathered into an independent build — allocation contracts, checked number parsing, owned copies, counting-harness leak evidence, and an honestly bounded parser. `[reference]` material in the subject's sense: run-verified as above, with the pthreads/signals/embedded/C23 gaps of the course map still named and still open. Concurrency is deferred by design; the fetch step reads local stub files sequentially.
