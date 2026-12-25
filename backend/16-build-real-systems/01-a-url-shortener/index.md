---
id: 2daf522d-410b-4bd6-b3ad-1db5178266f6
---

# A URL Shortener: Short Links for the Menu

**A URL shortener turns a long link into a short code and sends anyone who opens the code to the long link; the hard parts are making codes that never collide, answering millions of redirects quickly from a cache, and counting clicks without making every redirect wait for a database write.**

## What the system must do
<!-- bite: b5192748-63e7-45be-90e2-00e1594a81b4 -->

Mama Put prints menu links on flyers and sends them in texts: `mamaput.example/menu/yaba/lunch?promo=dec`, too long for an SMS and too ugly for paper. The shortener makes `mpt.ng/4dXa` and sends anyone who opens it to the long one.

**Must do**: create a short code for a link; redirect the code to the link; count clicks per link. **Must be**: fast to redirect (it's in front of every flyer), never sending a code to the wrong link, and never usable to send people somewhere dangerous. **Scale**, for a year of Mama Put's campaigns: about 10,000 new links a month and 100 redirects a second at a busy lunchtime, with a few links (today's promo) taking most of the clicks.

This lesson designs it, builds its core against PostgreSQL, and measures the three things that matter: collisions, the cache, and click counting.

## Before you start
<!-- bite: a40894ca-3fa4-4f3a-8d30-a8634377bacf -->

You should have finished [[backend/15-testing-and-hardening/index|section 15]]. This lesson uses [[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]], [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]] and [[backend/15-testing-and-hardening/09-breaking-it-input/index|Breaking It: Input]].

After this lesson you will be able to:

1. Turn requirements into rough numbers: storage, reads per second, cache size.
2. Generate short codes that can't collide, and explain why random ones do.
3. Serve redirects from a cache sized by how skewed the traffic is.
4. Count clicks in batches, and say what a crash can lose.

## Where we stopped
<!-- bite: ee394973-3ec6-492e-9299-1a4636afae33 -->

Sections 01 to 15 built and tested Mama Put piece by piece. This section designs whole features. Today `shortener.ts` holds the schema, base 62 encoding, the URL check, link creation, a small cache and a batched click counter.

## Think of it like this
<!-- bite: 41076b09-0cb6-461c-aa37-dd7267c455d3 -->

Mama Put's menu board is too long to shout across the market. So she gives each page a number: "page 1,207". Customers shout "1,207!" and the runner fetches that page. Numbers given out in order, one after another, can never clash; numbers picked out of a hat clash sooner than you'd think.

The runner keeps the twenty most-asked-for pages on a clipboard instead of walking to the shelf every time. And instead of walking to the office to tick a box every time someone asks, she keeps a tally on her hand and writes it in the book once an hour.

**Where the picture stops working.** If the runner falls asleep before writing her tally down, those ticks are gone. That's the trade the click counter makes.

## Terms used in this lesson
<!-- bite: c65818e1-73be-43dc-98e1-c2a5abe35e2b -->

1. **Short code**: This is the few characters after the domain, such as `4dXa`, that stand for a long link.
2. **Base 62**: This is writing numbers with 62 symbols (0–9, a–z, A–Z), so large numbers fit in few characters.
3. **Birthday problem**: This is how quickly random picks repeat: among $n$ random codes from $N$ possible, about $\frac{n^2}{2N}$ pairs collide.
4. **Zipf distribution**: This is popularity where the $k$-th most popular item is used about $\frac{1}{k}$ as often as the first, so a few items get most of the use.
5. **301 and 302**: These are permanent and temporary redirects. Browsers remember a 301 and may skip the shortener next time, so its clicks go uncounted.

## The numbers
<!-- bite: 526fa1a6-5e28-423f-afc3-99deeb3c613f -->

Rough sums decide the design before any code. Links: 10,000 a month is 120,000 a year; each row is about 200 bytes, so about 24 MB a year, nothing for PostgreSQL. Codes: 62 symbols, so 4 characters give $62^4 \approx 14.8$ million codes and 5 give about 916 million, decades of links. Reads: 100 redirects a second is small for one server, but every one waits for a lookup, so lookups should come from memory. Writes: one click per redirect is 100 writes a second to a handful of hot rows, which is where the contention would be.

![The design: create writes a row with a code from the sequence; redirect reads the cache, then PostgreSQL on a miss, answers 302 and counts the click in memory; a flush writes the counts every second](../../images/br-shortener.svg)

## Step 1: the core
<!-- bite: d112b6cc-344c-4d39-b3b9-bf0d8f049536 -->

Create `shortener.ts`:

```ts
import type pg from "pg";

export const schema = `
  CREATE TABLE links (
    id         bigint PRIMARY KEY,                   -- from the sequence; the code is this number in base 62
    code       text NOT NULL UNIQUE,
    url        text NOT NULL,
    clicks     bigint NOT NULL DEFAULT 0,
    created_at timestamptz NOT NULL DEFAULT now()
  );
  -- Start past 62^3, so every code has at least 4 characters and the first links don't look guessable.
  CREATE SEQUENCE link_ids START 238328;`;

// Base 62: digits, then a-z, then A-Z. A number becomes a short code, and back, with no table and no collisions.
const ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ";
export function encode(n: bigint) {
  let s = "";
  do { s = ALPHABET[Number(n % 62n)] + s; n /= 62n; } while (n > 0n);
  return s;
}
export function decode(s: string) {
  return [...s].reduce((n, ch) => n * 62n + BigInt(ALPHABET.indexOf(ch)), 0n);
}

// Only http and https links, and never to the shortener itself (a short link to a short link can loop).
export function safeUrl(url: string, ownHost: string) {
  try {
    const u = new URL(url);
    return (u.protocol === "https:" || u.protocol === "http:") && u.hostname !== ownHost;
  } catch { return false; }
}

export async function createLink(db: pg.Pool, url: string, ownHost = "mpt.ng") {
  if (!safeUrl(url, ownHost)) throw new Error("only http(s) links to other sites");
  const { rows: [{ id }] } = await db.query("SELECT nextval('link_ids')::text AS id");
  const code = encode(BigInt(id));
  await db.query("INSERT INTO links (id, code, url) VALUES ($1, $2, $3)", [id, code, url]);
  return code;
}

// A small least-recently-used cache: a Map keeps insertion order, so the first key is the oldest.
export class Lru<V> {
  map = new Map<string, V>();
  hits = 0;
  misses = 0;
  size: number;
  constructor(size: number) { this.size = size; }
  get(k: string) {
    const v = this.map.get(k);
    if (v === undefined) { this.misses++; return undefined; }
    this.hits++;
    this.map.delete(k);
    this.map.set(k, v);
    return v;
  }
  set(k: string, v: V) {
    this.map.set(k, v);
    if (this.map.size > this.size) this.map.delete(this.map.keys().next().value!);
  }
}

// Clicks counted in memory and written in one statement per flush, instead of an UPDATE on every redirect
// (Write-Through and Write-Behind, section 09). A crash loses at most one flush's worth of counts.
export function clickCounter(db: pg.Pool) {
  const pending = new Map<string, number>();
  return {
    count(code: string) { pending.set(code, (pending.get(code) ?? 0) + 1); },
    async flush() {
      if (pending.size === 0) return;
      const codes = [...pending.keys()], adds = codes.map((c) => pending.get(c)!);
      pending.clear();
      await db.query(`UPDATE links SET clicks = clicks + x.n
                        FROM unnest($1::text[], $2::int[]) AS x(code, n) WHERE links.code = x.code`, [codes, adds]);
    },
  };
}

// The redirect: the cache first, the database on a miss. Answers the URL to send the browser to, or null.
export async function resolve(db: pg.Pool, cache: Lru<string>, code: string) {
  const hit = cache.get(code);
  if (hit) return hit;
  const { rows } = await db.query("SELECT url FROM links WHERE code = $1", [code]);
  if (!rows[0]) return null;
  cache.set(code, rows[0].url);
  return rows[0].url as string;
}
```

1. **Codes come from a sequence** written in base 62, so two links can never get the same code, and no lookup is needed to check.
2. **The sequence starts at** $62^3 = 238{,}328$, so every code is at least 4 characters, and early codes don't reveal how few links exist.
3. **`safeUrl`** allows only `http` and `https` to other sites. A shortener that redirects to `javascript:` or to itself is a tool for attackers.
4. **`resolve`** reads the cache first. **`clickCounter`** adds clicks in memory and writes them all in one `UPDATE … FROM unnest(…)`.

**Done when** `shortener.ts` exists.

## Step 2: codes that can't collide
<!-- bite: 80c41cf5-2ea2-4b9a-ac46-051fd7b2a122 -->

Encode 100,000 sequence ids and check they decode back and are all different. Then make 100,000 random 5-character codes and count repeats.

<details><summary>What you should see</summary>

The sequence: 100,000 distinct codes, every one decoding to its id. Random: about 5 collisions, from 916 million possible codes, after only 100,000 links. That's the birthday problem: repeats depend on $n^2$, not on how big the space looks. Random codes need a check-and-retry against a unique index, which works, but sequence codes need neither. Random codes have one real advantage: they can't be guessed in order, so if links must be private, use long random codes (10+ characters) with the unique index, not short sequential ones.

</details>

**Done when** the sequence gave 100,000 distinct codes and random codes collided.

## Step 3: what links are allowed
<!-- bite: 05327535-58b6-4236-9a0a-492292f784b3 -->

Check five links: an `https` menu link, `javascript:alert(1)`, an `ftp` link, a link back to `mpt.ng`, and text that isn't a URL.

<details><summary>What you should see</summary>

Only the first is accepted. Shorteners are a favourite tool for hiding phishing links, so a public one also checks destinations against a blocklist, rate-limits link creation per account, and lets people preview a link (`mpt.ng/4dXa+`) before following it.

</details>

**Done when** only the menu link passed.

## Step 4: a cache for redirects
<!-- bite: c6ced36b-cc8f-4631-94dd-77f65e01ad42 -->

Create 2,000 links and send 20,000 redirects with Zipf-like popularity, through a 200-entry cache.

<details><summary>What you should see</summary>

A hit rate of about 70%, with a cache holding a tenth of the links, because the top 200 links get about 72% of the clicks. The database sees about 6,000 reads instead of 20,000. Size a cache from the traffic's shape: with today's promo taking most clicks, even 50 entries would do well. Links rarely change, so the cache can hold them for a long time; if a link is edited or deleted, delete its cache entry, as in [[backend/09-caching/05-invalidation-1/index|Invalidation 1]].

</details>

![Redirects with skewed popularity: the 200 most clicked of 2,000 links get about 72% of clicks, so a 200-entry cache answers about 70% of redirects](../../images/br-zipf.svg)

**Done when** the hit rate was above 50%.

## Step 5: counting clicks
<!-- bite: 3440329f-753a-4b27-9ebc-649e55acc650 -->

Count 1,000 clicks on one link with an `UPDATE` each, then 1,000 through the batched counter, and read the total.

<details><summary>What you should see</summary>

Per-click `UPDATE`s take tens to a hundred milliseconds in all, and in production each redirect would wait for one, on the same hot row as every other click on today's promo. Batched: about a millisecond for all 1,000, and the total is 2,000, correct. The cost: a crash loses the clicks counted since the last flush, at most one second's worth. For counting clicks, that's a good trade; for money, it wouldn't be. Redirect with `302`, not `301`, or browsers will remember the destination and the clicks will never reach you.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py a-url-shortener/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** the batched count matched.

## Where it fails, and what each section adds
<!-- bite: 60e73f59-7bec-4333-8361-4a548e6abcdf -->

1. **The database is down**: redirects for cached codes still work; new links can't be made. Cache-aside from section 09.
2. **A viral link**: hundreds of requests a second for one code. The cache absorbs it; a CDN in front absorbs more. Load Testing 2 from section 15 finds the limit first.
3. **Several copies of the server**: each has its own cache (fine, links rarely change) and its own click counter (fine, each flushes its own counts). Section 11.
4. **Abuse**: links to phishing pages. URL checks, rate limits per account (section 11's Redis counter), and a way to disable a code.
5. **Analytics**: per-click detail (time, country, referrer) belongs in an events stream (section 10's Kafka) feeding a read model (section 11's CQRS), not in the redirect's path.

## Your turn
<!-- bite: 5b37f450-bcf5-440d-8dbd-308dc9b976ee -->

On your own, without the lab: Mama Put wants custom codes, `mpt.ng/jollof-friday`, alongside generated ones. Change the design: the table, how a custom code is claimed, how it can't clash with a generated one, and what you'd test.

<details><summary>What you should see</summary>

Keep `code` unique and let custom codes be inserted directly with their own `id` from the same sequence. Clashes: generated codes are base 62 strings of 4 or more characters; require custom codes to contain a character base 62 can't make (a hyphen), or reserve a prefix, so the two sets can never overlap. Claiming: `INSERT … ON CONFLICT (code) DO NOTHING` and report "taken" if no row was inserted, the race-free pattern from Breaking It: Accounts 1. Also block reserved words (`admin`, `api`, `login`) and offensive codes. Tests: two people claiming the same custom code at once (one wins), a custom code that looks like a generated one (refused), case (decide whether `Jollof-Friday` and `jollof-friday` are the same, and enforce it with a `lower()` index if so).

</details>

**Done when** custom and generated codes can't clash, and the tests prove it.

## Check your understanding
<!-- bite: a0590d35-34a9-4a12-8f5b-8c89f6c38ce3 -->

Try each one before you open the answer.

1. <!-- q: exact id="bede8f65" answer="238328" -->
   How many different 3-character base 62 codes are there?

   <details><summary>Answer</summary>

   $62^3 = 238{,}328$. That's why the sequence starts there: every code after it has at least 4 characters.

   </details>

2. <!-- q: mcq id="6bc98424" -->
   Why do random 5-character codes collide after only 100,000 links, when there are over 900 million possible?

   - [ ] the random generator is weak
   - [x] collisions grow with the square of the number of codes made: the birthday problem
   - [ ] base 62 has duplicate characters
   - [ ] the database rounds them

   <details><summary>Answer</summary>

   About $\frac{n^2}{2N}$ pairs collide: $\frac{100{,}000^2}{2 \times 916{,}132{,}832} \approx 5$. A sequence avoids the question entirely.

   </details>

3. <!-- q: mcq id="103b9ae1" -->
   Why redirect with `302` rather than `301`?

   - [ ] `302` is faster
   - [x] browsers remember a `301` and may go straight to the destination next time, so those clicks are never counted, and the link can't be changed later
   - [ ] `301` isn't allowed for short links
   - [ ] search engines require `302`

   <details><summary>Answer</summary>

   A permanent redirect is cached by browsers. For a link you count and might edit, use a temporary one.

   </details>

4. <!-- q: mcq id="b14113ff" -->
   The click counter flushes once a second. The server crashes. What's lost?

   - [ ] every click ever counted
   - [x] at most the clicks counted since the last flush, about one second's worth
   - [ ] nothing
   - [ ] the links themselves

   <details><summary>Answer</summary>

   Counts are in memory until the flush. That's acceptable for clicks and the reason this pattern isn't used for payments.

   </details>

5. <!-- q: open id="835fdf88" -->
   An interviewer asks: "Design a URL shortener for 100 million new links a month and 10,000 redirects a second." Say what changes from this lesson's design, and what stays.

   <details><summary>Answer</summary>

   What stays: base 62 codes from unique ids, a cache in front of the database, `302` redirects, batched click counting, URL safety checks. What changes: at about 1.2 billion links a year, codes need 6 or 7 characters, and one sequence becomes a bottleneck and a single point of failure, so ids come from blocks handed to each server (each takes 10,000 ids at a time from a counter) or a Snowflake-style id built from time, machine and a counter. Storage of several hundred gigabytes a year fits a sharded or key-value store keyed by code (sharding from section 06), since redirects are pure key lookups. 10,000 redirects a second means many stateless copies behind a load balancer (section 11), a shared cache layer such as Redis plus a local cache per copy, and a CDN for the hottest codes. Clicks go to an event stream (Kafka) and are counted by consumers into analytics read models, not updated in the links table at all.

   </details>

## Before moving on
<!-- bite: c94a074c-9426-4ff3-8212-9cdcf7edd1a9 -->

A shortener loses nothing serious if a click goes uncounted. The next system loses money. [[backend/16-build-real-systems/02-payment-processing/index|Payment Processing]] designs a payment state machine and a ledger that must always balance, against a provider whose webhooks arrive twice and out of order.

## Related
<!-- bite: 228322fc-ce3b-4e1b-bfaa-5ccf46387886 -->

- [[backend/09-caching/02-cache-aside-1/index|Cache-Aside 1]]: the redirect cache.
- [[backend/09-caching/04-write-through-and-write-behind/index|Write-Through and Write-Behind]]: batched counting.
- [[backend/06-data-modelling/09-sharding-1/index|Sharding 1]]: when one database isn't enough.

## About this lesson
<!-- bite: 2ff6bb56-0af6-41fc-8dc8-3a646f21416e -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 16.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: 100,000 sequence ids encode to 100,000 distinct codes that decode back; 100,000 random 5-character codes include at least one collision; only the `https` menu link of five candidates passes `safeUrl`; 20,000 Zipf-like redirects over 2,000 links through a 200-entry cache hit more than half the time; 1,000 batched clicks are more than ten times faster than 1,000 single `UPDATE`s and the total is 2,000. The expected collision count (about 5.5) and the top-200 share (about 72%) were worked out separately; the hit rate isn't measured yet. The design exercise is the learner's own and isn't in the lab.
