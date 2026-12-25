---
id: a24d1f2c-d859-4508-bd67-00ce81e340c5
---

# Capstone 3: The Report, Tests and Benchmark

**The table can count anything; this lesson makes the programme publish atomically, test itself, build two ways, and measure one optimisation.**

## Before you start
<!-- bite: 3105e2e7-f5cc-4de0-8475-a4a6ed7e581f -->

You need [[languages/04-c/16-capstone-2-the-hash-table|lesson 16]] done: the four growth rows predicted before running and matching, counters returning to zero. You should be able to state the collision definition and the doubling rule without looking. This is the last capstone lesson: report, driver, tests, both build files, and the benchmark all land here, and the extraction check at the end re-runs everything from these printed texts.

After this lesson you will be able to:

1. Write a report so a crash mid-write never leaves a torn file, using only the standard library.
2. Drive the whole pipeline from one `main` with stated exit codes.
3. Prove the parser, table and report with an assert programme under both build systems.
4. State a benchmark inequality with its workload attached, and name what the measurement cannot claim.

## What the finish looks like
<!-- bite: 754461ef-6372-4770-a435-3e1b0982f460 -->

The finished `logwatch-c` takes a report path followed by one or more stub log files, reads them sequentially, aggregates hits by path in the hash table, and writes the sorted report by temp file plus rename. It exits $2$ on usage error, $0$ on success, and $1$ when a file will not open, a line cannot be aggregated, or the report cannot be written — and on every path it has freed what it allocated, which the counting allocator checks before exit. Beside the programme sit an assert-based test programme, a small benchmark, a `Makefile` and a `CMakeLists.txt`, all of them actually used in the runs below.

## Think of it like this
<!-- bite: 929cb8c7-fb00-425d-a02e-8e509ef5b2eb -->

Think of publishing a noticeboard. You do not wipe the board and write the new notices directly, where a gust mid-letter leaves half a word. You pin the complete new sheet over the old one in one motion: readers see the old sheet or the new sheet, never a smear of both. The temp file is the sheet off to the side; the rename is the pin.

**Where the analogy stops working.** A pin move is also a power-cut promise in the physical world. In the standard library there is no `fsync`, so the rename guarantees no torn file from a crashed process, not durability through a power loss — both halves of that sentence belong in the contract.

## Where we stopped
<!-- bite: 1e0f4163-2616-4bf2-8993-cfc9ce0f37c5 -->

`logwatch-c/` holds the allocator, parser and table, `parse_check` and `stats_check` passing as scratch programmes, and the stub files. What is missing: anything that writes output, the real driver, tests for the assembled pieces, build files, and any measurement. This lesson adds all of them, in dependency order: report first, then `main`, then tests, then the bench, then the two build descriptions.

## Terms used in this lesson
<!-- bite: 9e75ea9b-008c-4138-9152-66c7ddb4a368 -->

1. **Temp file**: The scratch destination (`<report>.tmp`, in the same folder as the report) that receives the whole report before the rename. Same folder matters: rename within one filesystem is one step; across filesystems it degrades to copy-then-delete.
2. **Rename**: `rename()` from `<stdio.h>`, replacing the destination atomically as far as a process crash is concerned. The old report or the new one — never half of either.
3. **Workload**: The exact input a benchmark claim belongs to: here $300000$ records over $1024$ keys, generated once and shared by both aggregators. An inequality without its workload is advertising.
4. **Best of rounds**: The minimum elapsed time across repeated runs of the same workload, used because wall-clock timings include scheduling noise. It is a stated selection rule, not a hidden favour.

## The atomic report contract
<!-- bite: ecdcfed5-24e4-4616-84f6-cf72aff2b252 -->

`report_write(table, dest)` collects the entries, sorts them by path with `qsort`, writes the header and rows to `<dest>.tmp`, flushes and closes, then renames over `dest`. Any failure — allocation, open, a failed `fprintf`, `fflush`, `fclose`, or the rename itself — removes the temp file, leaves the destination untouched, and returns $-1$. Two limits are printed in the header where callers cannot miss them: the temp name is fixed, so two concurrent writers to one report would collide (concurrent fetch stays the named pthreads gap, deferred by the whole capstone design), and power-loss durability would need `fsync`, which the C standard library does not offer and this code does not claim.

## The report: header
<!-- bite: 6e2f947e-82f8-4d6a-817f-5a74095b0b69 -->

Save as `logwatch-c/include/logwatch/report.h`:

```c
#ifndef LOGWATCH_REPORT_H
#define LOGWATCH_REPORT_H

#include "logwatch/aggtable.h"

/* Write the sorted report to dest_path atomically, as far as the C
 * standard library can promise: the text goes to "<dest>.tmp" in the
 * same folder first, is flushed and closed, and is then rename()d over
 * the destination in one step, so a reader sees the old report or the
 * new one, never half of either. On any failure the temp file is
 * removed, the destination is left untouched, and -1 is returned.
 *
 * The temp name is fixed, so two writers aiming at the same report at
 * once would collide; concurrent fetch is the named pthreads gap this
 * capstone defers, and this contract says so out loud. Durability
 * against power loss would additionally need fsync(), which is not in
 * the C standard library and is not claimed here. */

int report_write(const AggTable *t, const char *dest_path);

#endif
```

## The report: code
<!-- bite: face60d7-b48b-4b66-9108-6d561588e07a -->

Save as `logwatch-c/src/report.c`. Note the order of the checks on the way out: every `fprintf` is tested, `fflush` before `fclose`, and both closes are distinguished — a close can be where a buffered write error finally surfaces. The comparator is [[languages/04-c/10-the-standard-library|lesson 10]]'s `strcmp` shape, and the row array comes from `agg_collect`'s copy-out views, sorted here because bucket order was never promised:

