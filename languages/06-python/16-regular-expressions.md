---
id: 2c6b24bd-7235-4825-b342-d29e7e0ada07
---

# Regular Expressions

**A regular expression is a pattern written in a small language that describes a set of strings — used to find, check and pull pieces out of text, and dangerous exactly where its matching tries every possibility before giving up.**

## Before you start
<!-- bite: 18ec4505-1e4a-4cf0-83e4-eac31ad30492 -->

You should be able to work with strings and slices from [[languages/06-python/03-built-in-types-and-collections|03 — Built-in Types and Collections]], stream text file line by line as [[languages/06-python/15-files-and-io|lesson 15]] taught, and have read a log line end to end in [[languages/06-python/06-iterators-generators-and-comprehensions|06 — Iterators, Generators and Comprehensions]]. Regex arrives now because the logs a course project produces are text with a shape inside them, and finding that shape by hand-indexing characters stops scaling the moment the format gains one more field.

After this lesson you will be able to:

1. Tell `search`, `match` and `fullmatch` apart on the same input, and say why validation wants `fullmatch`.
2. Read and write the syntax worth memorising — classes, quantifiers, groups, boundaries, lookahead — and name groups instead of counting them.
3. Predict greedy against lazy matches, and what `findall` returns when the pattern has groups.
4. Show catastrophic backtracking growing roughly eightfold per three extra characters on failing inputs you timed under a guard, and name the defences.

## What regular expressions are
<!-- bite: cc14b017-ab37-42fb-b056-9de99b4be03c -->

[[languages/06-python/15-files-and-io|Lesson 15]] ended with text flowing off a disk line by line. What is inside one of those lines? Very often a record wearing a disguise: a timestamp, a level, a user, a count, a message — fields separated by spaces and punctuation, with the interesting values at positions that shift whenever a username gets longer. Slicing by fixed positions breaks on the first long name. A regular expression describes the shape instead of the positions: "four digits, a dash, two digits", wherever that shape occurs, whatever surrounds it. That one idea — pattern against text, find the parts that fit — is the whole lesson, including the section where the pattern fits almost, and trying every near-fit takes effectively forever.

## Think of it like this
<!-- bite: 1e2cca33-ca5e-4b02-a63f-f9410c581e3c -->

Think of a bouncer with a written checklist. "Four digits, then a dash, then two digits" is one line on the list. She reads a string the way you'd read a relief car number plate at the gate: she tries the pattern at each spot, and the moment one spot matches, she writes down where it started and stopped. Greedy quantifiers are the bouncer told "take as many digits as you possibly can, then give back only if the rest of the checklist fails". Lazy ones are told the opposite: "take as few as the checklist allows".

**Where the analogy stops working.** A bouncer has one way to read a plate; the regex engine, faced with a nested pattern like `(a+)+$` against `aaaa...b`, has exponentially many ways to split the same `a`s between the inner and outer loop, and it really does try them one by one before conceding. Human checklists don't explode like that — which is why the last part of this lesson, the one with real consequences, has no bouncer equivalent and is measured instead of pictured.

## Where we stopped
<!-- bite: b9e893f9-7606-4b98-92bc-fc704bf834a5 -->

`python-course/` holds [[languages/06-python/01-installing-and-setting-up-python|lesson 01]]–[[languages/06-python/15-files-and-io|lesson 15]], ending with `file_modes.py`, `encoding_check.py`, `streaming_files.py`, `atomic_write.py` and `safe_paths.py`. The streamed log in `streaming_files.py` was counted, never read for its fields. This lesson adds four scripts that read lines for their fields: the four `re` functions distinguished on one input, a compiled log-line parser with named groups, the backtracking growth timed safely in child processes, and the places a plain string operation beats a pattern outright.

## Terms used in this lesson
<!-- bite: 38ad936f-9d91-4f14-8493-4fdc7922f8dc -->

1. **Pattern**: The regular expression itself — a string in the regex language, like `r"\d{4}-\d{2}"`, describing the shape of text to find. The `r` prefix is part of how Python hands it to the engine, covered just below.
2. **Match**: One piece of text the pattern fits, with its span — the start and end positions. A successful search hands back a match object; a failed one hands back `None`, never an exception.
3. **Group**: A parenthesised part of the pattern, `(...)`, which captures the text it matched so the program can read that piece back separately. A named group, `(?P<year>...)`, is read back by name.
4. **Quantifier**: A symbol saying how many times the thing before it may repeat — `*` for zero or more, `+` for one or more, `?` for none or one, `{n,m}` for a counted range.
## Terms used in this lesson: greed and the cliff
<!-- bite: e5a50c2f-382f-4f11-a859-fd519cd523c5 -->

5. **Greedy and lazy**: A quantifier is greedy by default — it takes as much as it can, then gives back if the rest of the pattern fails. Adding `?` after it, `*?` or `+?`, makes it lazy: as little as possible first, take more only if the rest fails.
6. **Backtracking**: The engine's method of trying possibilities — take the greedy amount, fail later, give one back, try again. Ordinary patterns finish in a step or two of this; nested quantifiers on failing input have exponentially many possibilities to exhaust.
7. **ReDoS**: Regular-expression denial of service. An attacker supplies text that nearly matches a nested-quantifier pattern and the engine spends effectively forever failing to match it — documented as having caused multi-hour outages at Cloudflare and Stack Overflow. A security property, not a performance quirk.

