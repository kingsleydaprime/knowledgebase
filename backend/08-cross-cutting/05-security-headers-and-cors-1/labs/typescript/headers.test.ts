import { after, test } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { missing, scriptAllowed, securityHeaders } from "./headers.ts";

const report = (s: string) => console.log(`  # ${s}`);
async function start(listener: http.RequestListener) {
  const server = http.createServer(listener).listen(0);
  await once(server, "listening");
  after(() => server.close());
  return `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
}

test("a plain server is missing all five headers; with securityHeaders, none, and each page gets a fresh nonce", async () => {
  const plain = await start((_, res) => res.end("<h1>Menu</h1>"));
  const careful = await start((_, res) => {
    const nonce = securityHeaders(res, true);
    res.end(`<h1>Menu</h1><script nonce="${nonce}" src="/menu.js"></script>`);
  });
  const before = missing((await fetch(plain)).headers);
  const [a, b] = [await fetch(careful), await fetch(careful)];
  const nonceOf = (r: Response) => /'nonce-([^']+)'/.exec(r.headers.get("content-security-policy")!)![1];
  report(`plain server missing ${before.length}: ${before.join(", ")}; careful server missing ${missing(a.headers).length}`);
  report(`nonces on two page loads: ${nonceOf(a)} and ${nonceOf(b)}; signed-in page cache-control: ${a.headers.get("cache-control")}`);
  assert.equal(before.length, 5);
  assert.equal(missing(a.headers).length, 0);
  assert.notEqual(nonceOf(a), nonceOf(b));
});

test("three scripts under three policies: only the nonce policy blocks both injected ones", () => {
  const page = "https://mamaput.example";
  const nonce = "r4nd0mN0nce";
  const scripts = {
    "the page's own script": { inline: true, nonce },
    "injected <script> in a review": { inline: true },
    "injected script from evil.example": { inline: false, src: "https://evil.example/steal.js" },
  };
  const policies = {
    "no policy": undefined,
    "'unsafe-inline'": "script-src 'self' 'unsafe-inline'",
    "nonce": `default-src 'self'; script-src 'self' 'nonce-${nonce}'; object-src 'none'`,
  };
  const table: Record<string, boolean[]> = {};
  for (const [pname, policy] of Object.entries(policies))
    table[pname] = Object.values(scripts).map((s) => scriptAllowed(policy, s, page));
  for (const [pname, row] of Object.entries(table))
    report(`${pname.padEnd(16)} own: ${row[0] ? "runs" : "blocked"}, injected inline: ${row[1] ? "runs" : "blocked"}, evil.example: ${row[2] ? "runs" : "blocked"}`);
  assert.deepEqual(table["no policy"], [true, true, true]);
  assert.deepEqual(table["'unsafe-inline'"], [true, true, false]);
  assert.deepEqual(table["nonce"], [true, false, false]);
});