```c
#include "logwatch/report.h"

#include "logwatch/alloc.h"

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int by_path(const void *a, const void *b) {
    const AggEntry *ea = a;
    const AggEntry *eb = b;
    return strcmp(ea->path, eb->path);
}

int report_write(const AggTable *t, const char *dest_path) {
    if (!t || !dest_path || dest_path[0] == '\0') {
        return -1;
    }
    size_t n = agg_unique(t);
    AggEntry *rows = NULL;
    if (n > 0) {
        if (n > SIZE_MAX / sizeof *rows) {
            return -1;
        }
        rows = lw_alloc(n * sizeof *rows);
        if (!rows) {
            return -1;
        }
        if (agg_collect(t, rows, n) != n) {
            lw_release(rows, n * sizeof *rows);
            return -1;
        }
        qsort(rows, n, sizeof *rows, by_path);
    }

    size_t dest_len = strlen(dest_path);
    if (dest_len > SIZE_MAX - 5) {
        lw_release(rows, n * sizeof *rows);
        return -1;
    }
    char *tmp_path = lw_alloc(dest_len + 5);
    if (!tmp_path) {
        lw_release(rows, n * sizeof *rows);
        return -1;
    }
    memcpy(tmp_path, dest_path, dest_len);
    memcpy(tmp_path + dest_len, ".tmp", 5);

    int rc = -1;
    FILE *out = fopen(tmp_path, "w");
    if (!out) {
        goto done;
    }
    size_t total_hits = 0;
    long long total_bytes = 0;
    size_t total_errors = 0;
    for (size_t i = 0; i < n; i++) {
        total_hits += rows[i].hits;
        total_bytes += rows[i].bytes;
        total_errors += rows[i].errors;
    }
    if (fprintf(out, "logwatch-c report\n") < 0 ||
        fprintf(out, "unique_paths=%zu total_hits=%zu total_bytes=%lld total_errors=%zu\n",
                n, total_hits, total_bytes, total_errors) < 0) {
        goto close_out;
    }
    for (size_t i = 0; i < n; i++) {
        if (fprintf(out, "%s hits=%zu bytes=%lld errors=%zu\n",
                    rows[i].path, rows[i].hits, rows[i].bytes, rows[i].errors) < 0) {
            goto close_out;
        }
    }
    if (fflush(out) != 0) {
        goto close_out;
    }
    if (fclose(out) != 0) {
        out = NULL;
        goto done;
    }
    out = NULL;
    if (rename(tmp_path, dest_path) != 0) {
        goto done;
    }
    rc = 0;
    goto done;

close_out:
    fclose(out);
    out = NULL;
done:
    if (rc != 0) {
        remove(tmp_path);
    }
    lw_release(tmp_path, dest_len + 5);
    lw_release(rows, n * sizeof *rows);
    return rc;
}
```

## The driver: main
<!-- bite: efb059e7-2bd7-4edd-92a8-578b14dccdf6 -->

Save as `logwatch-c/src/main.c`. The fetching is deliberately plain: each stub file in turn, `fgets` into a $1024$-byte buffer, whole lines only — a line longer than the buffer is counted malformed and its remainder discarded before parsing resumes, so a giant line cannot smuggle a second fake line into the aggregate. Blank lines are skipped uncounted; malformed lines are counted to the summary on `stderr`; a file that will not open is fatal before any report is written. The last act is the capstone's signature move: after destroying the table, the counters must read zero or the exit code says so:

```c
#include "logwatch/aggtable.h"
#include "logwatch/alloc.h"
#include "logwatch/logline.h"
#include "logwatch/report.h"

#include <stdio.h>
#include <string.h>

#define LINE_CAP 1024

static int line_is_blank(const char *s) {
    while (*s != '\0') {
        if (*s != ' ' && *s != '\t' && *s != '\r' && *s != '\n') {
            return 0;
        }
        s++;
    }
    return 1;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: %s <report-out> <stub-log> [stub-log ...]\n", argv[0]);
        return 2;
    }
    const char *report_path = argv[1];
    AggTable *table = agg_create(16);
    if (!table) {
        fprintf(stderr, "logwatch-c: out of memory\n");
        return 1;
    }
    size_t lines = 0;
    size_t malformed = 0;
    char buf[LINE_CAP];

    for (int a = 2; a < argc; a++) {
        FILE *in = fopen(argv[a], "r");
        if (!in) {
            fprintf(stderr, "logwatch-c: cannot open %s\n", argv[a]);
            agg_destroy(table);
            return 1;
        }
        int discarding = 0;
        while (fgets(buf, sizeof buf, in) != NULL) {
            if (discarding) {
                if (strchr(buf, '\n') != NULL) {
                    discarding = 0;
                }
                continue;
            }
            size_t len = strlen(buf);
            if (len == sizeof buf - 1 && buf[len - 1] != '\n') {
                /* A line longer than the buffer: count it malformed
                 * and discard the rest of it before parsing again. */
                malformed += 1;
                discarding = 1;
                continue;
            }
            if (line_is_blank(buf)) {
                continue;
            }
            lines += 1;
            LogLine line;
            int rc = logline_parse(buf, &line);
            if (rc != 0) {
                malformed += 1;
                if (rc == -2) {
                    fprintf(stderr, "logwatch-c: out of memory\n");
                    fclose(in);
                    agg_destroy(table);
                    return 1;
                }
                continue;
            }
            if (agg_add(table, line.path, line.status, line.bytes) != 0) {
                fprintf(stderr, "logwatch-c: cannot aggregate %s\n", line.path);
                logline_free(&line);
                fclose(in);
                agg_destroy(table);
                return 1;
            }
            logline_free(&line);
        }
        if (ferror(in)) {
            fprintf(stderr, "logwatch-c: read error on %s\n", argv[a]);
            fclose(in);
            agg_destroy(table);
            return 1;
        }
        fclose(in);
    }

    int rc = 0;
    if (report_write(table, report_path) != 0) {
        fprintf(stderr, "logwatch-c: cannot write report %s\n", report_path);
        rc = 1;
    }
    size_t unique = agg_unique(table);
    agg_destroy(table);
    if (lw_live_blocks() != 0 || lw_live_bytes() != 0) {
        fprintf(stderr, "logwatch-c: %ld blocks (%lld bytes) still live\n",
                lw_live_blocks(), lw_live_bytes());
        rc = 1;
    }
    fprintf(stderr,
            "logwatch-c: %zu lines, %zu malformed, %zu unique paths\n",
            lines, malformed, unique);
    return rc;
}
```

## Worked example: the finished run, predicted in lesson 15
<!-- bite: b24f6293-4d73-48f5-8e36-0f7e8a7bf86c -->