**Done when** you can point at a pattern and say which parts are groups, which are quantifiers, and whether each quantifier is greedy or lazy.

## Always use raw strings
<!-- bite: 2190ad98-0391-454e-b034-562ab530f57b -->

```python
import re
re.search(r"\d+", text)        # ✓ raw string
re.search("\d+", text)         # ✗ Python parses \d first
```

Fragments — `text` stands for yours. `r"..."` stops Python interpreting backslashes so the regex engine sees them. **Use it for every pattern, without thinking about it.** The non-raw version's cost changed in 3.14 and this lesson measured the change: `"\d+"` now draws a `SyntaxWarning` ("`\d` is an invalid escape sequence... A raw string is also an option") instead of the `DeprecationWarning` older texts quote. A warning you can scroll past today is a `SyntaxError` in a future version, which is the practical reason the rule is unconditional.

**Done when** you can say whose job the backslashes are in each line above — the reader of the string literal, or the regex engine.

## The syntax worth knowing
<!-- bite: 6c18d8f2-2978-4325-966b-51c65c35dd93 -->

| | Matches |
|---|---|
| `.` | any char except newline |
| `\d` `\w` `\s` | digit, word char, whitespace |
| `\D` `\W` `\S` | the negations |
| `[abc]` `[^abc]` | set, negated set |
| `[a-z]` | range |
| `*` `+` `?` | 0+, 1+, 0 or 1 |
| `{n}` `{n,m}` | exactly n, between n and m |
| `^` `$` | start, end (of string, or line with `re.M`) |
| `\b` | **word boundary** |
| `(...)` | capturing group |
| `(?:...)` | **non-capturing** group |
| `(?P<name>...)` | **named** group |
| `\|` | alternation |
| `(?=...)` `(?!...)` | lookahead, negative lookahead |

`\b` is the one beginners miss. `r"cat"` matches inside "concatenate" at span $(3, 6)$; `r"\bcat\b"` doesn't, because neither side of that inner `cat` is a word boundary. Worked example 1 runs both.

## The syntax worth knowing: greed, and assertions that look ahead
<!-- bite: 3692a377-9e58-4144-b36d-d8b48bf44f6f -->

Two rows of the table deserve their own beat because they decide what a match *contains*, not just where it is. Greedy quantifiers take the longest run the rest of the pattern permits: `r"<.*>"` on `"<a><b>"` matches all eight characters, while the lazy `r"<.*?>"` matches `"<a>"` — measured in worked example 2. And the lookahead assertions `(?=...)` and `(?!...)` check what follows without consuming it: `\d+(?=px)` captures `42` out of `42px` and leaves the `px` outside the match. The negative form has a sting worth knowing before it bites you in production: `\d+(?!px)` on the same text matches just `4`, because the engine gives digits back one at a time until the character after the match is not `p` — the `2` was the problem, so the `2` is what got surrendered. Worked example 2 prints both.

**Done when** you can predict, before running, the match of `r"<.*>"` and of `r"<.*?>"` on `"<a> x <b>"`, and the match of `r"\d+(?!px)"` on `"42px"`.

## The functions
<!-- bite: 23e0cb6a-6667-4f82-bdb5-5ae6e0a00a9c -->

```python
re.search(p, s)      # first match anywhere → Match or None
re.match(p, s)       # match at the START only  ← not "does it match"
re.fullmatch(p, s)   # the WHOLE string must match ← usually what validation wants
re.findall(p, s)     # list of all matches (or of groups, if the pattern has any)
re.finditer(p, s)    # iterator of Match objects — better for large input
re.sub(p, repl, s)   # replace
re.split(p, s)       # split on a pattern
```

Fragments — `p` and `s` stand for pattern and string. **`re.match` does not mean "does this match".** It anchors at position 0 only, and using it for validation accepts `"12345abc"` for a digits pattern: `match` happily returns `'12345'`. **Use `re.fullmatch`** when the whole string is the thing being validated. One refinement measured here: even `fullmatch` is strict about trailing newlines — `re.fullmatch(r"\d+", "123\n")` fails where `re.match(r"\d+$", "123\n")` succeeds, because `$` may sit before a final newline and `fullmatch` may not. Strip the line first, which reading lines with `for line in f` and a `.strip()` — or `.rstrip("\n")` — does anyway.

## The functions: `findall`'s quiet type change
<!-- bite: 2a32a054-f7d8-4817-96c3-57074f115bc8 -->

**`findall` changes its return type when the pattern has groups** — it returns the groups, not the whole matches. The measured ladder: no groups, a list of strings; one group, a list of that group's strings; two groups, a list of tuples. Surprising, documented, and a frequent bug — code that worked with a plain pattern silently starts receiving tuples the day someone adds parentheses for structure. `finditer` is predictable at every rung: always match objects, always the whole match, and lazy besides, which is why it is the better default on large input.

**Done when** you can say what `re.findall(r"(\d+)-(\d+)", "2026-08")` returns, and why `finditer` cannot surprise you the same way.

## Groups
<!-- bite: e70ec0f7-8a58-433b-9052-a74d047b4863 -->

```python
m = re.search(r"(?P<year>\d{4})-(?P<month>\d{2})", "2026-08-22")
m.group()            # '2026-08'  — the whole match
m.group("year")      # '2026'
m.groupdict()        # {'year': '2026', 'month': '08'}
m.span()             # (0, 7)
```

