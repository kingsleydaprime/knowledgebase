// No services needed: the gateway and the four stand-in services are HTTP servers inside this process.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import { createServer, type Server } from "node:http";
import type { AddressInfo } from "node:net";
import { mamaPut } from "./fakes.ts";
import { gateway, sign } from "./gateway.ts";

const SECRET = "lab-only-secret";
const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
let mp: Awaited<ReturnType<typeof mamaPut>>, gw: Server, url: string, echo: Server, seen: string[] = [];
const listen = (s: Server) => new Promise<string>((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
const calls = () => Object.values(mp).reduce((n, s) => n + s.state.calls, 0);
const MOBILE_MS = 100;   // each request from a phone on a slow network costs this much more
const fromPhone = async (path: string, token = sign("7", SECRET), headers: Record<string, string> = {}) => {
  await sleep(MOBILE_MS);
  const r = await fetch(url + path, { headers: { authorization: `Bearer ${token}`, ...headers } });
  return { status: r.status, body: await r.json() };
};

before(async () => {
  mp = await mamaPut(15);
  echo = createServer((req, res) => { seen.push(String(req.headers["x-customer-id"])); res.end("{}"); });
  const echoUrl = await listen(echo);
  gw = gateway({
    secret: SECRET,
    perSecond: 10,
    routes: { "/orders": mp.orders.url, "/menu": mp.menu.url, "/payments": mp.payments.url,
              "/customers": mp.customers.url, "/echo": echoUrl },
    // One call from the app for the whole "my order" screen, fanned out inside the data centre.
    aggregate: (path, _customer, call) => {
      const m = path.match(/^\/app\/my-order\/(\d+)$/);
      if (!m) return null;
      return (async () => {
        const order = await call(`${mp.orders.url}/orders/${m[1]}`);
        const [dishes, payment, customer] = await Promise.all([
          call(`${mp.menu.url}/dishes?ids=${order.dishes.join(",")}`),
          call(`${mp.payments.url}/payments/${m[1]}`),
          call(`${mp.customers.url}/customers/${order.customer}`),
        ]);
        return { order: Number(m[1]), customer: customer.name, dishes: dishes.map((d: any) => d.name), payment: payment.status };
      })();
    },
  });
  url = await listen(gw);
});
after(() => { gw.close(); echo.close(); for (const s of Object.values(mp)) s.close(); });

test("the gateway routes by path, and answers 404 for anything it doesn't know", async () => {
  const menu = await fromPhone("/menu/dishes/1");
  const none = await fromPhone("/kitchen/secret");
  report(`/menu/dishes/1 → ${JSON.stringify(menu.body)}; /kitchen/secret → ${none.status}`);
  assert.deepEqual(menu.body, { id: 1, name: "jollof" });
  assert.equal(none.status, 404);
  await sleep(1100);
});

test("no valid login: 401 at the door, and no service is called", async () => {
  const before = calls();
  const forged = await fromPhone("/orders/orders/512", "7.not-a-real-signature");
  report(`forged token → ${forged.status}; service calls made: ${calls() - before}`);
  assert.equal(forged.status, 401);
  assert.equal(calls() - before, 0);
});

test("a client can't pretend to be another customer by sending x-customer-id itself", async () => {
  await fromPhone("/echo/anything", sign("7", SECRET), { "x-customer-id": "99" });
  report(`client sent x-customer-id 99 with customer 7's token; the service saw ${seen.at(-1)}`);
  assert.equal(seen.at(-1), "7");
  await sleep(1100);
});

test("a burst of 20 requests with a limit of 10 a second: 10 through, 10 refused", async () => {
  await sleep(1000 - (Date.now() % 1000) + 5);   // start at the beginning of a second
  const token = sign("8", SECRET);
  const results = await Promise.all(Array.from({ length: 20 }, () =>
    fetch(`${url}/menu/dishes/1`, { headers: { authorization: `Bearer ${token}` } }).then((r) => r.status)));
  const ok = results.filter((s) => s === 200).length, slowed = results.filter((s) => s === 429).length;
  report(`burst of 20: ${ok} answered, ${slowed} refused with 429`);
  assert.equal(ok, 10);
  assert.equal(slowed, 10);
  await sleep(1100);
});

test("from a phone: one aggregated call against four calls made by the app", async () => {
  let t = performance.now();
  const order = await fromPhone("/orders/orders/512");
  const [dishes, payment, customer] = await Promise.all([
    fromPhone(`/menu/dishes?ids=${order.body.dishes.join(",")}`), fromPhone("/payments/payments/512"),
    fromPhone(`/customers/customers/${order.body.customer}`),
  ]);
  const direct = performance.now() - t;
  t = performance.now();
  const one = await fromPhone("/app/my-order/512");
  const aggregated = performance.now() - t;
  report(`"my order" from a phone: 4 calls ${direct.toFixed(0)} ms, 1 aggregated call ${aggregated.toFixed(0)} ms`);
  assert.equal(one.body.payment, payment.body.status);
  assert.deepEqual(one.body.dishes, dishes.body.map((d: any) => d.name));
  assert.equal(one.body.customer, customer.body.name);
  assert.ok(aggregated < direct - MOBILE_MS / 2, `${aggregated} vs ${direct}`);
});