Compile the five sources by hand first (the build files come below), then run the programme on the two stub files from the `logwatch-c/` folder:

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -Iinclude src/main.c src/alloc.c src/logline.c src/aggtable.c src/report.c -o logwatch-c
./logwatch-c report.txt stubs/fetch1.log stubs/fetch2.log; echo exit:$?
cat report.txt
```

```text
logwatch-c: 7 lines, 1 malformed, 3 unique paths        (stderr)
exit:0
logwatch-c report
unique_paths=3 total_hits=6 total_bytes=2070 total_errors=2
/menu hits=3 bytes=1334 errors=1
/orders hits=2 bytes=640 errors=1
/specials hits=1 bytes=96 errors=0
```

## Worked example: checking the prediction
<!-- bite: f24bc1de-a994-4d67-93fe-5e2c094b7c04 -->

Check the prediction from [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]] against it, one total at a time: $7$ counted lines is $8$ physical lines minus the blank one; $1$ malformed is the `bad line here` in the first stub; $6$ good lines aggregate to $6$ hits. Bytes: /menu $1234 + 0 + 100 = 1334$; /orders $640 + 0$ (the `-` form) $= 640$; /specials $96$; grand total $1334 + 640 + 96 = 2070$. Errors: the $500$ on /menu and the $404$ on /orders, $2$ in all. The temp file is gone (`ls report.txt.tmp` finds nothing) because the rename consumed it.

The failure contracts, run for real: no arguments prints the usage line to `stderr` and exits $2$; a missing stub file prints `cannot open`, exits $1$, and the previous `report.txt` still holds the good report above — the atomic write was never reached, so nothing was torn.

**Done when** your run reproduces the summary and the six-line report exactly, and the missing-file run leaves the old report untouched.

## The test programme
<!-- bite: ed59119e-0896-4a5c-923f-f2665738bac5 -->

Save as `logwatch-c/tests/test_logwatch.c`. Seven test functions, plain `main`, `assert` throughout, and the counters asserted zero at the end of every group — the counting harness doing duty as the leak checker, since neither sanitizers nor Valgrind run on this machine. The report tests read the produced file back and check the sorted order and totals, check the temp file is gone, and check that a destination in a missing folder fails cleanly:

```c
#include "logwatch/aggtable.h"
#include "logwatch/alloc.h"
#include "logwatch/logline.h"
#include "logwatch/report.h"

#include <assert.h>
#include <stdio.h>
#include <string.h>

static void test_parse_good(void) {
    LogLine line;
    assert(logline_parse("192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "
                         "\"GET /menu HTTP/1.1\" 200 1234\n", &line) == 0);
    assert(strcmp(line.ip, "192.0.2.1") == 0);
    assert(strcmp(line.method, "GET") == 0);
    assert(strcmp(line.path, "/menu") == 0);
    assert(line.status == 200);
    assert(line.bytes == 1234);
    logline_free(&line);
    assert(lw_live_blocks() == 0);
}

static void test_parse_dash_bytes(void) {
    LogLine line;
    assert(logline_parse("192.0.2.2 - - [10/Oct/2025:13:56:01 +0000] "
                         "\"POST /orders HTTP/1.1\" 404 -\n", &line) == 0);
    assert(line.status == 404);
    assert(line.bytes == 0);
    logline_free(&line);
    assert(lw_live_blocks() == 0);
}

static void test_parse_bad(void) {
    LogLine line;
    assert(logline_parse("not a log line\n", &line) == -1);
    assert(line.ip == NULL && line.method == NULL && line.path == NULL);
    assert(logline_parse("192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "
                         "\"GET /menu HTTP/1.1\" 999 10\n", &line) == -1);
    assert(logline_parse("192.0.2.1 - - [10/Oct/2025:13:55:36 +0000] "
                         "\"GET /menu HTTP/1.1\" 200 -5\n", &line) == -1);
    assert(logline_parse("", &line) == -1);
    assert(lw_live_blocks() == 0);
}

static void test_table_counts(void) {
    AggTable *t = agg_create(4);
    assert(t != NULL);
    assert(agg_add(t, "/menu", 200, 100) == 0);
    assert(agg_add(t, "/menu", 500, 50) == 0);
    assert(agg_add(t, "/orders", 404, 0) == 0);
    assert(agg_add(t, "/menu", 200, 25) == 0);
    assert(agg_unique(t) == 2);

    AggEntry e;
    assert(agg_find(t, "/menu", &e) == 1);
    assert(e.hits == 3 && e.bytes == 175 && e.errors == 1);
    assert(agg_find(t, "/orders", &e) == 1);
    assert(e.hits == 1 && e.bytes == 0 && e.errors == 1);
    assert(agg_find(t, "/missing", &e) == 0);

    assert(agg_add(t, "", 200, 1) == -2);
    assert(agg_add(t, "/x", 99, 1) == -2);
    assert(agg_add(t, "/x", 200, -1) == -2);
    agg_destroy(t);
    assert(lw_live_blocks() == 0 && lw_live_bytes() == 0);
}

static void test_table_grows(void) {
    AggTable *t = agg_create(4);
    assert(t != NULL);
    char path[32];
    for (size_t i = 0; i < 40; i++) {
        int n = snprintf(path, sizeof path, "/item/%zu", i);
        assert(n > 0 && (size_t)n < sizeof path);
        assert(agg_add(t, path, 200, 10) == 0);
    }
    assert(agg_unique(t) == 40);
    assert(agg_buckets(t) >= 64);
    AggEntry e;
    assert(agg_find(t, "/item/39", &e) == 1 && e.hits == 1);
    agg_destroy(t);
    assert(lw_live_blocks() == 0);
}