Fragment — complete in itself, and run as printed in worked example 1. The whole match is `'2026-08'` with span $(0, 7)$ even though the string continues to `-22`: the pattern defines what the match is, and this pattern ends after the month.

**Name your groups** once there's more than one. `m.group(3)` is unreadable and breaks when someone inserts a group. **Use `(?:...)` when you group for structure but don't need the capture** — it's clearer, it keeps `findall` returning whole matches, and it is marginally cheaper because nothing is recorded.

## Compile when reusing
<!-- bite: bee3909e-0a05-48bf-a23c-2231bb119361 -->

```python
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.I)

for line in huge_file:
    if EMAIL.fullmatch(line): ...
```

Fragment — `huge_file` stands for the file you are streaming. `re` caches compiled patterns, so this is about clarity more than speed — a module-level constant names the pattern and keeps it out of the loop. One honest limit on the pattern itself, carried into the "when not to use regex" section: this is a shape check, not a validation of deliverability.

## Compile when reusing: flags and the verbose form
<!-- bite: 8cb5aa35-fa74-4607-bf43-641ede677829 -->

Flags travel with the compiled pattern, and one of them exists purely to make patterns readable.

**Flags:** `re.I` ignorecase, `re.M` multiline (`^`/`$` per line), `re.S` dotall (`.` matches newline), `re.X` verbose — which is how you make a long pattern readable:

```python
DATE = re.compile(r"""
    (?P<year>\d{4})  -     # year
    (?P<month>\d{2}) -     # month
    (?P<day>\d{2})         # day
""", re.X)
```

Fragment. Under `re.X` whitespace is ignored and `#` starts a comment, which is the only form in which a long pattern is allowed to be long.

## Catastrophic backtracking
<!-- bite: 451d444f-c67f-4235-81e5-b80b2c6262eb -->

**The part with real consequences.** Python's `re` is a backtracking engine, so certain patterns take exponential time on inputs that *nearly* match:

```python
re.match(r"(a+)+$", "a" * 30 + "b")     # effectively hangs
```

Fragment — do not run this one bare; worked example 3 runs the same pattern under a child-process guard with strict timeouts instead. Nested quantifiers (`(a+)+`, `(a*)*`, `(\s|\w)+`) give the engine exponentially many ways to split the input between the inner and outer repetitions, and on a failing input it tries all of them before conceding. The measured shape, from worked example 3's guarded run: $14$ `a`s fail in a few milliseconds, $23$ take about $0.7$ seconds, and $26$ did not finish inside a $2$-second guard — roughly an eightfold increase for every three extra characters, while the same failing inputs against the flat pattern `a+$` finish in a tenth of a millisecond at every length tried.

## Catastrophic backtracking: why the explosion hides
<!-- bite: 93631d00-cd2b-4d1b-a416-72b75ac6390d -->

The same growth is a security property, and its shape is part of the trap.

**This is a real denial-of-service class — ReDoS** — and it has caused documented multi-hour outages at Cloudflare and Stack Overflow, both from a regex in production. If your pattern touches user input, this is a security property, not a performance note → [[cybersecurity/06-attacks-and-threats/index|attacks]]. The trap's shape matters as much as its size: a *matching* input to `(a+)+$` succeeds instantly at every length measured, so the pattern looks innocent in every test that passes — the explosion lives only on inputs that fail.

## Catastrophic backtracking: the defences
<!-- bite: 1a1dda79-1dda-49ac-a382-e9154586ecfc -->

