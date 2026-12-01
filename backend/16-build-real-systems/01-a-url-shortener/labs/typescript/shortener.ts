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
