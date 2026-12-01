import { createHmac, timingSafeEqual } from "node:crypto";

export type Grant = { key: string; maxBytes: number; contentType: string; expires: number };
const sign = (secret: string, query: string) => createHmac("sha256", secret).update(query).digest("base64url");

// The API's half: after checking who's asking, sign permission for exactly one upload. The phone then sends the
// bytes straight to storage; the API never holds them.
export function signUpload(secret: string, g: Grant): string {
  const query = new URLSearchParams({ key: g.key, max: String(g.maxBytes), type: g.contentType, expires: String(g.expires) }).toString();
  return `https://uploads.mamaput.example/put?${query}&sig=${sign(secret, query)}`;
}

// Storage's half: check the signature before taking a single byte, then each limit the API signed.
export function acceptUpload(secret: string, url: string, sent: { contentType: string; contentLength: number }, now: number): string {
  const u = new URL(url);
  const sig = u.searchParams.get("sig") ?? "";
  u.searchParams.delete("sig");
  const expected = sign(secret, u.searchParams.toString());
  if (sig.length !== expected.length || !timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return "refused: the signature doesn't match";
  if (now > Number(u.searchParams.get("expires"))) return "refused: the URL has expired";
  const max = Number(u.searchParams.get("max"));
  if (sent.contentLength > max) return `refused: ${sent.contentLength.toLocaleString("en")} bytes is more than the ${max.toLocaleString("en")} allowed`;
  if (sent.contentType !== u.searchParams.get("type")) return `refused: ${sent.contentType} isn't ${u.searchParams.get("type")}`;
  return `stored as ${u.searchParams.get("key")}`;
}

// Headers for handing a stored file back, from uploads.mamaput.example, never the app's own domain. Only
// checked images are shown in the page; anything else is a download, and nothing in it may run.
export function servingHeaders(kind: "jpeg" | "png" | null, originalName: string): Record<string, string> {
  const safeName = originalName.replace(/[^A-Za-z0-9._-]/g, "_").slice(0, 100);
  return {
    "Content-Type": kind ? `image/${kind}` : "application/octet-stream",
    "Content-Disposition": kind ? "inline" : `attachment; filename="${safeName}"`,
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'none'; sandbox",
  };
}
