import type http from "node:http";

// CORS for an API used by Mama Put's own web apps. Pages from origins on the list may read responses sent with
// the customer's cookies; every other origin gets no CORS headers, so the browser won't let its page read anything.
// Returns true when it has answered the request itself (a preflight).
export function cors(allowed: string[]) {
  return (req: http.IncomingMessage, res: http.ServerResponse): boolean => {
    const origin = req.headers.origin;
    res.setHeader("Vary", "Origin");                    // the answer depends on Origin, so caches must keep them apart
    const trusted = origin !== undefined && allowed.includes(origin);
    if (trusted) {
      res.setHeader("Access-Control-Allow-Origin", origin);
      res.setHeader("Access-Control-Allow-Credentials", "true");
    }
    if (req.method === "OPTIONS" && req.headers["access-control-request-method"]) {
      if (trusted) {
        res.setHeader("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE");
        res.setHeader("Access-Control-Allow-Headers", "Content-Type, X-CSRF-Token");
        res.setHeader("Access-Control-Max-Age", "86400");   // the browser may skip the preflight for a day
      }
      res.writeHead(204).end();
      return true;
    }
    return false;
  };
}

// The common mistake: echo back whatever Origin was sent, with credentials. Every site becomes "trusted".
export function corsReflecting(req: http.IncomingMessage, res: http.ServerResponse): boolean {
  if (req.headers.origin) {
    res.setHeader("Access-Control-Allow-Origin", req.headers.origin);
    res.setHeader("Access-Control-Allow-Credentials", "true");
  }
  return false;
}

// What the browser decides afterwards: may the page at `origin` read this response, which was sent with cookies?
export const pageMayRead = (headers: Headers, origin: string) =>
  headers.get("access-control-allow-origin") === origin && headers.get("access-control-allow-credentials") === "true";