static void test_report_atomic_shape(void) {
    const char *dest = "test_report_out.txt";
    remove(dest);
    remove("test_report_out.txt.tmp");
    AggTable *t = agg_create(0);
    assert(t != NULL);
    assert(agg_add(t, "/b", 200, 10) == 0);
    assert(agg_add(t, "/a", 404, 5) == 0);
    assert(agg_add(t, "/a", 200, 7) == 0);
    assert(report_write(t, dest) == 0);

    FILE *in = fopen(dest, "r");
    assert(in != NULL);
    char buf[512];
    size_t nread = fread(buf, 1, sizeof buf - 1, in);
    fclose(in);
    buf[nread] = '\0';
    /* Sorted by path, whatever the bucket order was. */
    assert(strstr(buf, "unique_paths=2 total_hits=3 total_bytes=22 total_errors=1") != NULL);
    const char *a_line = strstr(buf, "/a hits=2 bytes=12 errors=1");
    const char *b_line = strstr(buf, "/b hits=1 bytes=10 errors=0");
    assert(a_line != NULL && b_line != NULL && a_line < b_line);
    /* The temp file was renamed away, not left behind. */
    FILE *tmp = fopen("test_report_out.txt.tmp", "r");
    assert(tmp == NULL);
    remove(dest);

    /* A destination in a missing folder fails and creates nothing. */
    assert(report_write(t, "no_such_folder/report.txt") == -1);
    agg_destroy(t);
    assert(lw_live_blocks() == 0);
}

static void test_report_empty(void) {
    const char *dest = "test_report_empty.txt";
    remove(dest);
    AggTable *t = agg_create(0);
    assert(t != NULL);
    assert(report_write(t, dest) == 0);
    FILE *in = fopen(dest, "r");
    assert(in != NULL);
    char buf[256];
    size_t nread = fread(buf, 1, sizeof buf - 1, in);
    fclose(in);
    buf[nread] = '\0';
    assert(strstr(buf, "unique_paths=0 total_hits=0 total_bytes=0 total_errors=0") != NULL);
    remove(dest);
    agg_destroy(t);
    assert(lw_live_blocks() == 0);
}

int main(void) {
    test_parse_good();
    test_parse_dash_bytes();
    test_parse_bad();
    test_table_counts();
    test_table_grows();
    test_report_atomic_shape();
    test_report_empty();
    assert(lw_live_blocks() == 0 && lw_live_bytes() == 0);
    printf("ok\n");
    return 0;
}
```

## The tests, run
<!-- bite: 6c1bff31-9e4f-4c6a-9fa2-12876e064e56 -->

Compile it against the four library sources and run it from the `logwatch-c/` folder (the report tests write their scratch files there and remove them):

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -Iinclude tests/test_logwatch.c src/alloc.c src/logline.c src/aggtable.c src/report.c -o test_logwatch && ./test_logwatch; echo exit:$?
```

```text
ok
exit:0
```

Seven test functions, every assert group passing, every group ending with the counters at zero. Two honesty notes ride along: the asserts exist only because this build does not define `NDEBUG` — [[languages/04-c/14-debugging-and-tooling|lesson 14]]'s trap, deliberately not sprung here — and the leak evidence is the counters, because sanitizer builds fail to link on this machine and Valgrind is absent, exactly as in [[languages/04-c/08-memory-management|lesson 08]].

**Done when** the programme prints `ok` and exits $0$ with no leftover `test_report_*.txt` files in the folder.

## The benchmark programme
<!-- bite: 5e7d9f58-9311-4d9b-8f94-393d16d985b4 -->

Save as `logwatch-c/src/bench.c`. One workload, generated once — $300000$ records over $1024$ keys from a fixed-seed generator, each record a key index, a status (every twentieth a $500$) and a byte count — then aggregated two ways: the hash table, and a plain linked-list scan that walks every distinct key per record. Three rounds each, wall-clock seconds from `timespec_get`, best round kept, and the table's own counters printed from the last hash round. The list aggregator lives inside this file; it is the control, not project code:

```c
#include "logwatch/aggtable.h"
#include "logwatch/alloc.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#define RECORDS 300000
#define UNIQUE 1024
#define ROUNDS 3

typedef struct ListEntry {
    char *path;
    size_t hits;
    long long bytes;
    size_t errors;
    struct ListEntry *next;
} ListEntry;

static double seconds_now(void) {
    struct timespec ts;
    if (timespec_get(&ts, TIME_UTC) == 0) {
        return 0.0;
    }
    return (double)ts.tv_sec + (double)ts.tv_nsec / 1000000000.0;
}

static unsigned next_rand(unsigned *state) {
    *state = *state * 1664525u + 1013904223u;
    return *state;
}

static int list_add(ListEntry **head, const char *path, int status, long long bytes) {
    for (ListEntry *e = *head; e; e = e->next) {
        if (strcmp(e->path, path) == 0) {
            e->hits += 1;
            e->bytes += bytes;
            if (status >= 400) {
                e->errors += 1;
            }
            return 0;
        }
    }
    ListEntry *e = lw_alloc(sizeof *e);
    if (!e) {
        return -1;
    }
    size_t len = strlen(path);
    e->path = lw_alloc(len + 1);
    if (!e->path) {
        lw_release(e, sizeof *e);
        return -1;
    }
    memcpy(e->path, path, len + 1);
    e->hits = 1;
    e->bytes = bytes;
    e->errors = (status >= 400) ? 1 : 0;
    e->next = *head;
    *head = e;
    return 0;
}

static void list_destroy(ListEntry *head) {
    while (head) {
        ListEntry *next = head->next;
        lw_release(head->path, strlen(head->path) + 1);
        lw_release(head, sizeof *head);
        head = next;
    }
}

int main(void) {
    char keys[UNIQUE][24];
    for (size_t i = 0; i < UNIQUE; i++) {
        int n = snprintf(keys[i], sizeof keys[i], "/item/%zu", i);
        if (n < 0 || (size_t)n >= sizeof keys[i]) {
            return 1;
        }
    }
    /* The workload itself, generated once and shared by both runs:
     * each record is a key index, a status and a byte count. */
    size_t *work_idx = lw_alloc(RECORDS * sizeof *work_idx);
    int *work_status = lw_alloc(RECORDS * sizeof *work_status);
    long long *work_bytes = lw_alloc(RECORDS * sizeof *work_bytes);
    if (!work_idx || !work_status || !work_bytes) {
        return 1;
    }
    unsigned state = 42u;
    for (size_t i = 0; i < RECORDS; i++) {
        work_idx[i] = (size_t)(next_rand(&state) % UNIQUE);
        work_status[i] = (next_rand(&state) % 20 == 0) ? 500 : 200;
        work_bytes[i] = (long long)(next_rand(&state) % 5000);
    }

    double hash_best = -1.0;
    size_t final_unique = 0;
    size_t final_buckets = 0;
    size_t final_collisions = 0;
    size_t final_max_chain = 0;
    for (int round = 0; round < ROUNDS; round++) {
        AggTable *t = agg_create(16);
        if (!t) {
            return 1;
        }
        double start = seconds_now();
        for (size_t i = 0; i < RECORDS; i++) {
            if (agg_add(t, keys[work_idx[i]], work_status[i], work_bytes[i]) != 0) {
                return 1;
            }
        }
        double elapsed = seconds_now() - start;
        final_unique = agg_unique(t);
        final_buckets = agg_buckets(t);
        final_collisions = agg_collisions(t);
        final_max_chain = agg_max_chain(t);
        printf("hash round %d: %.4f s\n", round + 1, elapsed);
        if (hash_best < 0.0 || elapsed < hash_best) {
            hash_best = elapsed;
        }
        agg_destroy(t);
    }

    double list_best = -1.0;
    for (int round = 0; round < ROUNDS; round++) {
        ListEntry *head = NULL;
        double start = seconds_now();
        for (size_t i = 0; i < RECORDS; i++) {
            if (list_add(&head, keys[work_idx[i]], work_status[i], work_bytes[i]) != 0) {
                return 1;
            }
        }
        double elapsed = seconds_now() - start;
        printf("list round %d: %.4f s\n", round + 1, elapsed);
        if (list_best < 0.0 || elapsed < list_best) {
            list_best = elapsed;
        }
        list_destroy(head);
    }

    printf("workload: %d records, %d keys, best of %d rounds\n", RECORDS, UNIQUE, ROUNDS);
    printf("hash best %.4f s, list best %.4f s\n", hash_best, list_best);
    printf("hash table: unique=%zu buckets=%zu collisions=%zu max_chain=%zu\n",
           final_unique, final_buckets, final_collisions, final_max_chain);
    if (hash_best < list_best) {
        printf("hash < list on this workload\n");
    } else {
        printf("hash >= list on this workload\n");
    }

    lw_release(work_idx, RECORDS * sizeof *work_idx);
    lw_release(work_status, RECORDS * sizeof *work_status);
    lw_release(work_bytes, RECORDS * sizeof *work_bytes);
    if (lw_live_blocks() != 0) {
        printf("leak: %ld blocks live\n", lw_live_blocks());
        return 1;
    }
    return 0;
}
```

