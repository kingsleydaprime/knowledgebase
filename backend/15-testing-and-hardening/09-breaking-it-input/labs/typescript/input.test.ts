// No services needed: the API runs in this process.
import { test } from "node:test";
import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { api } from "./input.ts";

const report = (s: string) => console.log(`  # ${s}`);
async function both(f: (base: string) => Promise<number | string>) {
  const out: Record<string, number | string> = {};
  for (const careful of [false, true]) {
    const s = api(careful);
    await new Promise<void>((ok) => s.listen(0, "127.0.0.1", () => ok()));
    out[careful ? "careful" : "trusting"] = await f(`http://127.0.0.1:${(s.address() as AddressInfo).port}`);
    s.close();
  }
  return out as { trusting: number | string; careful: number | string };
}
const post = (base: string, path: string, body: BodyInit, type = "application/json") =>
  fetch(base + path, { method: "POST", body, headers: { "content-type": type } }).then((r) => r.status, () => "connection reset");
const review = (b: object) => (base: string) => post(base, "/reviews", JSON.stringify(b));

const cases: [string, (base: string) => Promise<number | string>, number | string, number][] = [
  ["empty form", review({}), 500, 400],
  ["only spaces", review({ rating: 5, text: "    " }), 201, 400],
  ["rating as text", review({ rating: "five", text: "nice" }), 201, 400],
  ["very long text (1 MB)", review({ rating: 4, text: "a".repeat(1_000_000) }), 201, 413],
  ["text over 2,000 characters", review({ rating: 4, text: "a".repeat(3000) }), 201, 400],
  ["javascript: link", review({ rating: 5, text: "hi", website: "javascript:alert(1)" }), 201, 400],
  ["HTML named photo.jpg", (b) => post(b, "/photos", "<html><script>steal()</script></html>", "image/jpeg"), 201, 415],
  ["real PNG", (b) => post(b, "/photos", new Uint8Array([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a])), 201, 201],
  ["20 MB photo", (b) => post(b, "/photos", new Uint8Array(20 * 1024 * 1024).fill(0xff), "image/jpeg"), 201, 413],
  ["/dishes/abc", (b) => fetch(`${b}/dishes/abc`).then((r) => r.status), 500, 404],
  ["new customer's orders", (b) => fetch(`${b}/orders`).then((r) => r.status), 404, 200],
];

for (const [name, run, trusting, careful] of cases) {
  test(name, async () => {
    const r = await both(run);
    report(`${name}: trusting ${r.trusting}, careful ${r.careful}`);
    assert.equal(r.trusting, trusting);
    assert.equal(r.careful, careful);
  });
}
