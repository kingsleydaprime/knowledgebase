import { randomUUID } from "node:crypto";

export type Kind = "jpeg" | "png";
export const LIMITS = { maxBytes: 2 * 1024 * 1024, maxPixels: 25_000_000 };   // 2 MB; 25 megapixels
export type Upload = { name: string; declaredType: string; bytes: Uint8Array };
export type Checked = { ok: true; kind: Kind; width: number; height: number; key: string } | { ok: false; errors: string[] };

// What the bytes say the file is, from its first few bytes, the file's signature ("magic number").
export function sniff(b: Uint8Array): Kind | null {
  const startsWith = (...xs: number[]) => xs.every((x, i) => b[i] === x);
  if (startsWith(0xff, 0xd8, 0xff)) return "jpeg";
  if (startsWith(0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a)) return "png";
  return null;
}

// Width and height, read from the file's header before anything decodes its pixels.
export function dimensions(b: Uint8Array, kind: Kind): { width: number; height: number } | null {
  const v = new DataView(b.buffer, b.byteOffset, b.byteLength);
  if (kind === "png") return b.length >= 24 ? { width: v.getUint32(16), height: v.getUint32(20) } : null;
  for (let i = 2; i + 9 < b.length; i += 2 + v.getUint16(i + 2)) {       // JPEG: walk the segments to the frame header
    if (b[i] !== 0xff) return null;
    if (b[i + 1] >= 0xc0 && b[i + 1] <= 0xc2) return { height: v.getUint16(i + 5), width: v.getUint16(i + 7) };
  }
  return null;
}

// Everything a profile photo must pass before it's stored. The client's file name and type decide nothing,
// and aren't repeated in the errors either, since they're text an attacker chose.
export function checkPhoto(u: Upload, customer: number): Checked {
  const errors: string[] = [];
  if (u.bytes.length > LIMITS.maxBytes) errors.push(`the file is ${(u.bytes.length / 1048576).toFixed(1)} MB; the limit is 2 MB`);
  const kind = sniff(u.bytes);
  if (!kind) return { ok: false, errors: [...errors, "the file isn't a JPEG or PNG image, whatever its name or type says"] };
  const size = dimensions(u.bytes, kind);
  if (!size) errors.push("the image's size can't be read");
  else if (size.width * size.height > LIMITS.maxPixels)
    errors.push(`the image is ${size.width.toLocaleString("en")}×${size.height.toLocaleString("en")}, ${Math.round(size.width * size.height / 1e6).toLocaleString("en")} megapixels; the limit is 25`);
  if (errors.length || !size) return { ok: false, errors };
  // Our own name for it: never a path built from the client's file name.
  const key = `uploads/customers/${customer}/${randomUUID()}.${kind === "jpeg" ? "jpg" : "png"}`;
  return { ok: true, kind, ...size, key };
}
