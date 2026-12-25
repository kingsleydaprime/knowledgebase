---
id: 3cdfc50f-338e-413f-a5bb-dee760196b0a
---

# Files and I/O

**Files and I/O are reading and writing a program's data on disk — text decoded through an encoding, or raw bytes — without losing the original when anything goes wrong.**

## Before you start
<!-- bite: cbd872dc-fda6-422a-a0b9-c2598da6daf1 -->

You should be able to use a `with` block confidently from [[languages/06-python/07-decorators-and-context-managers|07 — Decorators and Context Managers]], handle the exceptions a missing file raises from [[languages/06-python/09-errors-and-exceptions|09 — Errors and Exceptions]], iterate lazily over a sequence instead of building a list from [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]], and have met `pathlib` paths in the standard library tour in [[languages/06-python/11-the-standard-library|11 — The Standard Library]]. [[languages/06-python/14-performance-and-the-runtime|Lesson 14]]'s stage 2 was "fix the I/O" — this lesson is what I/O actually is, underneath that advice.

After this lesson you will be able to:

1. State what each open mode does to an existing file — especially that `"w"` empties it the moment the open succeeds, before any write.
2. Explain text against binary, why `encoding="utf-8"` is written explicitly, and what universal newlines and `newline=""` change.
3. Stream a file of any size line by line or in fixed chunks, with the memory numbers from your own run.
4. Write a file atomically — temp file on the same filesystem, `os.fsync`, `os.replace` — and show the original surviving a failure, plus refuse a user-supplied path that escapes its folder.

## What files and I/O are
<!-- bite: ba2961ad-f674-45f4-9990-8edd568ac091 -->

[[languages/06-python/14-performance-and-the-runtime|Lesson 14]] ended with the order "fix the algorithm, then fix the I/O", and profiled a program whose time was waiting. But what is the waiting on, exactly? A file on disk is a long sequence of bytes. Python gives you two ways to look at those bytes: as raw `bytes`, untouched, or as text — `str` — decoded from the bytes by an encoding, with line endings translated as they pass. Almost everything in this lesson is the consequences of those two ways of looking at the same bytes, plus one question that sits above both: if the program dies halfway through writing, what is left on disk?

## Think of it like this
<!-- bite: a99d6e0c-35f8-4c75-8122-55cf6cd87f4d -->

Think of a shopkeeper keeping the day's takings in a ledger. The old way is to erase yesterday's page and write today's figures straight onto it — fine until the power cut hits mid-page, and then neither day's figures survive. The careful way is to write today's figures on a fresh slip, check the slip, and only then swap the slip into the ledger in place of the old page. Anyone opening the ledger sees either yesterday complete or today complete, never a half-erased page.

**Where the analogy stops working.** A slip of paper is on the desk the moment it is written; a file in a computer may be sitting only in a memory cache, which is why the careful writer also forces the slip to the desk — `os.fsync`, in the code below — before swapping. And the ledger's handwriting is one person's, while the computer's "handwriting" is an encoding: the same figures written in one script and read in another come back as nonsense, which is the whole encoding section of this lesson.

## Where we stopped
<!-- bite: b0aa343d-4a4f-4d44-a6c8-f86f5ac92b2e -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/14-performance-and-the-runtime|lesson 14]], ending with `runtime_sizes.py`, `algorithm_first.py`, `fetch_waiting.py`, `builtin_speed.py` and `vectorise_scores.py`, and a suite of $13$ tests passing. Every script so far has kept its data in memory. This lesson adds five scripts that put data on disk and take it back: what each mode does to a file, encodings and line endings, streaming a large file, the atomic write with its failure simulated, and safe paths with globbing and traversal refused. Every one of them writes only inside a temporary folder it creates and removes.

## Terms used in this lesson
<!-- bite: 32675d22-723a-4057-bf35-5ef0662b1805 -->

1. **File object**: The object `open` hands back. It is the program's handle on one file — reads, writes and iteration all go through it, and closing it releases the operating system's slot for that file.
2. **Mode**: The string passed to `open` saying what may happen to the file — read, write over the top, append, create only if absent — with or without a `+`, and as text or as bytes.
3. **Encoding**: The mapping between bytes on disk and characters in a `str`. UTF-8 is the mapping this lesson writes explicitly everywhere; it can represent every Unicode character, so any text at all survives a round trip through it.
4. **Text mode and binary mode**: Text mode decodes bytes to `str` using an encoding and translates line endings on the way through. Binary mode hands over the raw `bytes`, with no decoding and no translation.
## Terms used in this lesson: streaming and safety
<!-- bite: 7b5b63e1-499b-4e6d-9c22-c5c73189a0a8 -->

5. **Streaming**: Reading or writing a file a piece at a time — one line, or one fixed-size chunk — so memory use stays flat however large the file grows. This is also called processing in chunks.
6. **Atomic write**: Writing new contents to a temporary file on the same filesystem, forcing them to disk, then renaming the temp file over the target in one step, so readers see the old file or the new one and never a mixture.
7. **`fsync`**: The call that pushes a file's buffered contents out to the disk itself, rather than leaving them in the operating system's cache where a power cut would lose them.
8. **Path traversal**: A user-supplied path, like `../../etc/passwd`, that escapes the folder it was meant to stay inside. Resolving the path and checking containment is the standard defence.

## Always use `with`
<!-- bite: 5674c25c-2dd2-4692-8aeb-516a3a588d97 -->

```python
with open("data.txt", encoding="utf-8") as f:
    content = f.read()
# closed here, exception or not
```

Fragment — `data.txt` stands for your file. Without `with`, the file object relies on being garbage-collected to close, and a long-running service that leaks handles eventually dies with `OSError: Too many open files`, hours after the actual bug. How many handles a process may hold is machine-dependent — check yours with `ulimit -n`; on this machine the soft limit measured through `resource.getrlimit` is $524288$, not the $1024$ older texts quote → [[languages/06-python/07-decorators-and-context-managers|context managers]].

**Done when** you can say what closes the file when the body raises halfway through, and why leaving it to chance is a leak with a delay fuse.

## Modes, and the one that destroys data
<!-- bite: d97cc4c0-2c53-49ac-9232-ef259e582037 -->