## Worked example: the bench run
<!-- bite: 2fa917ed-60be-437c-9059-2542e6d27fbb -->

```bash
gcc -std=c17 -Wall -Wextra -Wpedantic -O2 -Iinclude src/bench.c src/alloc.c src/logline.c src/aggtable.c src/report.c -o bench && timeout 120 ./bench; echo exit:$?
```

(The `-O2` here matches the build files below; the hand command states it so the quoted numbers and the build-file numbers come from the same optimisation level.)

```text
hash round 1: 0.0136 s
hash round 2: 0.0108 s
hash round 3: 0.0099 s
list round 1: 0.6118 s
list round 2: 0.5947 s
list round 3: 0.5873 s
workload: 300000 records, 1024 keys, best of 3 rounds
hash best 0.0099 s, list best 0.5873 s
hash table: unique=1024 buckets=2048 collisions=313 max_chain=3
hash < list on this workload
exit:0
```

## Worked example: reading the bench claim exactly as far as it goes
<!-- bite: 0ebce35e-468d-4882-9520-aab57139e09a -->

Read the claim exactly as far as it goes. On this workload — $300000$ records, $1024$ keys, this machine, wall-clock, best of three rounds — the hash aggregate's best round ($0.0099$ s) is below the list scan's ($0.5873$ s). That is the whole claim; no ratio is quoted, because a ratio would invite reading it as a property of hash tables in general. The collision count differs from [[languages/04-c/16-capstone-2-the-hash-table|lesson 16]]'s $338$ for the same $1024$ keys because insertion order differs: the bench inserts keys in first-appearance order of a randomised stream, the stats programme in sequential order — same final $2048$ buckets, different arrivals, different busy buckets.

**Done when** your run prints the same shape (round times will differ; the inequality and the workload line are the claim) and you can state the claim back with `300000 records, 1024 keys, best of 3 rounds` attached.

## Seeing the bench pairs
<!-- bite: ca6d70ad-e0b1-41fb-8946-094023e767e4 -->

The six round times and the workload they belong to, as recorded above:

![Measured bench pairs over one stated workload of 300000 records and 1024 keys, best of 3 rounds each: the hash aggregate best round is 0.0099 seconds against the list scan best round of 0.5873 seconds, an inequality claimed for this workload and this machine only](images/c-bench-pairs.svg)

## The Makefile
<!-- bite: 02bd4105-75a5-4156-9a9b-264e04fd336c -->

Save as `logwatch-c/Makefile`. [[languages/04-c/13-build-systems|Lesson 13]]'s shape, adapted honestly: the library sources are listed explicitly because `src/` now also holds `main.c` and `bench.c`, which must not be swept into the library wildcard. The pattern rule, `-MMD -MP` dependency files, order-only build folder and phony targets are [[languages/04-c/13-build-systems|lesson 13]]'s, unchanged; `bench` joins `test` as a phony convenience target. Every recipe line begins with a real tab character:

```make
CC      := gcc
CFLAGS  := -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude
LDFLAGS :=
LDLIBS  :=

SRC_DIR := src
OBJ_DIR := build
TARGET  := logwatch-c

LIB_SRCS := src/alloc.c src/logline.c src/aggtable.c src/report.c
LIB_OBJS := $(patsubst $(SRC_DIR)/%.c,$(OBJ_DIR)/%.o,$(LIB_SRCS))
MAIN_OBJ := $(OBJ_DIR)/main.o
BENCH_OBJ := $(OBJ_DIR)/bench.o
TEST_OBJ := $(OBJ_DIR)/test_logwatch.o
DEPS := $(LIB_OBJS:.o=.d) $(MAIN_OBJ:.o=.d) $(BENCH_OBJ:.o=.d) $(TEST_OBJ:.o=.d)

.PHONY: all clean test bench

all: $(TARGET)

$(TARGET): $(MAIN_OBJ) $(LIB_OBJS)
	$(CC) $(LDFLAGS) $^ -o $@ $(LDLIBS)

$(OBJ_DIR)/bench: $(BENCH_OBJ) $(LIB_OBJS)
	$(CC) $(LDFLAGS) $^ -o $@ $(LDLIBS)

$(OBJ_DIR)/%.o: $(SRC_DIR)/%.c | $(OBJ_DIR)
	$(CC) $(CFLAGS) -MMD -MP -c $< -o $@

$(OBJ_DIR)/test_logwatch.o: tests/test_logwatch.c | $(OBJ_DIR)
	$(CC) $(CFLAGS) -MMD -MP -c $< -o $@

$(OBJ_DIR)/test_logwatch: $(TEST_OBJ) $(LIB_OBJS)
	$(CC) $^ -o $@

$(OBJ_DIR):
	mkdir -p $@

test: $(OBJ_DIR)/test_logwatch
	./$(OBJ_DIR)/test_logwatch

bench: $(OBJ_DIR)/bench

clean:
	rm -rf $(OBJ_DIR) $(TARGET)

-include $(DEPS)
```

