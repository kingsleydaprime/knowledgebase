import { after, test } from "node:test";
import assert from "node:assert/strict";
import http from "node:http";
import { once } from "node:events";
import type { AddressInfo } from "node:net";
import { cors, corsReflecting, pageMayRead } from "./cors.ts";
import { cookieSent, csrfOk, newCsrfToken, sessionCookie } from "./csrf.ts";

const report = (s: string) => console.log(`  # ${s}`);
const APP = "https://app.mamaput.example", EVIL = "https://free-jollof.example";

async function api(policy: (req: http.IncomingMessage, res: http.ServerResponse) => boolean) {
  const state = { ordersPlaced: 0 };
  const server = http.createServer((req, res) => {
    if (policy(req, res)) return;
    if (req.method === "POST" && req.url === "/orders") state.ordersPlaced++;
    res.writeHead(200, { "Content-Type": "application/json" }).end(JSON.stringify({ wallet: "₦5,000" }));
  }).listen(0);
  await once(server, "listening");
  after(() => server.close());
  const port = (server.address() as AddressInfo).port;
  // node:http, not fetch, so the test can set Origin the way a browser would.
  const send = (method: string, path: string, headers: Record<string, string>) => new Promise<{ status: number; headers: Headers }>((done) => {
    http.request({ port, method, path, headers }, (res) => {
      res.resume();
      done({ status: res.statusCode!, headers: new Headers(res.headers as Record<string, string>) });
    }).end();
  });
  return { state, send };
}

test("preflight: the app's origin may send a PATCH; another site's may not", async () => {
  const { send } = await api(cors([APP]));
  const ask = (origin: string) => send("OPTIONS", "/orders/7", { Origin: origin, "Access-Control-Request-Method": "PATCH" });
  const [mine, theirs] = [await ask(APP), await ask(EVIL)];
  report(`app: ${mine.status}, allow-origin ${mine.headers.get("access-control-allow-origin")}, methods ${mine.headers.get("access-control-allow-methods")}, max-age ${mine.headers.get("access-control-max-age")}`);
  report(`free-jollof: ${theirs.status}, allow-origin ${theirs.headers.get("access-control-allow-origin")}`);
  assert.equal(mine.headers.get("access-control-allow-origin"), APP);
  assert.equal(theirs.headers.get("access-control-allow-origin"), null);
});

test("a form post from another site runs on the server; CORS only stops that page reading the answer", async () => {
  const { state, send } = await api(cors([APP]));
  const r = await send("POST", "/orders", { Origin: EVIL, "Content-Type": "application/x-www-form-urlencoded", Cookie: "session=ada" });
  report(`orders placed: ${state.ordersPlaced}; may free-jollof's page read the answer: ${pageMayRead(r.headers, EVIL)}`);
  assert.equal(state.ordersPlaced, 1);
  assert.equal(pageMayRead(r.headers, EVIL), false);
});

test("reflecting Origin with credentials lets any site read the customer's data", async () => {
  const { send } = await api(corsReflecting);
  const r = await send("GET", "/me", { Origin: EVIL, Cookie: "session=ada" });
  report(`reflecting: may free-jollof's page read Ada's wallet: ${pageMayRead(r.headers, EVIL)}`);
  assert.equal(pageMayRead(r.headers, EVIL), true);
});

test("CSRF: which requests carry the cookie, and the token that stops the rest", () => {
  const rows = [
    ["free-jollof's hidden form posts to /orders", true, "POST", false],
    ["a link in WhatsApp opens /orders/7", true, "GET", true],
    ["Mama Put's own page posts to /orders", false, "POST", false],
  ] as const;
  for (const [what, other, method, link] of rows)
    report(`${what}: Strict ${cookieSent("Strict", other, method, link)}, Lax ${cookieSent("Lax", other, method, link)}, None ${cookieSent("None", other, method, link)}`);
  assert.equal(cookieSent("Lax", true, "POST", false), false);
  assert.equal(cookieSent("Lax", true, "GET", true), true);
  assert.equal(cookieSent("Strict", true, "GET", true), false);

  const token = newCsrfToken();
  report(`cookie: ${sessionCookie("abc")}`);
  report(`with the cookie but no token: ${csrfOk("POST", undefined, token)}; with a guessed token: ${csrfOk("POST", "guess", token)}; with the page's token: ${csrfOk("POST", token, token)}`);
  assert.equal(csrfOk("POST", undefined, token), false);
  assert.equal(csrfOk("POST", token, token), true);
});