| Mode | Does | Missing file |
|---|---|---|
| `"r"` | read (default) | `FileNotFoundError` |
| `"w"` | write — **truncates to zero first** | creates |
| `"a"` | append | creates |
| `"x"` | **exclusive** create | creates; errors if it *exists* |
| `"r+"` | read and write | error |
| `+"b"` | binary — gives `bytes` | |

**`open(path, "w")` empties the file the moment it succeeds**, before you write anything. Worked example 1 proves it on a real file: an $8$-byte file measures $0$ bytes immediately after the open, with nothing written yet. If the program then crashes, the original is gone. That is the most common way to lose data with Python, and the fix is the atomic write below.

## Modes, and the one that destroys data: the other four
<!-- bite: 56d54122-4a4b-419a-81b8-fff9d91c4776 -->

**`"x"` is underused** — it creates the file only if it does not exist, which is how you avoid a race between "does this exist?" and "create it", the same TOCTOU issue as [[languages/06-python/09-errors-and-exceptions|EAFP]] in [[languages/06-python/09-errors-and-exceptions|lesson 09]]. `"a"` appends at the end and creates if needed. `"r+"` opens for reading and writing in place at the current position, without truncating — worked example 1 overwrites the first four characters of its file that way and leaves the rest standing.

**Done when** you can predict, for a file holding `ORIGINAL`, the size right after `open(path, "w")` and the exception `open(path, "x")` raises on it.

## Encoding — always state it
<!-- bite: 55a71d80-e9d5-4dc2-b77c-43e3dc0410bb -->

```python
open("data.txt", encoding="utf-8")        # ✓ always
open("data.txt")                          # ✗ platform-dependent default
```

Fragments — both lines open your file; only the first says how. Without `encoding=`, Python uses the platform default, which is UTF-8 on modern Linux and macOS and was historically cp1252 on Windows. **The result is code that works on your laptop and raises `UnicodeDecodeError` in production**, or worse, silently mangles non-ASCII characters. Nigerian names, accented characters, emoji, currency symbols — all break. On this machine the default measured through `locale.getencoding()` is UTF-8, which is exactly why the bug hides until deployment: here, the unstated version works too.

(Python 3.15 moves toward UTF-8 as the default — that is reported, not run here, and `encoding=` is still the honest thing to write.)

## Encoding — always state it: imperfect input
<!-- bite: 2fd609b9-1d06-49e8-8532-efaaeb581472 -->

Bytes that are not valid in the stated encoding are a fact of real files — a truncated multi-byte character, a byte from some other encoding. The `errors=` argument decides what happens:

```python
open(p, encoding="utf-8", errors="strict")     # the default: raise UnicodeDecodeError
open(p, encoding="utf-8", errors="replace")    # bad bytes → U+FFFD, the replacement character
open(p, encoding="utf-8", errors="ignore")     # bad bytes dropped — data loss, be sure
open(p, newline="")                            # no newline translation; required for csv
```

Fragments. Worked example 2 runs all three on the same bad bytes: strict refuses at byte $3$, `replace` keeps one replacement character per bad byte, and `ignore` quietly drops them — pick `ignore` only when the dropped bytes are truly worthless, because nothing downstream will ever tell you they were there.

**Done when** you can say, for one invalid byte in a UTF-8 file, what each of the three settings produces.

## Text vs binary
<!-- bite: 362300df-c760-458c-a397-3bba7b11ec31 -->

**Text mode** decodes bytes to `str` and translates line endings. **Binary mode** gives raw `bytes`.

```python
with open("img.png", "rb") as f:
    header = f.read(8)          # bytes

with open("out.bin", "wb") as f:
    f.write(b"\x89PNG")
```

Fragments. **Anything not text opens in binary**: images, PDFs, archives, protocol buffers, hashes. The sharp version of the usual warning is worth stating exactly, because the loose version misleads: reading a PNG in text mode does not corrupt the PNG on disk — it raises `UnicodeDecodeError`, measured in this lesson's experiments on PNG-header bytes. What corrupts data is the round trip: bytes decoded with `errors="replace"` and written back as UTF-8 come out as the encoding of the replacement character, not the original bytes — also measured here, where two raw bytes became six.

**Done when** you can name the mode for an image, a hash digest and a CSV file, and say which of the three the encoding argument belongs in.

## Reading large files
<!-- bite: 20807228-7e70-43b4-994d-2487ca690302 -->

```python
with open("50gb.log", encoding="utf-8") as f:
    for line in f:              # ✓ lazy — one line in memory
        process(line)
```

Fragment — `process` stands for yours. **A file object is already an iterator over lines.** `f.read()` and `f.readlines()` both load everything → [[languages/06-python/06-iterators-generators-and-comprehensions|generators]]. Worked example 3 measures the difference with `tracemalloc`: streaming the lines of an $808890$-byte log peaked at $149309$ traced bytes against $1750070$ for reading it whole.

For binary data, fixed-size chunks are the same shape:

```python
while chunk := f.read(64 * 1024):     # walrus operator
    hasher.update(chunk)
```

Fragment. The loop stops when `read` returns empty bytes at end of file, however large the file is.

## pathlib, for everything else
<!-- bite: fbd5d8de-32e8-4f25-8525-08342e49a2cc -->

```python
from pathlib import Path

p = Path("data") / "raw" / "input.csv"
p.read_text(encoding="utf-8")
p.write_text(content, encoding="utf-8")
p.read_bytes(); p.write_bytes(data)

p.exists(); p.is_file(); p.is_dir()
p.stat().st_size; p.stat().st_mtime
p.suffix; p.stem; p.name; p.parent
p.mkdir(parents=True, exist_ok=True)
p.unlink(missing_ok=True)
p.rename(other); p.resolve()
```

Fragments — `content`, `data` and `other` stand for yours, and the calls assume the paths exist where they must. `read_text` and `write_text` still take `encoding=`; the convenience is the path handling, not an exemption.

## pathlib, for everything else: globbing
<!-- bite: beaad54f-1558-47b1-bc26-28dd28776471 -->

Globbing finds paths by pattern instead of naming them one at a time:

```python
list(Path("data").glob("*.csv"))          # one level
list(Path("data").rglob("*.py"))          # recursive
list(Path(".").glob("**/*.json"))         # same as rglob
```