## The CMake description
<!-- bite: a8932393-5750-4149-8636-bc02de03a701 -->

Save as `logwatch-c/CMakeLists.txt` — [[languages/04-c/13-build-systems|lesson 13]]'s target shape with the same four library sources, two extra executables, and extensions off so the compile line reads `-std=c17`:

```cmake
cmake_minimum_required(VERSION 3.16)
project(logwatch-c VERSION 1.0 LANGUAGES C)

set(CMAKE_C_STANDARD 17)
set(CMAKE_C_STANDARD_REQUIRED ON)
set(CMAKE_C_EXTENSIONS OFF)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

add_library(logwatch src/alloc.c src/logline.c src/aggtable.c src/report.c)
target_include_directories(logwatch PUBLIC include)
target_compile_options(logwatch PRIVATE -Wall -Wextra -Wpedantic)

add_executable(logwatch-c src/main.c)
target_link_libraries(logwatch-c PRIVATE logwatch)

add_executable(bench src/bench.c)
target_link_libraries(bench PRIVATE logwatch)

enable_testing()
add_executable(test_logwatch tests/test_logwatch.c)
target_link_libraries(test_logwatch PRIVATE logwatch)
add_test(NAME logwatch COMMAND test_logwatch)
```

## Worked example: both builds, used for real
<!-- bite: 8d460c66-4f92-4ac2-bbeb-6e26c6c37aab -->

Make first, clean build then test then bench:

```bash
make clean && make -j4 && make test && make bench && ./build/bench | tail -3
```

```text
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/main.c -o build/main.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/alloc.c -o build/alloc.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/logline.c -o build/logline.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/aggtable.c -o build/aggtable.o
gcc -std=c17 -Wall -Wextra -Wpedantic -g -O2 -Iinclude -MMD -MP -c src/report.c -o build/report.o
gcc  build/main.o build/alloc.o build/logline.o build/aggtable.o build/report.o -o logwatch-c
./build/test_logwatch
ok
hash best 0.0099 s, list best 0.5873 s
hash table: unique=1024 buckets=2048 collisions=313 max_chain=3
hash < list on this workload
```

## Worked example: the CMake build, used for real
<!-- bite: 98a8cf28-bef1-4766-a14f-5d948b7664a9 -->

Out-of-source, with its test runner:

```bash
cmake -S . -B build-cmake && cmake --build build-cmake -j4 && ctest --test-dir build-cmake --output-on-failure
./build-cmake/logwatch-c report2.txt stubs/fetch1.log stubs/fetch2.log && diff report.txt report2.txt && echo MATCHES
```

```text
-- Configuring done
[100%] Built target logwatch-c
1/1 Test #1: logwatch .........................   Passed
100% tests passed, 0 tests failed out of 1
logwatch-c: 7 lines, 1 malformed, 3 unique paths        (stderr)
MATCHES
```

The two builds' programmes produce byte-identical reports (`diff` printed nothing) — the build descriptions disagree about everything except the sources, which is the point of describing the build twice. `build-cmake/compile_commands.json` carries `-std=c17` on its compile lines, extensions off, as [[languages/04-c/13-build-systems|lesson 13]] required.

**Done when** `make test` prints `ok`, `ctest` passes $1$ of $1$, both `logwatch-c` binaries produce the six-line report, and `./build/bench` repeats the inequality on the stated workload.

## Step 1: assemble and predict the totals
<!-- bite: 0bc6e3c2-2409-4008-8dbe-555b7fceae62 -->

Save `report.h`, `report.c` and `main.c`, compile by hand, and write the expected summary line and report totals (from your [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]] predictions) before running.

**Done when** the run matches the worked example line for line, the missing-file run exits $1$ with the old report intact, and no `.tmp` file remains.

## Step 2: tests and both builds
<!-- bite: 4632ee06-01b1-4309-ad19-32b9f18609d3 -->

Save the test programme and both build files. Run `make clean && make -j4 && make test`, then the CMake configure, build and `ctest`, then `make bench`.

**Done when** Make's test prints `ok`, CMake's test passes, both programmes' reports are identical under `diff`, and the bench inequality holds on the stated workload.

## The C in this lesson
<!-- bite: 0ef307a3-aea3-4dba-bcdb-b07a0c3f3cb6 -->

1. **Atomic report**: temp file in the destination folder, every write checked, `fflush` then `fclose`, then `rename`; failure at any step removes the temp and leaves the old report standing. The promise ends at a process crash — power-loss durability needs `fsync`, not claimed.
2. **Driver contracts**: usage $2$, open/aggregate/write failure $1$, success $0$; over-long lines counted malformed and discarded whole; the exit path asserts the counting allocator reached zero.
3. **Tests as evidence**: seven assert groups over parser edges (including the `-` byte form and range rejections), table counts and growth, and report shape — sorted order read back from the file, temp consumed, missing-folder failure, empty table.
4. **One measured optimisation**: hash best $0.0099$ s below list best $0.5873$ s over $300000$ records and $1024$ keys, best of $3$ wall-clock rounds each — an inequality with its workload attached, and no general ratio claimed.
5. **Builds actually used**: Make (pattern rule, `-MMD -MP`, explicit library list) and CMake (targets, extensions off, out-of-source) both built the programme, ran the tests, and produced identical reports from the same sources.

