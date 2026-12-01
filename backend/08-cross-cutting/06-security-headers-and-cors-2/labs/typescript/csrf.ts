import { randomBytes, timingSafeEqual } from "node:crypto";

// The session cookie: scripts can't read it (HttpOnly), it only travels over HTTPS (Secure), and browsers
// don't attach it to other sites' form posts (SameSite=Lax).
export const sessionCookie = (id: string) => `session=${id}; HttpOnly; Secure; SameSite=Lax; Path=/`;

// A token per session that Mama Put's own page sends back in a header with every change. Another site can make
// the browser send the cookie, but it can't read Mama Put's page, so it can't learn the token.
export const newCsrfToken = () => randomBytes(32).toString("base64url");
export function csrfOk(method: string, sent: string | undefined, expected: string): boolean {
  if (["GET", "HEAD", "OPTIONS"].includes(method)) return true;       // which is why a GET must never change anything
  if (!sent) return false;
  const a = Buffer.from(sent), b = Buffer.from(expected);
  return a.length === b.length && timingSafeEqual(a, b);
}

// When a browser attaches a cookie, by its SameSite setting (simplified from the browsers' rules).
export function cookieSent(sameSite: "Strict" | "Lax" | "None", fromOtherSite: boolean, method: string, followingALink: boolean) {
  if (!fromOtherSite || sameSite === "None") return true;
  if (sameSite === "Strict") return false;
  return method === "GET" && followingALink;                          // Lax: only when a link brings the customer here
}