Fragments. `glob` and `rglob` return an iterator — on Python 3.14 here the concrete type measured is a `map` object, not a generator, whatever older texts say — so wrap the result in `list()` if you need it twice. Worked example 5 runs the whole set complete.

## Writing safely — the atomic pattern
<!-- bite: 5acbb6d7-3bf5-4469-ad54-8000d82f563e -->

The problem: a crash, a power cut, or a full disk mid-write leaves a **truncated file**, and the original is already gone. Readers see corruption.

```python
import os, tempfile
from pathlib import Path


def atomic_write(path: Path, data: str) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent)     # same filesystem — required
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())        # force to disk, not just the OS cache
        os.replace(tmp, path)           # atomic rename on POSIX and Windows
    except BaseException:
        os.unlink(tmp)
        raise
```

The function is complete as printed — `path` and `data` are its arguments — and worked example 4 runs it in a full program.

## Writing safely — the atomic pattern: the failure it prevents
<!-- bite: 29f9a83b-093a-4799-84aa-1d854592013a -->

Three details in that function carry the whole pattern. The temp file must be on the *same filesystem* as the target, or the rename becomes a copy and loses atomicity. `os.fsync` must happen **before** the rename, while the temp file is still the one holding the new contents. And the cleanup catches `BaseException`, not just `Exception`, so even an interrupt removes the temp file instead of littering the folder.

**`os.replace` is atomic**: readers see either the old file or the new one, never a half-written one. That is the rename doing in one step what no amount of careful writing in place can promise. Worked example 4 runs the failure both ways: a naive `"w"` write that fails after four characters leaves `'REPL'` standing where `'ORIGINAL'` was, while the same partial write inside the atomic pattern, failing before the rename, leaves `'ORIGINAL'` intact and no temp file behind.

## Writing safely — the atomic pattern: what databases add
<!-- bite: 8753a3e7-5e4e-4c66-8b14-c5744ced3dd1 -->

**This is exactly what databases do** — write elsewhere, flush, then atomically swap → [[databases/29-durability-and-recovery-1|durability and recovery]]. Any config file, cache or state file your program owns deserves this.

**Done when** you can explain, step by step, what a reader of the target file sees at each moment of an atomic write that crashes after the temp file is synced but before the rename.

## Seeing the atomic swap
<!-- bite: 418d2ea1-8e79-4fc0-9f99-aa2ee71d7044 -->

The sequence in one picture, asserted by the diagram script running the same temp-file logic in a temporary folder before drawing:

![The atomic write sequence: the original file holding ORIGINAL stays untouched while a temp file beside it on the same filesystem is written flushed and synced, then one os.replace swap makes readers see old or new and never half, and a failure before the swap removes the temp file with the original intact](images/py-atomic-write.svg)

## Structured formats
<!-- bite: cd6c3492-7fb1-4659-800b-6e7e9081902e -->

```python
import json

with open("data.json", encoding="utf-8") as f:
    data = json.load(f)
```

Fragment. Text in, structured data out — the file object goes straight to the parser, encoding stated as always.

## Structured formats: writing csv
<!-- bite: d7ff5c81-84bb-4c91-b42e-0bf17786b035 -->

The csv half of structured formats is where the punctuation starts to matter.

```python
import csv

with open("out.csv", "w", newline="", encoding="utf-8") as f:    # newline="" matters
    w = csv.DictWriter(f, fieldnames=["name", "total"])
    w.writeheader()
    w.writerows(rows)
```

Fragment — `rows` stands for a list of dictionaries like the ones worked example 2 writes.

## Structured formats: the two csv rules
<!-- bite: 9889b4bb-7801-45ec-8e9f-4545b1011229 -->

Two details in that fragment look like decoration and are not.

**`newline=""` is required for `csv`** so the csv module, not the text layer, owns line endings: on Windows, without it, the text layer translates the `\n` in the `\r\n` the writer emits and you get blank rows between records. That Windows effect is the documented reason and is **not** reproducible on this Linux machine — worked example 2 measured the two settings producing byte-identical output here, which is the honest local result, and the reason to keep `newline=""` anyway.

**Never parse CSV by `line.split(",")`.** Quoted fields containing commas, embedded newlines and escaped quotes are all legal, and the `csv` module handles them. Worked example 2 shows `"Ada, A.",5` coming back as two fields from the module and three pieces from `split(",")`.

## Temporary files and directories
<!-- bite: 352aa570-4982-4ef7-8b91-b1d406c0668f -->

```python
import tempfile

with tempfile.TemporaryDirectory() as d:
    work = Path(d) / "scratch.txt"
    ...
# directory and contents removed here, even on exception
```

Fragment. Every worked example in this lesson writes inside a `TemporaryDirectory` like this one, so the folder and everything in it vanish when the block exits — exception or not, measured in this lesson's experiments.

**Never build a temp path by hand** in `/tmp` — a predictable name is a symlink-attack and collision surface, and two processes can pick the same name. `tempfile` picks an unguessable name and creates the file exclusively → [[cybersecurity/06-attacks-and-threats/index|attacks]].

## Paths from users are dangerous
<!-- bite: 6d989e02-afda-43d5-a3ac-dfb3464946b1 -->

```python
target = (base / user_input).resolve()
if not target.is_relative_to(base.resolve()):     # 3.9+
    raise ValueError("path traversal attempt")
```

Fragment — `base` and `user_input` stand for yours. `user_input` of `../../etc/passwd` escapes your directory, and so does an absolute path like `/etc/passwd`, which `Path` happily substitutes for the base entirely. Worked example 5 measures all of it, including the subtle case: a symlink *inside* the safe folder pointing at a file outside it — `resolve()` follows the link, the resolved target lands outside the base, and the check refuses it, where a check on the unresolved path would have waved it through.

**Path traversal is a top-tier web vulnerability**, and the defence is to resolve and then verify containment → [[cybersecurity/04-web-security/01-input-validation-and-output-encoding/index|input validation]].

**Done when** you can explain why the check must run on the resolved path, using the symlink case as the reason.

## Worked example 1: the modes, inspected on a real file
<!-- bite: b345b2f5-1dac-4885-b021-08b2a773fcd0 -->

Save as `file_modes.py` in `python-course/` and run it. Predict the size line before you run:

```python
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)

        # "w" truncates the moment it succeeds, before anything is written.
        state = folder / "state.txt"
        state.write_text("ORIGINAL", encoding="utf-8")
        print("before open(w):", repr(state.read_text(encoding="utf-8")), state.stat().st_size, "bytes")
        handle = open(state, "w", encoding="utf-8")
        print("after open(w), before write:", state.stat().st_size, "bytes")
        handle.write("partial")
        handle.close()
        print("after partial write:", repr(state.read_text(encoding="utf-8")))

        # "x" creates only if the file does not exist yet.
        fresh = folder / "fresh.txt"
        with open(fresh, "x", encoding="utf-8") as f:
            f.write("new")
        print("x created:", repr(fresh.read_text(encoding="utf-8")))
        try:
            open(fresh, "x", encoding="utf-8")
        except FileExistsError:
            print("x on an existing file: FileExistsError")

        # "a" appends; "r+" reads and writes in place without truncating.
        with open(state, "a", encoding="utf-8") as f:
            f.write("+more")
        print("after append:", repr(state.read_text(encoding="utf-8")))
        with open(state, "r+", encoding="utf-8") as f:
            print("r+ reads:", repr(f.read()))
            f.seek(0)
            f.write("OVER")
        print("r+ overwrote in place:", repr(state.read_text(encoding="utf-8")))

        # "r" on a missing file fails; anything not text opens in binary.
        try:
            open(folder / "missing.txt", encoding="utf-8")
        except FileNotFoundError:
            print("r on a missing file: FileNotFoundError")
        blob = folder / "header.bin"
        blob.write_bytes(b"\x89PNG\r\n\x1a\nrest")
        with open(blob, "rb") as f:
            print("binary header:", f.read(8))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. The file holding `'ORIGINAL'` measures $8$ bytes, then $0$ bytes immediately after `open(..., "w")` returns — truncation is a property of the open, not of the first write — and the `"r+"` overwrite leaves `'OVERial+more'`: four characters replaced in place, the rest of the appended text untouched, because nothing truncated it.

**Done when** your run shows the $8$ to $0$ drop before any write, and you can say which line caused it.

## Worked example 2: encoding, line endings, and csv
<!-- bite: 8cd7bdf8-bde8-440d-a079-ab1b07b7c1cf -->

Save as `encoding_check.py` in `python-course/` and run it:

```python
import csv
import tempfile
from pathlib import Path


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)

        # The same name, written and read back as UTF-8, byte for byte.
        names = folder / "names.txt"
        names.write_text("Adébáyọ̀ paid ₦5,000 😀", encoding="utf-8")
        print("written bytes:", len(names.read_bytes()))
        print("read back:    ", repr(names.read_text(encoding="utf-8")))

        # Bad bytes: strict refuses, replace keeps a marker, ignore drops them.
        bad = folder / "bad.bin"
        bad.write_bytes(b"ok \xff\xfe end")
        try:
            bad.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            print("strict: UnicodeDecodeError at byte", error.start)
        print("replace:", repr(bad.read_text(encoding="utf-8", errors="replace")))
        print("ignore: ", repr(bad.read_text(encoding="utf-8", errors="ignore")))

        # Universal newlines: text mode turns \r\n and \r into \n on the way in.
        lines = folder / "lines.txt"
        lines.write_bytes(b"one\r\ntwo\rthree\nfour")
        print("default read: ", repr(lines.read_text(encoding="utf-8")))
        with open(lines, encoding="utf-8", newline="") as f:
            print("newline='':   ", repr(f.read()))

        # csv needs newline="" so it, not the text layer, owns line endings.
        rows = [
            {"name": "Ada, A.", "total": 5},
            {"name": "multi\nline", "total": 6},
        ]
        plain = folder / "plain.csv"
        with open(plain, "w", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "total"])
            writer.writeheader()
            writer.writerows(rows)
        guarded = folder / "guarded.csv"
        with open(guarded, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "total"])
            writer.writeheader()
            writer.writerows(rows)
        print("csv bytes identical on this machine:", plain.read_bytes() == guarded.read_bytes())
        print("csv bytes:", repr(guarded.read_bytes()))
        with open(guarded, newline="", encoding="utf-8") as f:
            parsed = list(csv.DictReader(f))
        print("parsed back:", parsed)
        print("split on commas would give:", '"Ada, A.",5'.split(","))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. The name line is $32$ bytes in UTF-8 and reads back exactly. Three different line endings in one file — `\r\n`, `\r`, `\n` — all come back as `\n` under universal newlines, and all three survive untouched under `newline=""`. The csv pair prints `True` for byte-identical: on this Linux machine the text layer has nothing to translate, so both settings agree, and the Windows blank-row effect is the documented reason the setting exists. The `split(",")` line is the hazard in miniature: on the raw line `'"Ada, A.",5'` it gives three pieces for two fields, because the comma inside the quotes is data, not a separator.

**Done when** your run shows $32$ bytes, the strict error at byte $3$, both newline readings, and the csv bytes identical — and you can say which machine that last result would change on.

## Worked example 3: streaming a file, measured
<!-- bite: 6eab1527-65d9-4b21-be5a-345abe3cc525 -->

Save as `streaming_files.py` in `python-course/` and run it. Predict the two peak-memory lines before you run:

```python
import hashlib
import tempfile
import tracemalloc
from pathlib import Path


def count_streaming(path):
    total = 0
    with open(path, encoding="utf-8") as f:   # the file object is the line iterator
        for line in f:                        # one line in memory at a time
            total += len(line)
    return total


def count_whole(path):
    with open(path, encoding="utf-8") as f:
        return len(f.read())                  # the whole file in memory at once


def hash_in_chunks(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(64 * 1024):     # fixed-size chunks, any file size
            hasher.update(chunk)
    return hasher.hexdigest()


def measured_peak(run):
    tracemalloc.start()
    result = run()
    _current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return result, peak


def main():
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "course.log"
        with open(log, "w", encoding="utf-8") as f:
            for i in range(20_000):
                f.write(f"2026-08-22 INFO request {i} bytes=2048\n")

        streamed, stream_peak = measured_peak(lambda: count_streaming(log))
        whole, whole_peak = measured_peak(lambda: count_whole(log))
        print("same character count:", streamed == whole, streamed)
        print(f"peak traced memory, streaming lines: {stream_peak} bytes")
        print(f"peak traced memory, read whole file: {whole_peak} bytes")
        print("file size:", log.stat().st_size, "bytes")

        chunked = hash_in_chunks(log)
        whole_hash = hashlib.sha256(log.read_bytes()).hexdigest()
        print("chunked hash matches whole-file hash:", chunked == whole_hash)
        print("sha256:", chunked[:32], "...")


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here, identical across repeated runs: both counts agree on $808890$ characters, the streaming peak is $149309$ traced bytes against $1750070$ for `read()` whole — about eleven times the file's own size in traced allocation, because a decoded `str` carries per-character overhead the bytes on disk do not. The chunked hash matches the whole-file hash, which is the binary shape of the same lesson: size of the pieces is yours to choose, size of the file is not.

**Done when** your streaming peak sits well under your whole-file peak, both counts agree, and you can say what `tracemalloc` measures — Python allocations traced, not total process memory.

## Worked example 4: the atomic write, and the failure it prevents
<!-- bite: bdb36086-cacd-4870-b3e2-99e07f787f34 -->

Save as `atomic_write.py` in `python-course/` and run it:

```python
import os
import tempfile
from pathlib import Path


def atomic_write(path, data):
    fd, tmp = tempfile.mkstemp(dir=path.parent)   # same filesystem: required below
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())                  # force out of the OS cache to disk
        os.replace(tmp, path)                     # atomic rename: old or new, never half
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def naive_write_then_fail(path, data):
    with open(path, "w", encoding="utf-8") as f:  # truncates at open
        f.write(data[:4])                         # a partial write...
        raise RuntimeError("simulated crash mid-write")


def atomic_write_then_fail(path, data):
    fd, tmp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(data[:4])                     # same partial write, in the temp file
            f.flush()
            os.fsync(f.fileno())
            raise RuntimeError("simulated crash before the rename")
        os.replace(tmp, path)                     # never reached
    except BaseException:
        try:
            os.unlink(tmp)
        except FileNotFoundError:
            pass
        raise


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        state = folder / "state.txt"
        state.write_text("ORIGINAL", encoding="utf-8")

        try:
            naive_write_then_fail(state, "REPLACEMENT")
        except RuntimeError:
            pass
        print("naive write, then failure:", repr(state.read_text(encoding="utf-8")))

        state.write_text("ORIGINAL", encoding="utf-8")
        try:
            atomic_write_then_fail(state, "REPLACEMENT")
        except RuntimeError:
            pass
        print("atomic write, then failure:", repr(state.read_text(encoding="utf-8")))
        print("temp files left behind:", list(folder.glob("tmp*")))

        atomic_write(state, "REPLACEMENT")
        print("atomic write, completed:  ", repr(state.read_text(encoding="utf-8")))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. The raises stand in for a crash — labelled simulated, in a temporary folder, so nothing real is at risk — and the difference is exact: `'REPL'` where `'ORIGINAL'` stood, against `'ORIGINAL'` untouched with no temp files left, then `'REPLACEMENT'` after a completed atomic write. Note what closed the naive file even though it raised: the `with` block, which is why the partial text is on disk rather than buffered away.

**Done when** your output shows the three lines in order — partial, original, replacement — and you can point at the one line whose position makes the middle line possible.

## Worked example 5: pathlib, globbing, and refused paths
<!-- bite: bc6aba75-3d22-43c0-83f5-50b8d290f470 -->

Save as `safe_paths.py` in `python-course/` and run it:

