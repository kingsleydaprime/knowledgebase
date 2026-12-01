import { test } from "node:test";
import assert from "node:assert/strict";
import { acceptUpload, servingHeaders, signUpload } from "./signed.ts";

const report = (s: string) => console.log(`  # ${s}`);
const SECRET = "lab-only-signing-key";
const now = Date.parse("2026-12-01T12:00:00Z");
const url = signUpload(SECRET, { key: "uploads/customers/7/3f1c9a.jpg", maxBytes: 2 * 1024 * 1024, contentType: "image/jpeg", expires: now + 5 * 60_000 });
const jpeg = (bytes: number) => ({ contentType: "image/jpeg", contentLength: bytes });

test("a signed URL takes the upload it was made for", () => {
  report(`url: ${url}`);
  const r = acceptUpload(SECRET, url, jpeg(1_500_000), now + 30_000);
  report(`1.5 MB JPEG, 30 s later: ${r}`);
  assert.equal(r, "stored as uploads/customers/7/3f1c9a.jpg");
});

test("changing anything in the URL breaks the signature", () => {
  const otherCustomer = url.replace("customers%2F7", "customers%2F8");
  const bigger = url.replace(/max=\d+/, "max=5368709120");
  report(`key changed to customer 8: ${acceptUpload(SECRET, otherCustomer, jpeg(1000), now)}`);
  report(`limit changed to 5 GB: ${acceptUpload(SECRET, bigger, jpeg(5_000_000_000), now)}`);
  assert.match(acceptUpload(SECRET, otherCustomer, jpeg(1000), now), /signature/);
  assert.match(acceptUpload(SECRET, bigger, jpeg(5_000_000_000), now), /signature/);
});

test("a valid URL still enforces its limits and its deadline", () => {
  const results = {
    "5 GB on a 2 MB URL": acceptUpload(SECRET, url, jpeg(5_000_000_000), now),
    "an HTML file": acceptUpload(SECRET, url, { contentType: "text/html", contentLength: 900 }, now),
    "6 minutes later": acceptUpload(SECRET, url, jpeg(1000), now + 6 * 60_000),
  };
  for (const [what, r] of Object.entries(results)) report(`${what}: ${r}`);
  assert.match(results["5 GB on a 2 MB URL"], /more than the 2,097,152 allowed/);
  assert.match(results["an HTML file"], /isn't image\/jpeg/);
  assert.match(results["6 minutes later"], /expired/);
});

test("serving: a checked photo shows in the page; anything else downloads and can't run", () => {
  const photo = servingHeaders("jpeg", "me.jpg");
  const other = servingHeaders(null, '"><script>alert(1)</script>.html');
  report(`photo: ${photo["Content-Type"]}, ${photo["Content-Disposition"]}`);
  report(`other: ${other["Content-Type"]}, ${other["Content-Disposition"]}, ${other["Content-Security-Policy"]}`);
  assert.equal(photo["Content-Disposition"], "inline");
  assert.equal(other["Content-Disposition"], 'attachment; filename="___script_alert_1___script_.html"');
});