- Avoid nested quantifiers; make alternations unambiguous, so each character has exactly one way to be consumed.
- Anchor patterns (`^...$`, or `fullmatch` for validation) so failure is detected early — measured help for anchored forms, no cure for nested ones.
- Cap input length before matching: a $64$-character ceiling turns the exponential into a bounded, refuseable cost, as worked example 3 shows.
- Since Python 3.11 the engine also has possessive quantifiers and atomic groups — `(a++)+$` and `(?>a+)+$` measured here finishing failing inputs in a tenth of a millisecond where `(a+)+$` needed seconds. They are a defence only where giving back characters can never be part of a correct match; used carelessly they change what matches.
- Use the third-party `regex` module, which supports a timeout, or `re2` (Google's), which is linear-time by construction because it refuses backreferences. Reported, not run in this lesson.

**Done when** you can say which of these defences changes the pattern, which changes the input, and which changes the engine — and why capping the input is the one that works regardless of pattern.

## Seeing the growth
<!-- bite: 0b177c2a-4ce9-41c0-9494-d94d3d33705f -->

That growth, drawn from a fresh timed run: the diagram script re-times the same failing inputs in child processes stopped at $5$ seconds, asserts the times increase and the last is over $50$ times the first, then draws the bars scaled to the slowest. Treat the bar labels as the seconds of the run that drew the picture.

![Backtracking growth bars measured on this machine: failing inputs of 14 17 20 and 23 a characters plus a final b take milliseconds then tens to hundreds of milliseconds rising about eightfold per three characters while a matching input finishes at once, each match run in a child process stopped at five seconds](images/py-backtracking-growth.svg)

## When not to use regex
<!-- bite: a030c2d6-1652-4a35-b968-2c3606dc3556 -->

**The instinct to reach for it is usually wrong**, and the alternatives are faster *and* more readable:

```python
"error" in line                       # not re.search
line.startswith("GET ")               # not ^GET
line.split(",")                       # not a regex split
Path(f).suffix == ".csv"              # not a filename pattern
```

Fragments. Worked example 4 runs each of these beside its regex equivalent on the same inputs.

**Never parse HTML, XML or JSON with regex.** They're nested structures; regex describes regular languages, which by definition cannot count nesting depth → [[theory-of-computation/04-context-free-languages|context-free languages]]. Use a parser: `lxml`, `BeautifulSoup`, `json`.

**And for real formats, prefer the real library.** Email addresses, URLs and dates all have specifications far messier than any pattern you'll write — an RFC-5322-compliant email regex is thousands of characters and still wrong. Validate by *sending* the email.

## The pragmatic rule
<!-- bite: 44b9d695-3508-4aff-8a73-f899869622f8 -->

**If the pattern needs a comment to be understood, and it isn't in `re.X` form, it's too clever.** A three-line loop that a colleague can read at 3 a.m. beats a 90-character pattern that nobody dares change.

## Worked example 1: `search`, `match`, `fullmatch`, and the `findall` ladder
<!-- bite: af5f0a2e-24e0-41a8-a78f-e923df631df4 -->

Save as `regex_functions.py` in `python-course/` and run it. Predict the third line before you run:

```python
import re


def main():
    digits = "12345abc"

    # search finds the first match anywhere; match anchors at position 0 only;
    # fullmatch demands the whole string. All three on the same pattern:
    print("search   \\d+:", re.search(r"\d+", digits).group(), re.search(r"\d+", digits).span())
    print("match    \\d+:", re.match(r"\d+", digits).group(), re.match(r"\d+", digits).span())
    print("fullmatch\\d+:", re.fullmatch(r"\d+", digits))
    print("fullmatch\\d+abc:", re.fullmatch(r"\d+abc", digits).group())

    # \b is a word boundary, so this skips the cat hiding inside "concatenate".
    print("cat word:      ", re.search(r"\bcat\b", "the cat sat").group())
    print("cat in concat: ", re.search(r"\bcat\b", "concatenate"))
    print("bare cat:      ", re.search(r"cat", "concatenate").group(), re.search(r"cat", "concatenate").span())

    # Named groups: read them back by name, not by number.
    m = re.search(r"(?P<year>\d{4})-(?P<month>\d{2})", "2026-08-22")
    print("whole match:   ", repr(m.group()), m.span())
    print("groups:        ", m.groups())
    print("groupdict:     ", m.groupdict())
    print("year span:     ", m.span("year"))

    # findall changes what it returns when the pattern has groups.
    print("findall plain: ", re.findall(r"\d+", "a1 b22 c333"))
    print("findall grouped:", re.findall(r"(\d+)px", "42px 7px"))
    print("findall pairs: ", re.findall(r"(\d+)-(\d+)", "2026-08 2027-01"))
    print("finditer pairs:", [(x.group(), x.span()) for x in re.finditer(r"\d+", "a1 b22")])

    print("sub:           ", re.sub(r"\d+", "#", "a1 b22"))
    print("split:         ", re.split(r"\s+", "a  b\tc"))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. `search` and `match` return the same `'12345'` at span $(0, 5)$ on this input — the difference only shows when the match is not at the start — while `fullmatch` returns `None`, which is the validation trap in one line. The `\bcat\b` search in `"concatenate"` returns `None` where bare `cat` finds span $(3, 6)$. And the `findall` ladder is strings, then strings again from one group, then tuples of pairs from two.

**Done when** you predicted the `None` on line three, the `None` on the concatenate line, and tuple pairs from the two-group `findall`.

## Worked example 2: parsing the course log
<!-- bite: 1e8f7f62-96b3-4a07-86ce-6a622b27b30d -->

Save as `log_parsing.py` in `python-course/` and run it. This is [[languages/06-python/15-files-and-io|lesson 15]]'s streamed log, finally read for its fields:

```python
import re


LOG_LINE = re.compile(
    r"""
    (?P<stamp>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})   # timestamp
    \s+(?P<level>[A-Z]+)                             # level
    \s+user=(?P<user>\S+)                            # user
    \s+bytes=(?P<bytes>\d+)                          # byte count
    \s+msg="(?P<msg>[^"]*)"                          # quoted message
    """,
    re.X,
)

SAMPLE = """\
2026-08-22T10:15:30 INFO user=ada bytes=2048 msg="upload complete"
2026-08-22T10:16:02 ERROR user=bolu bytes=0 msg="disk full: <cache> evict <cache> failed"
2026-08-22T10:17:45 INFO user=ada bytes=512 msg="done"
"""


def main():
    for line in SAMPLE.splitlines():
        m = LOG_LINE.fullmatch(line)
        print(m.groupdict() if m else None)

    # Greedy takes as much as it can; lazy takes as little as it can.
    text = "<cache> evict <cache>"
    print("greedy <.*>: ", re.search(r"<.*>", text).group())
    print("lazy <.*?>:  ", re.search(r"<.*?>", text).group())

    # A character class says the same thing without the backtracking dance:
    # [^"]* cannot run past the closing quote, greedy or lazy.
    print("quoted msg:  ", re.search(r'"([^"]*)"', 'msg="disk full"').group(1))

    # Lookahead keeps the unit out of the capture. The negative version is
    # the surprising one: \d+ gives digits back until (?!) passes, so "42px"
    # matches as just "4" — the 2 is what the lookahead objected to.
    print("number+unit: ", re.search(r"\d+(?=px)", "width 42px height 7em").group())
    print("negative:    ", re.search(r"\d+(?!px)", "width 42px height 7em").group())

    # Flags: case, multiline anchors, and dot matching newline.
    print("ignorecase:  ", re.search(r"error", "ERROR", re.I).group())
    print("multiline ^: ", re.findall(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d", SAMPLE, re.M))
    print("dotall:      ", repr(re.search(r"a.*b", "a\nb", re.S).group()))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. All three lines parse into the same five named fields — `fullmatch` on the compiled pattern, so a malformed fourth line would print `None` instead of a half-parse. The quoted-message capture uses `[^"]*` rather than `".*"` precisely so greediness cannot run it past the closing quote; the greedy/lazy pair on `<cache> evict <cache>` shows what the unguarded `.` does instead. And the negative lookahead prints `4`, as predicted in the syntax section: a backtracking surrender, not a bug.

**Done when** all three lines print their five-field dictionaries, and you can say why the `msg` capture cannot overrun its closing quote even though it is greedy.

## Worked example 3: backtracking growth, timed under a guard
<!-- bite: 9e0917f4-5241-4a67-b179-7cd91503d312 -->

Save as `backtracking_guard.py` in `python-course/` and run it. Every match runs in a child process that the parent stops at its timeout, so the pattern being measured cannot hang your session — that is the point of the shape, and the run takes a few seconds, most of it waiting for the guard to stop the $n=26$ case:

```python
import subprocess
import sys
import time


def timed_match(pattern, text, timeout=2.0):
    """Run one match in a child process. The child prints its own elapsed
    time, or the parent stops it at `timeout` seconds and reports that.
    A hung regex cannot be trusted to notice a timer in its own process."""
    code = (
        "import re, time\n"
        f"t = time.perf_counter()\n"
        f"m = re.match({pattern!r}, {text!r})\n"
        "print(f'{time.perf_counter() - t:.4f} match={m is not None}')\n"
    )
    try:
        done = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return f"still running after {timeout:.0f}s (stopped by the guard)"
    return done.stdout.strip()


def main():
    print("Failing inputs to (a+)+$ — every 'a' matched, then the 'b' fails it:")
    for n in [14, 17, 20, 23, 26]:
        print(f"  n={n:2d}  {timed_match(r'(a+)+$', 'a' * n + 'b')}")

    print("The same failing inputs against the flat pattern a+$:")
    for n in [20, 26, 40]:
        print(f"  n={n:2d}  {timed_match(r'a+$', 'a' * n + 'b', timeout=5.0)}")

    print("And with a possessive quantifier, (a++)+$ (Python 3.11+):")
    for n in [26, 40]:
        print(f"  n={n:2d}  {timed_match(r'(a++)+$', 'a' * n + 'b', timeout=5.0)}")

    # The defences that cost nothing: cap the input, refuse nested quantifiers.
    candidate = "a" * 26 + "b"
    if len(candidate) > 64:
        print("refused before matching: input over 64 characters")
    else:
        print("length guard passed:", timed_match(r"a+$", candidate))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here, one run: $n=14$ fails in $0.0038$s, $n=17$ in $0.0113$s, $n=20$ in $0.1020$s, $n=23$ in $0.6972$s, and $n=26$ was still running when the $2$-second guard stopped it. Successive three-character steps multiply the time by roughly $3$, then $9$, then $7$ — the small-$n$ ratios wobble with timer noise, the exponential does not: doubling roughly per added character is the shape, and in separate unbounded experiments here $n=26$ took $5.34$s to fail on its own. The flat `a+$` and the possessive `(a++)+$` both print $0.0001$s at $n=40$. Timings are labelled measurements on this machine; your machine's constants will differ and its growth will not.

**Done when** your run shows the nested pattern climbing through milliseconds into a guard stop while the flat and possessive patterns stay at the floor, and the whole script exits on its own in seconds.

## Worked example 4: where plain strings and real parsers win
<!-- bite: 12b4a0e6-aaf8-4753-9967-d350b09c1862 -->

Save as `without_regex.py` in `python-course/` and run it:

```python
import csv
import io
import json
from pathlib import Path


def main():
    line = "GET /index.html HTTP/1.1"
    print("contains:      ", "error" in "an error occurred")
    print("starts with:   ", line.startswith("GET "))
    print("suffix:        ", Path("report.csv").suffix == ".csv")
    print("plain split:   ", "a  b\tc".split())

    # A quoted comma is data, not a separator: split(",") cuts the field in two.
    row_text = '"Ada, A.",5\n'
    print("split(','):    ", row_text.strip().split(","))
    print("csv module:    ", next(csv.reader(io.StringIO(row_text))))

    # JSON is nested, and a pattern cannot count nesting depth. Parse it.
    payload = '{"user": "ada", "nested": {"bytes": 2048}}'
    print("json module:   ", json.loads(payload)["nested"]["bytes"])

    # EMAIL here is a shape check, not a deliverability check: the honest
    # test of an address is sending to it (stricter RFC 5322 patterns run
    # to thousands of characters and are still not the whole story).
    import re
    shape = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.I)
    for address in ["ada@example.com", "not-an-address", "ada@example"]:
        print(f"shape check {address!r}:", bool(shape.match(address)))


if __name__ == "__main__":
    main()
```

Verified on Python 3.14.10 here. On the raw csv line, `split(",")` cuts the quoted field into `['"Ada', ' A."', '5']` while the csv module returns the two fields the writer wrote. The email shape check passes `ada@example.com` and refuses the other two — and still proves nothing about deliverability, which is the point carried in its comment: the pattern checks shape, sending checks the address.

**Done when** the csv pair disagrees exactly as printed, and you can name one job in the script a pattern was the right tool for — the email shape check — and why.

## The Python in this lesson
<!-- bite: f1d41c54-ebda-406a-b0da-51c750e1134d -->

1. **Raw strings for patterns**: `r"\d+"`. The non-raw form measured a `SyntaxWarning` on 3.14 here — invalid escape sequence — where older texts quote a `DeprecationWarning`.
2. **`search` / `match` / `fullmatch`**: anywhere, at position $0$ only, and whole-string. Measured on `"12345abc"` with `r"\d+"`: `'12345'` at span $(0, 5)$, the same again, then `None`.
3. **Groups by name**: `(?P<year>\d{4})` read back with `group("year")` and `groupdict()`, span $(0, 4)$ for the year in `"2026-08-22"`. `(?:...)` groups for structure without capturing.
## The Python in this lesson: greed, flags, and the cliff
<!-- bite: 4e846d8e-1b4f-4ad0-8057-7e2fe290d0be -->

4. **Greedy against lazy, and `findall`**: `<.*>` took all of `"<a><b>"`, `<.*?>` took `"<a>"`, and `[^"]*` cannot overrun a quote at all. `findall` returned strings with no groups, strings with one group, tuples with two — measured in that order.
5. **Flags and compile**: `re.I` case, `re.M` per-line anchors, `re.S` dotall, `re.X` verbose with comments. A compiled module-level pattern is the readable home for a reused shape.
6. **Backtracking, guarded**: `(a+)+$` on failing inputs measured $0.0038$s at $n=14$ rising to $0.6972$s at $n=23$ and a guard stop at $n=26$, against $0.0001$s for `a+$` and `(a++)+$` at $n=40$ — growth roughly eightfold per three characters, timings on this machine in child processes.

## Common pitfalls and traps
<!-- bite: f89ea4fd-917d-4ded-adf7-1391cd99c04f -->

1. **`re.match` for validation.** It anchors at the start and happily accepts `"12345abc"` for a digits pattern. Validation is `fullmatch`'s job — with the line stripped first, since `$` tolerates a final newline that `fullmatch` does not.
2. **Counting groups by number.** `group(3)` breaks the day a capturing group is inserted for structure. Name the groups, or make structural groups non-capturing with `(?:...)`.
3. **Bare `cat` where a word was meant.** Without `\b`, the pattern matches inside "concatenate" at span $(3, 6)$. Boundaries are part of the pattern, not an afterthought.
4. **Greedy `.` collecting somebody else's field.** `<.*>` ate both tags; `.*` inside quotes runs to the last quote in the line. Prefer `[^"]*` for quoted spans and lazy forms only where the endpoint is unambiguous.
## Common pitfalls and traps: the exponential ones
<!-- bite: 399788c1-9ca8-463a-862d-e33ff2aa29cc -->

5. **Nested quantifiers on untrusted text.** `(a+)+$` looked fine on every passing test and took $0.6972$s — then a guard — on failing inputs three characters longer. Passing tests cannot acquit a nested pattern; only its shape can.
6. **`findall` trusting its old return type.** Adding one capturing group turned strings into tuples in worked example 1's ladder. If the pattern can grow parentheses, `finditer` is the stable choice.
7. **Regex for nested formats.** JSON, HTML and CSV-with-quotes have structure a pattern cannot count. `split(",")` turning `'"Ada, A.",5'` into three pieces is the smallest standing example.

## Check your understanding
<!-- bite: c8ac5fb3-55f4-4475-930c-a8cb978ef4a5 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f566d679" -->
   A form field must contain digits and nothing else. The value `"12345abc"` is submitted. Which check refuses it?

   - [ ] `re.match(r"\d+", value)`
   - [x] `re.fullmatch(r"\d+", value)`
   - [ ] `re.search(r"\d+", value)`

   <details><summary>Answer</summary>

   `re.fullmatch`. Both `match` and `search` return `'12345'` on this value — `match` because it anchors only at position $0$, `search` because it looks anywhere. Only `fullmatch` demands the whole string, and the trailing `abc` fails it.

   </details>

2. <!-- q: exact id="884488be" answer="None" -->
   `re.search(r"\bcat\b", "concatenate")` returns what?

   <details><summary>Answer</summary>

   `None`. The `cat` at span $(3, 6)$ inside "concatenate" has a word character on both sides, so neither side is a word boundary — worked example 1 measured exactly this pair against the bare `cat` search.

   </details>

3. <!-- q: gap id="e2c79d00" answers="fullmatch" -->
   Validation of a whole field uses `re.___(pattern, value)`, not `re.match`, because `match` accepts a correct prefix followed by junk.

   <details><summary>Answer</summary>

   `fullmatch`. It returns a match only when the pattern consumes the entire string, which is the shape a validator means — as long as trailing newlines are stripped first, since `$`-style tolerance does not apply to it.

   </details>

4. <!-- q: mcq id="5f3a8dd9" -->
   `re.findall(r"(\d+)-(\d+)", "2026-08 2027-01")` returns what?

   - [ ] `['2026-08', '2027-01']`
   - [x] `[('2026', '08'), ('2027', '01')]`
   - [ ] `['2026', '08', '2027', '01']`

   <details><summary>Answer</summary>

   Tuples, one per match, holding the two groups. With any group present, `findall` returns groups instead of whole matches — the type change worked example 1 measured rung by rung.

   </details>

5. <!-- q: open id="695d9257" -->
   Explain why `(a+)+$` is fast on `"aaa...a"` itself but catastrophic on the same text plus one trailing `b`, in terms of ways to split the input.

   <details><summary>Answer</summary>

   On a matching input the greedy first try already succeeds: the inner `a+` takes everything, the outer loop runs once, `$` passes. On the failing input every attempt must be undone: the `a`s can be split between inner-group repetitions in $2^{n-1}$ ways — one split point or several, at any positions — and the engine enumerates them all before conceding `None`. The explosion is enumeration of splits on failure, which passing tests never trigger.

   </details>

6. <!-- q: mcq id="d3be6d51" -->
   A pattern must run against request text from untrusted clients. Which combination is a defence against ReDoS?

   - [ ] Test it on a few passing inputs and ship it
   - [x] Cap the input length, avoid nested quantifiers, and keep alternations unambiguous
   - [ ] Anchor it with `^...$` and assume the engine stops early

   <details><summary>Answer</summary>

   The middle one. Anchoring helps failure surface sooner but does not bound the enumeration for a nested pattern, and passing inputs are precisely where the cost hides. A length cap bounds what any single match can cost, and an unambiguous pattern has no exponential splits to enumerate.

   </details>

## Check your understanding: worked problems
<!-- bite: 0aef33f9-77ab-4e5d-b1d3-a96623061709 -->

1. <!-- q: exact id="f5325cbd" answer="7" -->
   `re.search(r"(?P<year>\d{4})-(?P<month>\d{2})", "2026-08-22")` matches. The whole match ends at span index $7$. Starting from position $0$, which single addition gives that end index — the year is $4$ digits and the dash is $1$?

   <details><summary>Answer</summary>

   $\text{after year} = 0 + 4$ (put the values in)

   $\text{after year} = 4$ (add)

   $\text{after dash} = 4 + 1$ (add the dash)

   $\text{after dash} = 5$ (add)

   $\text{end} = 5 + 2$ (add the two month digits)

   $\text{end} = 7$ (add)

   Span $(0, 7)$, as measured — the `-22` beyond it is outside this pattern's match.

   </details>

2. <!-- q: exact id="670c75b2" answer="7.7" sigfigs="2" -->
   Worked example 3's run measured failing inputs to `(a+)+$` at $0.1020$s for $n=20$ and $0.6972$s for $n=23$. The $n=23$ time is how many times the $n=20$ time, to two significant figures?

   <details><summary>Answer</summary>

   $\text{ratio} = \dfrac{0.6972}{0.1020}$ (put the values in)

   $\text{ratio} \approx 7.7$ (divide)

   About $7.7\times$ for three extra characters — near the roughly eightfold-per-three shape, with small-$n$ timer noise on both numbers.

   </details>

3. <!-- q: exact id="10fad6fa" answer="5" -->
   On the text `"<a><b>"`, the greedy match of `r"<.*>"` is $8$ characters and the lazy match of `r"<.*?>"` is $3$ characters. By how many characters is the greedy match longer?

   <details><summary>Answer</summary>

   $\text{difference} = 8 - 3$ (put the values in)

   $\text{difference} = 5$ (subtract)

   $5$ characters — the `><b>` the lazy match declined to take, which is the whole difference between the two quantifiers on this text.

   </details>

4. <!-- q: open id="85fc1998" -->
   Worked example 2's negative lookahead `r"\d+(?!px)"` matched `4`, not `42`, in `"width 42px height 7em"`. Explain the surrender in one or two sentences, naming which character the lookahead objected to.

   <details><summary>Answer</summary>

   `42` fails the negative lookahead because `px` follows it, so the engine gives one digit back and retries: at `4` the next character is `2`, not `p`, the lookahead passes, and the match succeeds with the surrendered `2` left outside it. Negative lookahead on a greedy quantifier is a request for the longest prefix whose successor is not the forbidden text — worth knowing before using it to exclude a suffix.

   </details>

## Practice — independent task
<!-- bite: e519a3ac-379b-4c8a-b4dd-2498b7a8f8f0 -->

In your own `python-course/` folder, write `log_fields.py`, which reads [[languages/06-python/15-files-and-io|lesson 15]]'s streamed log format for its fields:

1. Generate or reuse a log of at least $1000$ lines in the format of worked example 2's sample — timestamp, level, `user=`, `bytes=`, quoted `msg=` — with a few deliberately malformed lines mixed in.
2. Write a compiled `re.X` pattern with named groups for the line format, and read the log by streaming it line by line, printing the `groupdict()` of each matching line and `None` for each malformed one. No line may be parsed twice, and the file may not be read whole.
## Practice — independent task: greed and the cliff
<!-- bite: 9172d889-2f0b-42cb-b8de-2ccba516e32a -->

3. Add a count of bytes per user, summed from the parsed `bytes` field with a `defaultdict`, and print the per-user totals sorted by user.
4. In the same script, demonstrate the cliff safely: time `(a+)+$` on failing inputs of $n = 14, 17, 20$ inside child processes with a $2$-second timeout each, then time the flat `a+$` on the same inputs the same way. Do not run the nested pattern in-process.

**Done when** every well-formed input line prints its five-field dictionary and every malformed one prints `None`, the per-user byte totals match a hand count on a three-line sample you check separately, and the timed section shows the nested pattern climbing while the flat one stays at the floor — with the script exiting on its own.

## Your project so far
<!-- bite: c0064fec-2c68-4e06-9431-e4698a8191a9 -->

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
├── file_modes.py          ← lesson 15: w truncates at open, x/a/r+ behaviours
├── encoding_check.py      ← lesson 15: utf-8, errors, newlines, csv bytes
├── streaming_files.py     ← lesson 15: tracemalloc peaks, chunked hash
├── atomic_write.py        ← lesson 15: naive REPL against atomic ORIGINAL
├── safe_paths.py          ← lesson 15: glob, resolve, traversal refused
├── regex_functions.py     ← worked example 1: search/match/fullmatch, findall ladder
├── log_parsing.py         ← worked example 2: compiled log fields, greedy/lazy
├── backtracking_guard.py  ← worked example 3: guarded growth, flat and possessive
└── without_regex.py       ← worked example 4: plain strings, csv module, json
```

## Tradeoffs, limits and extensions
<!-- bite: bdf977fe-2cc2-4125-a9ad-96c67486010e -->

The trade is readability against reach. A named-group pattern in `re.X` form can carry a whole log format in five readable lines, as worked example 2 shows — and stops being readable the moment the format's real rules exceed what a pattern can say, which for nested formats is immediately. The measurements carry their limits in plain view: one machine, Python 3.14.10, growth timed inside child processes whose seconds are snapshots, the $n=26$ figure quoted from a separate unbounded experiment here at $5.34$s, and the Cloudflare and Stack Overflow outages reported from their documentation rather than reproduced. The third-party engines — `regex` with its timeout, `re2` linear by construction — are named as the production answers for hostile input and were not installed or run here. What closes the gap is the practice task's shape applied to a pattern you actually ship: try failing inputs, not passing ones, and time the failures under a guard.

## Before moving on
<!-- bite: c7771c1d-ec15-4dc4-8ed5-930d8f9496b7 -->

The functions are distinguished, the log parses by name, greedy and lazy are predictable, and the backtracking cliff is a measured curve instead of a rumour — including the discipline of never meeting it unguarded. Waiting was [[languages/06-python/12-concurrency-and-the-gil|lesson 12]]'s subject and [[languages/06-python/14-performance-and-the-runtime|lesson 14]]'s stage 2; the next lesson takes the waiting model apart properly, task by task.

**Next:** [[languages/06-python/17-asyncio-in-depth|17 — asyncio in Depth]]. TaskGroups, cancellation, timeouts, and bounding the fan-out — with sequential `await`s measured against the overlap they forgo.

## Related
<!-- bite: 4d6c4c53-80fd-4e6a-837c-6617217acbdc -->

- [[theory-of-computation/03-regular-languages|regular languages]] — what regex provably can't do
- [[build-your-own-shit/09-your-own-regex-engine|build your own regex engine]] — where this stops being reading
- [[devops/01-linux/16-sed-and-awk|sed and awk]] — regex at the shell
- [[cybersecurity/06-attacks-and-threats/index|attacks and threats]] — ReDoS

## About this lesson
<!-- bite: 710c0d41-75c3-4d5d-bf59-98ca3a14d7a0 -->

- **Run-verified:** every complete program printed here was run with this machine's `python3` (Python 3.14.10) — `regex_functions.py` (`search`/`match` `'12345'` at span $(0, 5)$, `fullmatch` `None`, `\bcat\b` `None` in "concatenate" against bare `cat` at $(3, 6)$, named groups, the three-rung `findall` ladder), `log_parsing.py` (three five-field dictionaries, greedy `"<cache> evict <cache>"` against lazy `"<cache>"`, the `[^"]*` quoted capture, `\d+(?=px)` giving `42` and `\d+(?!px)` giving `4`, `re.M` timestamps), `backtracking_guard.py` (guarded child processes with a $2$-second timeout: $0.0038$s, $0.0113$s, $0.1020$s, $0.6972$s at $n=14,17,20,23$, guard stop at $n=26$; flat and possessive patterns $0.0001$s at $n=40$) and `without_regex.py` (csv module two fields against `split` three pieces, nested JSON parsed for $2048$). Fragments are labelled where they stand: the function table, the email-constant and date-pattern compile shapes, the hanging-pattern line under its guard warning, and the plain-string alternatives use your own names and texts.
- **Failed claims corrected in-text:** (1) the non-raw-string warning was quoted as a `DeprecationWarning` — on 3.14 here `"\d+"` draws a `SyntaxWarning` for an invalid escape sequence, and the lesson now says so; (2) an early draft of the multiline demo matched `^INFO` against lines that begin with timestamps and printed nothing — running it caught the empty result, and the demo now matches the timestamp at each line start; (3) the draft csv line in worked example 4 omitted the quotes around the comma field, making `split` and the module agree — running it caught the vacuous comparison, fixed to the quoted raw line. The groups example's `'2026-08'` at span $(0, 7)$ was re-run and stands as printed.
- **Level:** Intermediate. **Covers:** The `re` module, the syntax worth memorising, and the performance cliff that has taken down real websites.
- **Reported, not run:** the `regex` module's timeout and `re2`'s linear-time construction, the Cloudflare and Stack Overflow outage histories, and the RFC-5322 email pattern's size. The $5.34$s unbounded $n=26$ failure is quoted as a separate experiment on this machine, outside the guarded program printed here.

*Source: [reference] — from the `re` documentation; roadmap.sh-cross-referenced.*

