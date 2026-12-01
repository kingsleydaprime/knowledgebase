import type http from "node:http";
import { randomBytes } from "node:crypto";

// The headers every response gets; each switches off a kind of attack in the browser. Returns this response's
// nonce: the page puts it on its own <script> tags, and a script without it doesn't run.
export function securityHeaders(res: http.ServerResponse, signedIn: boolean): string {
  const nonce = randomBytes(16).toString("base64");
  res.setHeader("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  res.setHeader("Content-Security-Policy",
    `default-src 'self'; script-src 'self' 'nonce-${nonce}'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'`);
  res.setHeader("X-Content-Type-Options", "nosniff");
  res.setHeader("Referrer-Policy", "strict-origin-when-cross-origin");
  res.setHeader("Permissions-Policy", "camera=(), microphone=(), geolocation=()");
  if (signedIn) res.setHeader("Cache-Control", "no-store");
  return nonce;
}

export const EXPECTED = ["strict-transport-security", "content-security-policy", "x-content-type-options", "referrer-policy", "permissions-policy"];
export const missing = (headers: Headers) => EXPECTED.filter((h) => !headers.has(h));

// A small part of what a browser does with a policy: may this <script> run? Enough to compare policies in the lab.
export type Script = { inline: boolean; src?: string; nonce?: string };
export function scriptAllowed(policy: string | undefined, s: Script, pageOrigin: string): boolean {
  if (!policy) return true;
  const directives = new Map(policy.split(";").map((d) => d.trim().split(/\s+/)).filter((p) => p[0]).map(([name, ...v]) => [name, v]));
  const list = directives.get("script-src") ?? directives.get("default-src");
  if (!list) return true;
  if (s.nonce && list.includes(`'nonce-${s.nonce}'`)) return true;
  const usesNonce = list.some((v) => v.startsWith("'nonce-"));
  if (s.inline) return list.includes("'unsafe-inline'") && !usesNonce;     // a nonce in the policy turns 'unsafe-inline' off
  const origin = new URL(s.src!, pageOrigin).origin;
  return (list.includes("'self'") && origin === pageOrigin) || list.includes(origin);
}
