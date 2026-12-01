import { test } from "node:test";
import assert from "node:assert/strict";
import { checkPhoto, type Upload } from "./uploads.ts";

const report = (s: string) => console.log(`  # ${s}`);

// Just enough of each format for the header to be read: the signature, then the size.
function png(width: number, height: number, padTo = 64) {
  const b = Buffer.alloc(Math.max(33, padTo));
  Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0, 0, 0, 13, 0x49, 0x48, 0x44, 0x52]).copy(b);
  b.writeUInt32BE(width, 16);
  b.writeUInt32BE(height, 20);
  return b;
}
function jpeg(width: number, height: number, padTo = 64) {
  const b = Buffer.alloc(Math.max(40, padTo));
  Buffer.from([0xff, 0xd8, 0xff, 0xe0, 0x00, 0x10]).copy(b);            // start, then a 16-byte APP0 segment
  Buffer.from([0xff, 0xc0, 0x00, 0x11, 0x08]).copy(b, 20);               // the frame header
  b.writeUInt16BE(height, 25);
  b.writeUInt16BE(width, 27);
  return b;
}

// The obvious check: the name ends in an image extension and the client says it's an image.
const naive = (u: Upload) => /\.(jpe?g|png)$/i.test(u.name) && u.declaredType.startsWith("image/");

const bad: Record<string, Upload> = {
  "PHP named photo.jpg": { name: "photo.jpg", declaredType: "image/jpeg", bytes: Buffer.from("<?php system($_GET['c']); ?>") },
  "SVG with a script named menu.png": { name: "menu.png", declaredType: "image/png", bytes: Buffer.from('<svg xmlns="http://www.w3.org/2000/svg"><script>steal()</script></svg>') },
  "3 MB JPEG": { name: "big.jpg", declaredType: "image/jpeg", bytes: jpeg(3000, 2000, 3 * 1024 * 1024) },
  "64-byte PNG claiming 50,000 × 50,000": { name: "cute.png", declaredType: "image/png", bytes: png(50_000, 50_000) },
};

test("a real photo is accepted, under our own name, whatever the client called it", () => {
  const r = checkPhoto({ name: "../../etc/cron.d/evil.png", declaredType: "image/png", bytes: png(1200, 900) }, 7);
  assert.ok(r.ok);
  report(`accepted: ${r.kind} ${r.width}×${r.height}, stored as ${r.key}`);
  assert.match(r.key, /^uploads\/customers\/7\/[0-9a-f-]{36}\.png$/);
  const j = checkPhoto({ name: "me.jpeg", declaredType: "image/jpeg", bytes: jpeg(800, 600) }, 7);
  assert.ok(j.ok && j.width === 800 && j.height === 600);
});

test("four bad files: the obvious check lets all four in; checkPhoto refuses all four", () => {
  let naiveLetIn = 0, carefulLetIn = 0;
  for (const [what, u] of Object.entries(bad)) {
    const r = checkPhoto(u, 7);
    if (naive(u)) naiveLetIn++;
    if (r.ok) carefulLetIn++;
    report(`${what}: obvious check ${naive(u) ? "accepts" : "refuses"}; checkPhoto: ${r.ok ? "accepts" : r.errors.join("; ")}`);
  }
  report(`let in: obvious check ${naiveLetIn} of 4, checkPhoto ${carefulLetIn} of 4`);
  assert.equal(naiveLetIn, 4);
  assert.equal(carefulLetIn, 0);
});

test("the decompression bomb: 64 bytes on disk, 10 GB once opened", () => {
  const decodedBytes = 50_000 * 50_000 * 4;                               // 4 bytes a pixel: red, green, blue, alpha
  report(`64 bytes uploaded; opened, it would need ${(decodedBytes / 1e9).toFixed(0)} GB of memory`);
  assert.equal(decodedBytes, 10_000_000_000);
  assert.ok(!checkPhoto(bad["64-byte PNG claiming 50,000 × 50,000"], 7).ok);
});