```python
import tempfile
from pathlib import Path


def ensure_inside(base, user_input):
    target = (base / user_input).resolve()
    if not target.is_relative_to(base.resolve()):
        raise ValueError(f"path traversal attempt: {user_input!r}")
    return target


def main():
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        data = folder / "data"
        (data / "sub").mkdir(parents=True)
        (data / "a.csv").write_text("x", encoding="utf-8")
        (data / "sub" / "b.csv").write_text("y", encoding="utf-8")
        (data / "notes.txt").write_text("z", encoding="utf-8")

        print("glob one level:  ", sorted(p.name for p in data.glob("*.csv")))
        print("rglob recursive: ", sorted(p.name for p in data.rglob("*.csv")))
        probe = data / "raw" / "input.csv"
        print("parent, name, suffix, stem:", probe.parent.name, probe.name, probe.suffix, probe.stem)
        probe.parent.mkdir(parents=True, exist_ok=True)
        probe.parent.mkdir(parents=True, exist_ok=True)
        print("mkdir exist_ok twice: no error")

        base = folder / "safe"
        base.mkdir()
        secret = folder / "secret.txt"
        secret.write_text("secret", encoding="utf-8")
        (base / "link.txt").symlink_to(secret)

        for user_input in ["ok.txt", "../secret.txt", "sub/../../secret.txt", "/etc/passwd", "link.txt"]:
            try:
                target = ensure_inside(base, user_input)
            except ValueError:
                print(f"{user_input!r}: refused")
            else:
                print(f"{user_input!r}: allowed as {target.relative_to(folder)}")


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. `glob("*.csv")` finds one file, `rglob` finds both. Of the five candidate paths, only `'ok.txt'` is allowed: the two `..` escapes, the absolute `/etc/passwd`, and — the case a naive string check on the unresolved path would miss — `'link.txt'`, a symlink inside the safe folder whose resolved target is the secret outside it.

**Done when** your run refuses four of the five inputs, and you can say for each refusal which step of `resolve` then `is_relative_to` caught it.

## The Python in this lesson
<!-- bite: d7171982-ea20-4a7b-9ef7-2fada4fe2500 -->

1. **`open(path, "w")` truncates at open.** Measured: an $8$-byte file is $0$ bytes before anything is written. `"x"` refuses an existing file with `FileExistsError`, `"a"` appends and creates, `"r+"` edits in place, missing files under `"r"` raise `FileNotFoundError`.
2. **`open` in text mode, with `encoding="utf-8"` and `errors=`**: strict raises `UnicodeDecodeError`, `replace` substitutes one replacement character per bad byte, `ignore` drops them. The platform default measured here is UTF-8; it is still written explicitly.
3. **Universal newlines and `newline=""`**: text reads turn `\r\n` and `\r` into `\n` unless `newline=""` disables translation, which is also the setting `csv` requires on write.
## The Python in this lesson: paths, temp files, atomic writes
<!-- bite: 4992369c-6640-4f5a-b6c4-174468f45c5b -->

4. **`pathlib`**: `Path` joins with `/`, `read_text`/`write_text` take `encoding=`, `glob` matches one level and `rglob` recursively, both returning an iterator to `list()` if needed twice. `resolve()` normalises `..` and follows symlinks; `is_relative_to` checks containment on the result.
5. **`tempfile` and `os.replace`**: `mkstemp(dir=path.parent)` puts the temp file on the target's filesystem; `os.fsync` before `os.replace(tmp, path)` is what makes the rename a durability boundary, not just a name change. Worked example 4 measured `'REPL'` against `'ORIGINAL'`.
6. **Streaming reads**: iterating the file object yields one line at a time; `f.read(64 * 1024)` in a walrus loop yields fixed chunks. Measured peaks here: $149309$ bytes streaming against $1750070$ reading whole, on an $808890$-byte file.

## Common pitfalls and traps
<!-- bite: 9befa94d-beb2-43a7-8a79-0bcd35222c1b -->

1. **`open(path, "w")` before the data exists.** Truncation happens at open, so any failure after it — a bad argument, a crash, a full disk — has already destroyed the original. Write atomically, or build the whole contents in memory first and only then open.
2. **No `encoding=` argument.** Works on this machine, where the default measured UTF-8, and breaks or mangles on a machine whose default differs. The argument is one word; write it.
3. **Text mode for binary data.** `UnicodeDecodeError` reading PNG-header bytes as UTF-8, and worse, silent alteration when a decode-modify-encode round trip "succeeds" with `errors="replace"`. Non-text bytes open in binary.
4. **`f.read()` on a file that outgrows memory.** The measured whole-file peak here was over twice the file's size in traced bytes. Stream lines, or stream chunks.
## Common pitfalls and traps: the safety ones
<!-- bite: a270bc5e-d5d1-41f9-906b-5dc512669e98 -->

5. **Temp file on another filesystem.** The rename degrades to a copy, atomicity is gone, and the failure the pattern exists to prevent walks back in. `dir=path.parent` is not decoration.
6. **`csv` with plain `split(",")`, or without `newline=""`.** Quoted commas become extra fields under `split`, and on Windows the text layer doubles the writer's line endings without `newline=""`. The module plus the argument is the whole fix.
7. **Checking a user path before resolving it.** `..` segments and symlinks both escape an unresolved check. Resolve first, then verify containment — worked example 5's symlink is the standing example.

## Check your understanding
<!-- bite: e6ece64f-1dca-415c-9179-69b21d396133 -->

Try each one before you open the answer.

1. <!-- q: exact id="9ded5626" answer="0" -->
   A file holds $8$ bytes. `open(path, "w", encoding="utf-8")` succeeds and nothing has been written yet. How many bytes does the file measure at that instant?

   <details><summary>Answer</summary>

   $0$ bytes. `"w"` truncates at open, before the first write — worked example 1 measured the $8$-byte file at $0$ bytes immediately after the open returned.

   </details>

2. <!-- q: mcq id="139380a4" -->
   Two processes must each create a lock file, and a crash must never leave both believing they created it. Which mode fits?

   - [ ] `"w"`, because it truncates and creates
   - [x] `"x"`, because it fails atomically if the file already exists
   - [ ] `"a"`, because appends are safe to race on

   <details><summary>Answer</summary>

   `"x"`. Exclusive creation has no check-then-create window: exactly one racer succeeds and the others get `FileExistsError`. `"w"` would clobber the winner's file.

   </details>

3. <!-- q: gap id="64513d6f" answers="utf-8" -->
   The call every text open in this course writes is `open(p, encoding="___")`, so the file reads the same on every machine.

   <details><summary>Answer</summary>

   `utf-8`. It covers every Unicode character, so names, currency symbols and emoji all survive the round trip; the platform default it replaces is UTF-8 on this machine but not everywhere.

   </details>

4. <!-- q: mcq id="01269862" -->
   A log file contains bytes that are invalid UTF-8. It is opened with `errors="ignore"`. What happens to those bytes?

   - [x] They are dropped silently, with no marker left behind
   - [ ] Each becomes one replacement character
   - [ ] Opening the file raises `UnicodeDecodeError`

   <details><summary>Answer</summary>

   They are dropped. Worked example 2's bad bytes read back as `'ok  end'` under `ignore` — the two spaces where the bytes were — while `replace` leaves `'\ufffd'` markers and strict raises at byte $3$.

   </details>

5. <!-- q: open id="16f582fd" -->
   Why must the atomic write's temp file live in the target's own folder, and what goes wrong if it lives in `/tmp` on a different filesystem?

   <details><summary>Answer</summary>

   `os.replace` is atomic only as a rename within one filesystem. Across filesystems it degrades to copy-then-delete, so a reader can observe a partially copied file — exactly the half-written state the pattern exists to prevent. `tempfile.mkstemp(dir=path.parent)` in worked example 4 is the line that guarantees the same filesystem.

   </details>

6. <!-- q: mcq id="e2d59a0f" -->
   A handler takes a filename from the request and must not let it escape the uploads folder. Which check is the defence?

   - [ ] Reject any input containing the substring `..`
   - [x] Resolve the joined path, then verify it is relative to the resolved base folder
   - [ ] Check the unresolved path starts with the base folder's name

   <details><summary>Answer</summary>

   Resolve, then `is_relative_to`. String checks miss absolute paths and symlinks: worked example 5's `link.txt` sits inside the safe folder by name and points outside it, and only the resolved target reveals that.

   </details>

## Check your understanding: worked problems
<!-- bite: 950db22b-1ffa-4aa5-874a-350480ce9514 -->

1. <!-- q: exact id="436a55c2" answer="160" -->
   A binary file is $10485760$ bytes. It is read in chunks of $64 \times 1024$ bytes in a `while chunk := f.read(64 * 1024)` loop. How many `read` calls return data?

   <details><summary>Answer</summary>

   $\text{chunk} = 64 \times 1024$ (put the values in)

   $\text{chunk} = 65536$ (multiply)

   $\text{reads} = \dfrac{10485760}{65536}$ (divide file size by chunk size)

   $\text{reads} = 160$ (divide)

   $160$ data-returning reads, plus one final empty read that ends the loop without adding data.

   </details>

2. <!-- q: exact id="86e334c9" answer="5" -->
   In UTF-8, `c`, `a` and `f` are one byte each and `é` is two bytes. How many bytes is the word `café` encoded in UTF-8?

   <details><summary>Answer</summary>

   $\text{bytes} = 1 + 1$ ($c$ plus $a$, add)

   $\text{bytes} = 2 + 1$ (add $f$)

   $\text{bytes} = 3 + 2$ (add the two bytes of `é`)

   $\text{bytes} = 5$ (add)

   $5$ bytes for four characters — the length difference between the text and its bytes is why `len` on the string and the file size disagree.

   </details>

3. <!-- q: exact id="f2868dc6" answer="800000" -->
   A log has $20000$ lines averaging $40$ bytes each including the newline. What is the file size in bytes, assuming the average is exact?

   <details><summary>Answer</summary>

   $\text{size} = 20000 \times 40$ (lines times bytes per line, put the values in)

   $\text{size} = 800000$ (multiply)

   $800000$ bytes — read whole, that file's decoded text occupied a traced peak far above this figure in worked example 3, which is the cost streaming avoids.

   </details>

4. <!-- q: exact id="5c12310d" answer="11.7" sigfigs="2" -->
   Worked example 3 measured a streaming peak of $149309$ traced bytes and a whole-file peak of $1750070$ traced bytes. The whole-file peak is how many times the streaming peak, to two significant figures?

   <details><summary>Answer</summary>

   $\text{ratio} = \dfrac{1750070}{149309}$ (put the values in)

   $\text{ratio} \approx 11.7$ (divide)

   About $12\times$ to two significant figures — the traced-memory price of `read()` whole against streaming the same $808890$-byte file line by line.

   </details>

## Practice — independent task
<!-- bite: 91642d94-ff96-4adf-a8cc-67a0db830e98 -->

In your own `python-course/` folder, write `report_writer.py`, which writes its own output file without ever endangering it:

1. Write `atomic_write(path, data)` yourself — temp file via `tempfile.mkstemp(dir=path.parent)`, write with `encoding="utf-8"`, `flush()`, `os.fsync`, `os.replace`, temp cleanup on any exception. Do not copy worked example 4's version from memory of the page; reconstruct it from the six steps in the picture.
2. Generate a log file of your own (any lines you like, at least $1000$), then use `atomic_write` to write `report.txt` beside it containing the line count and the total byte count, counted by streaming the log line by line — never `read()` whole.
## Practice — independent task: break it, then finish it
<!-- bite: 98d998ad-f506-4946-8ae8-14dc752883dd -->

3. Add a `fail_before_swap` switch to a copy of the write path inside the same script: write half the report to the temp file, flush, sync, then raise before the rename. Run the script once with the switch on and once off, and print the report's contents after each run from the script itself.
4. Print the names of any `tmp*` files left in the folder after both runs.

**Done when** `report.txt` still holds the first good report after the failing run, holds the new report after the successful run, no temp files remain after either, and the counts in the report match a streamed count you can check by hand on a two-line file.

## Your project so far
<!-- bite: b5ec4491-ca84-471c-b652-04e0f07c0ea5 -->

```text
python-course/
├── .venv/                 ← this project's own interpreter link and site-packages; never shared
├── .gitignore             ← names .venv, because the environment is build output
├── pyproject.toml         ← declared ranges, plus pytest/ruff/mypy tool sections from lesson 13
├── hello.py               ← lesson 01: reports the interpreter it ran on
├── enumerate_check.py     ← lesson 01: range-with-index against enumerate
├── aliasing.py            ← lesson 02: one list, two names; rebinds on ints
├── identity_check.py      ← lesson 02: equal is not identical
├── basket_default.py      ← lesson 02: the default that remembers, and its fix
├── copying_check.py       ← lesson 02: shallow shares, deep separates
├── string_cost.py         ← lesson 03: modelled copy count, += against join
├── scan_cost.py           ← lesson 03: counted list scan against a set probe
├── grouping.py            ← lesson 03: defaultdict grouping, Counter top two
├── dedupe_order.py        ← lesson 03: dedupe that keeps first-seen order
├── args_packing.py        ← lesson 04: every parameter kind, direct and unpacked
├── passing_trace.py       ← lesson 04: mutation seen, rebinding unseen
├── legb_trace.py          ← lesson 04: enclosing found, global and nonlocal fixes
├── closure_binding.py     ← lesson 04: captured variables, the late-binding fix
├── account.py             ← lesson 05: Account, plus the basket trap and its fix
├── money.py               ← lesson 05: repr, str, eq, hash, lt, add on Money
├── circle_point.py        ← lesson 05: property validation, frozen slotted Point
├── mro_walk.py            ← lesson 05: computed MRO, cooperative super() chain
├── iterator_trace.py      ← lesson 06: cursor, suspension and exhaustion trace
├── log_pipeline.py        ← lesson 06: streamed log pipeline over a temp file
├── running_totals.py      ← lesson 06 practice: lazy running totals
├── decorator_wrap.py      ← lesson 07: log_calls, wraps, the missing return
├── retry_with_args.py     ← lesson 07: a decorator factory with times=3
├── fib_cache.py           ← lesson 07: 177 plain calls against 11 misses
├── context_transaction.py ← lesson 07: commit, rollback, teardown, suppress
├── tax_runtime.py         ← lesson 08: wrong types reach the body
├── narrowing_check.py     ← lesson 08: is None and isinstance narrowing
├── protocol_closeable.py  ← lesson 08: structural Closeable, no inheritance
├── generic_and_friends.py ← lesson 08: first[T], Literal, TypedDict, NewType
├── eafp_race.py           ← lesson 09: modelled steps, real file behaviour
├── hierarchy_catch.py     ← lesson 09: subclass tests and sibling else
├── chained_error.py       ← lesson 09: from e against implicit context
├── custom_app_error.py    ← lesson 09: AppError base, field attribute
├── import_cache_check.py  ← lesson 10: search order, cache, guard
├── shadow_check.py        ← lesson 10: a local json.py wins, then goes
├── circular_demo.py       ← lesson 10: half-executed, then module import
├── relative_and_package.py ← lesson 10: src/, -m, the public face
├── pathlib_check.py       ← lesson 11: joins, mkdir, read, glob
├── datetime_utc.py        ← lesson 11: offsets exact, naive refused
├── json_roundtrip.py      ← lesson 11: round trip, refusal, default=str
├── secrets_vs_random.py   ← lesson 11: seed 42 repeats, tokens differ
├── gil_cpu_timing.py      ← lesson 12: arithmetic three ways, small chunks flip
├── waiting_overlap.py     ← lesson 12: four waits, overlapped two ways
├── async_blocking.py      ← lesson 12: blocked loop, then to_thread frees it
├── sign_words.py          ← lesson 13: describe, require_positive, announce
├── inventory.py           ← lesson 13: Stock with save and load
├── email_sender.py        ← lesson 13: the real sender that records
├── signup.py              ← lesson 13: imports send_email by value
├── tests/test_sign_words.py ← lesson 13: plain, parametrised, raises
├── tests/test_inventory.py  ← lesson 13: fixture, isolation, tmp_path
├── tests/test_signup.py     ← lesson 13: patch where used, after failing
├── tests/test_kit.py        ← lesson 13: capsys and the slow marker
├── runtime_sizes.py       ← lesson 14: 3.14 bytecode, 56/28, slots 48 vs 139
├── algorithm_first.py     ← lesson 14: list scan against set probe
├── fetch_waiting.py       ← lesson 14: serial simulated fetches, threaded
├── builtin_speed.py       ← lesson 14: join, comprehension, genexp correction, cache
├── vectorise_scores.py    ← lesson 14: NumPy pre-made against convert-every-run
├── file_modes.py          ← worked example 1: w truncates at open, x/a/r+ behaviours
├── encoding_check.py      ← worked example 2: utf-8, errors, newlines, csv bytes
├── streaming_files.py     ← worked example 3: tracemalloc peaks, chunked hash
├── atomic_write.py        ← worked example 4: naive REPL against atomic ORIGINAL
└── safe_paths.py          ← worked example 5: glob, resolve, traversal refused
```

## Tradeoffs, limits and extensions
<!-- bite: 9fed4012-8656-4e79-bdd9-9212a3979290 -->

Every safety here is bought with something. `os.fsync` spends a wait on the disk for every file, every time — right for state files and configs written rarely, wrong for a hot log you append to thousands of times a second, where batched syncs are the honest trade. Explicit `encoding="utf-8"` costs one argument and buys identical behaviour on every machine. The atomic pattern guarantees readers never see half a file and that a crash before the rename leaves the original standing; it does not by itself guarantee the rename survives a power cut at the directory level on every filesystem, which is why databases layer more machinery on top → [[databases/29-durability-and-recovery-1|durability and recovery]] — that layering is reported practice, not measured here, where every run was on one Linux machine, Python 3.14.10, files inside temporary folders. Windows behaviour for the csv newline translation and for `os.replace` over an existing file is likewise as documented, not as measured. The shapes to carry are the measured ones: truncation at open, streaming peaks, the failure pair, and the refused paths.

## Before moving on
<!-- bite: 598cb275-23e0-454a-a128-d2b011e2a559 -->

Modes, encodings, streaming and the atomic swap are now measured facts in your folder, including the file that survives its own crash. The next question is about reading text that is not quite data yet: log lines, timestamps, amounts buried in prose — patterns inside strings, described by a small language of their own.

**Next:** [[languages/06-python/16-regular-expressions|16 — Regular Expressions]]. The syntax worth memorising, `fullmatch` against `match`, and the backtracking cliff that turns a pattern into a denial-of-service vector.

## Related
<!-- bite: 04367b21-478a-40ac-a38f-1c0dcd10bf8a -->

- [[languages/06-python/11-the-standard-library|the standard library]] — `pathlib`, `json`, `csv` in context
- [[languages/06-python/17-asyncio-in-depth|asyncio]] — why async file I/O barely exists
- [[os/07-filesystems-and-storage|filesystems and storage]] — what `fsync` actually does
- [[os/10-io-models|I/O models]] — blocking, non-blocking, io_uring

## About this lesson
<!-- bite: 80fbdb3f-aff0-4416-9980-9ecb7a8fdd32 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10), writing only inside `TemporaryDirectory` folders — `file_modes.py` ($8$ bytes to $0$ at open, `'OVERial+more'` after the `r+` edit), `encoding_check.py` ($32$ UTF-8 bytes read back exact, strict error at byte $3$, universal newlines against `newline=""`, csv bytes identical with and without `newline=""` on this Linux machine), `streaming_files.py` (peaks $149309$ streaming against $1750070$ whole on an $808890$-byte file, identical across reruns, chunked sha256 matching), `atomic_write.py` (`'REPL'` naive against `'ORIGINAL'` atomic against `'REPLACEMENT'` completed, no temp leftovers) and `safe_paths.py` (glob one level against recursive, four of five paths refused). Fragments are labelled where they stand: the `with` shape, the mode and encoding lines, the chunk loop, the `pathlib` call list, the structured-format calls and the containment check use your own names and files.
- **Failed claims corrected in-text:** (1) `glob` was described as returning a generator — on 3.14 here `Path.glob` returns a `map` iterator, and the lesson now says iterator; (2) "without `newline=""` you get blank rows on Windows" did not reproduce here — the csv bytes measured identical on Linux, so the lesson carries the Windows effect as documented and the local result as measured; (3) "opening a PNG in text mode corrupts it" — reading raises `UnicodeDecodeError` and leaves the file untouched; corruption happens on a decode-with-`replace`-then-encode round trip, now stated exactly; (4) "a process limit, often $1024$" — this machine's soft `RLIMIT_NOFILE` measured $524288$, so the limit is presented as machine-dependent with the check to run.
- **Level:** Beginner → Intermediate. **Covers:** Reading and writing without corrupting data — encodings, modes, atomic writes, and the bytes/text boundary.
- **Reported, not run:** the historical cp1252 Windows default, Python 3.15's move toward a UTF-8 default, the Windows blank-rows effect of omitting `newline=""`, and `os.replace` atomicity over an existing file on Windows. Directory-level durability after the rename is named as a limit, not claimed.

*Source: [reference] — from the Python docs; roadmap.sh-cross-referenced.*