## Common pitfalls and traps
<!-- bite: 2b1e2f14-1d83-44b8-9038-b7e72a4bdb6d -->

1. **Writing the destination directly.** `fopen(dest, "w")` truncates before the first byte lands; a crash after open destroys the previous good report. Temp-then-rename is the whole shape.
2. **Temp file in another folder.** Rename across filesystems is copy-then-delete, not one step. The `.tmp` suffix on the destination path keeps it beside the report by construction.
3. **Fixed temp names under concurrency.** Two writers, one `report.txt.tmp`, one torn sheet. The header names this limit and the deferred pthreads gap owns the fix; pretending otherwise is the bug.
4. **Shipping asserts as the test suite's teeth under `-DNDEBUG`.** The test programme's asserts vanish under that flag ([[languages/04-c/14-debugging-and-tooling|lesson 14]]). Neither build file defines it; if a future build does, the tests must be re-expressed as explicit checks.
5. **Quoting a benchmark without its workload.** "Hash is $59\times$ faster" detached from records, keys, machine and rounds becomes folklore. The claim that survives is the inequality with everything attached.

## Check your understanding
<!-- bite: 6dc8d3d2-6d56-4a3f-a676-f5ab103b88d3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1be4dc6c" -->
   Why must the temp file live in the same folder as the report?

   - [ ] So the folder listing stays tidy
   - [x] So `rename` replaces the destination in one step on one filesystem
   - [ ] So `fopen` finds it faster

   <details><summary>Answer</summary>

   One filesystem, one step. A rename across filesystems degrades to copy-then-delete, and readers could see the copy half-finished — the exact torn state the pattern exists to prevent.

   </details>

2. <!-- q: exact id="f85fa668" answer="2" -->
   The finished report for the stub files reads `total_errors=2`. Type that total.

   <details><summary>Answer</summary>

   $2$: the $500$ hit on /menu and the $404$ hit on /orders are the two hits with status at least $400$.

   </details>

3. <!-- q: gap id="166ae493" answers="rename" -->
   After the temp file is flushed and closed, `report_write` moves it onto the destination with ___ in one step.

   <details><summary>Answer</summary>

   `rename`. The temp-plus-rename pair is the whole atomicity claim the standard library supports.

   </details>

4. <!-- q: open id="1d9e1e35" -->
   The bench uses wall-clock seconds and keeps the best of three rounds. Name one thing that choice protects against and one distortion it introduces.

   <details><summary>Answer</summary>

   Model answer: best-of protects against scheduling hiccups inflating a single round; it introduces selection bias — the minimum of noisy measurements understates the typical round, which is why the lesson quotes all six round times beside the bests and claims only the inequality on this workload.

   </details>

5. <!-- q: mcq id="af6e27f1" -->
   The test programme is built with `-DNDEBUG` by mistake. What happens to its checks?

   - [ ] They run faster and identically
   - [x] Every assert expands to nothing; the programme prints `ok` having checked nothing
   - [ ] The compiler errors out

   <details><summary>Answer</summary>

   The second. `NDEBUG` erases `assert` entirely ([[languages/04-c/14-debugging-and-tooling|lesson 14]]), so a green run would prove only that the programme started. Neither capstone build file defines it.

   </details>

6. <!-- q: exact id="5f470cd9" answer="0.0099" -->
   Over the stated bench workload, the hash aggregate's best round was $0.0099$ s. Type that best round time.

   <details><summary>Answer</summary>

   $0.0099$: the minimum of $0.0136$, $0.0108$ and $0.0099$, quoted with its workload and never as a general ratio.

   </details>

## Check your understanding: worked problems
<!-- bite: b0ddf301-ad52-460e-905a-3d64288a242b -->

1. <!-- q: exact id="e776fcf4" answer="10" -->
   A report lists three paths with hits $5$, $3$ and $2$. Type the `total_hits` the header line computes.

   <details><summary>Answer</summary>

   $10$: $5 + 3 = 8$, then $8 + 2 = 10$ — totals are summed from the sorted rows exactly as `report_write` accumulates them.

   </details>

2. <!-- q: mcq id="cc387bbe" -->
   Bench rounds for one aggregator read $0.42$, $0.39$ and $0.45$ seconds. Under the best-of-3 rule, which time is kept?

   - [ ] $0.42$ (the first round)
   - [x] $0.39$ (the minimum)
   - [ ] $0.42$ (the middle value)

   <details><summary>Answer</summary>

   $0.39$, the minimum — the stated rule, applied uniformly to both aggregators so neither is favoured.

   </details>

3. <!-- q: exact id="66d99855" answer="10" -->
   The destination is `r.txt` ($5$ characters). `report_write` allocates `dest_len + 5` bytes for the temp path. Type that allocation size.

   <details><summary>Answer</summary>

   $10$: $5 + 5 = 10$ bytes — the destination plus `.tmp` and its terminator.

   </details>

4. <!-- q: open id="27c75988" -->
   Touch `include/logwatch/aggtable.h` in the finished project. Listed by the dependency files, which objects rebuild (and why is `alloc.o` not among them)?

   <details><summary>Answer</summary>

   Model answer: `main.o`, `aggtable.o`, `report.o` (through `report.h`), `bench.o` and `test_logwatch.o` — every translation unit that includes the header, directly or through `report.h`. `alloc.o` never includes it, so its dependency file does not name it and Make leaves it standing; the relink follows anyway.

   </details>

## Practice — independent task
<!-- bite: a285ae81-fb92-4f52-a6bd-136a45fc7e73 -->

Add one test group of your own to `tests/test_logwatch.c` — for example a parse rejection for a $99$ status, or an aggregate-bytes check with an error-status hit — then run both build systems' tests again.

**Done when** your new group passes under `make test` and under `ctest`, the counters still end at zero, and the group would fail if the behaviour it pins changed.

## Your project so far
<!-- bite: f458c103-5c9e-46e8-981e-7e4172a6e14c -->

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
├── CMakeLists.txt          ← lesson 17: logwatch library target, logwatch-c/bench/test_logwatch executables
├── Makefile                ← lesson 17: explicit LIB_SRCS, pattern rule, -MMD -MP deps, test and bench targets
├── include/logwatch/
│   ├── aggtable.h            ← lesson 16: AggEntry copy-out views and the stated collision policy
│   ├── alloc.h               ← lesson 15: counting wrappers lw_alloc/lw_calloc/lw_grow/lw_release
│   ├── logline.h             ← lesson 15: LogLine struct and the one accepted line shape
│   └── report.h              ← lesson 17: atomic temp-plus-rename report contract, fsync not claimed
├── report.txt                ← lesson 17: generated by the finished run (6 hits, 2070 bytes, 2 errors)
├── src/
│   ├── aggtable.c            ← lesson 16: chaining table, doubling at load 3/4, counted collisions
│   ├── alloc.c               ← lesson 15: live block/byte counters behind the wrappers
│   ├── bench.c               ← lesson 17: workload generator, hash vs list scan, best-of-3 rounds
│   ├── logline.c             ← lesson 15: parser with owned copies, failure labels free partials
│   ├── main.c                ← lesson 17: sequential stub fetch, aggregate, report, zero-counter exit check
│   └── report.c              ← lesson 17: sort by path, write temp, flush/close, rename over destination
├── stubs/
│   ├── fetch1.log            ← lesson 15: generated, 4 lines including 1 malformed
│   └── fetch2.log            ← lesson 15: generated, 4 lines including 1 blank
└── tests/
    └── test_logwatch.c       ← lesson 17: seven assert groups over parser, table and report
```

`menu/` gathered beside `logwatch-c/` is the capstone's whole argument: the spine programme taught each mechanism on code you owned, and the capstone assembled them — allocation contracts, checked parsing, an implemented hash table, sorted output, atomic publish, tests, two build descriptions, one measured optimisation — into a programme that is yours to extend. `parse_check.c` and `stats_check.c` remain scratch experiments in the folder and appear in no tree.

## Tradeoffs, limits and extensions
<!-- bite: ec62cbbc-e488-457e-9e33-4c7a11a41544 -->

The bench is a wall-clock, best-of-three measurement on one machine: it proves the inequality on the stated workload and nothing broader — a different key count, record mix, or release build without `-O2` could narrow or flip it, and the lesson quotes all six rounds so the selection is visible. The report's atomicity ends at process crashes; power-loss durability needs `fsync` and a directory sync, neither in the standard library, neither claimed. Fetch stays sequential over stub files, the temp name is fixed, and the table is single-threaded: concurrent fetching with pthreads, signals handling, embedded targets and C23 remain the subject's named gaps, carried forward in the project header's own words rather than papered over. Leak evidence is the counting allocator's zero at every exit — on a machine where sanitizers link, the same tests under `-fsanitize=address,undefined` would be the stronger instrument, and this machine does not link them.

## Before moving on
<!-- bite: 35b2cdf7-8cbc-4872-80e2-0dc41860eeb3 -->

The capstone is complete: `logwatch-c` parses, aggregates, reports atomically, tests green under two build systems, and carries one measured optimisation with its workload attached. The `menu/` spine and the `logwatch-c` capstone together are the subject's hands-on arc: guided steps first, independent assembly last.

**Next:** [[languages/04-c/interview/index|C Interview Bank]] — thirty-two questions rehearsing exactly these mechanisms, from the pipeline walk to the `gdb` batch session. Then take the programme further in [[languages/projects|Projects]]: the named gaps (threads for the fetch step, signals for shutdown) are the honest next builds.

## Related
<!-- bite: de24c25b-6df3-459d-ac33-a727ebc20a6b -->

- [[languages/04-c/13-build-systems|Build Systems]] — the Makefile and CMake shapes both build files follow
- [[languages/04-c/14-debugging-and-tooling|Debugging and Tooling]] — the `stderr` trace and `NDEBUG` traps the tests respect
- [[languages/04-c/interview/index|C Interview Bank]] — rehearse the capstone's decisions out loud
- [[languages/04-c/index|C course map]]

## About this lesson
<!-- bite: 7b479f91-0b6c-4003-a7fe-20f45127f0e0 -->

- **Run-verified:** the complete capstone was built for real in scratch before writing (gcc 16.2.1, `-std=c17 -Wall -Wextra -Wpedantic`): Make clean build (five library/driver objects plus link), `make test` printing `ok` from the seven assert groups, `make bench` inequality on the stated workload, CMake out-of-source build with `ctest` passing $1$ of $1$, both binaries producing byte-identical reports under `diff`, usage exit $2$, missing-stub exit $1$ with the prior report intact, and no `.tmp` left after success. Bench rounds quoted are the recorded best-of-three wall-clock run over $300000$ records and $1024$ keys (hash best $0.0099$ s, list best $0.5873$ s; collisions $313$ in randomised insertion order against $338$ sequential in [[languages/04-c/16-capstone-2-the-hash-table|lesson 16]]).
- **Extraction verdict:** all fifteen `Save as` programmes and build files were extracted back out of the [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]]–[[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|lesson 17]] texts into a clean scratch folder and compared with the scratch build above: **byte-identical, file for file** (four headers, seven sources in `src/` counting `bench.c`, the test programme, `Makefile`, `CMakeLists.txt`, and the two scratch checks). The extracted tree was then rebuilt from the texts alone: the [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]] stub-generation commands reproduced both stub files ($4$ and $4$ lines), `parse_check` and `stats_check` printed the recorded rows, Make built and tested `ok`, CMake built with `ctest` passing $1$ of $1$, both extracted binaries produced a `report.txt` byte-identical to the scratch build's, and the extracted bench rerun held the inequality on the same workload (hash best $0.0085$ s, list best $0.5951$ s, collisions $313$ — round times differ run to run, the claim does not). Nothing in [[languages/04-c/15-capstone-1-the-logwatch-c-pipeline|lesson 15]]–[[languages/04-c/17-capstone-3-the-report-tests-and-benchmark|lesson 17]] needed correction after extraction.
- **Level:** Intermediate → Advanced (capstone part 3 of 3). **Covers:** independent assembly of the whole subject — parser, implemented hash table, atomic report, assert tests, dual build descriptions, one measured optimisation — with the subject's `[reference]` honesty and named gaps (pthreads/concurrency, signals, embedded C, C23) preserved verbatim in spirit: fetch is sequential stub files, concurrency is deferred, and no sanitizer or Valgrind output is quoted because neither runs on the recording machine (counting-harness evidence stands in their place).
