// No services needed: the two BFFs and the four stand-in services are HTTP servers inside this process.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import type { Server } from "node:http";
import type { AddressInfo } from "node:net";
import { mamaPut } from "./fakes.ts";
import { appMyOrder, type Screen } from "./app-screens.ts";
import { webMyOrder } from "./web-screens.ts";
import { bff } from "./bff.ts";

const report = (s: string) => console.log(`  # ${s}`);
const listen = (s: Server) => new Promise<string>((ok) => s.listen(0, "127.0.0.1", () => ok(`http://127.0.0.1:${(s.address() as AddressInfo).port}`)));
let mp: Awaited<ReturnType<typeof mamaPut>>, servers: Server[] = [], appUrl: string, webUrl: string, oneUrl: string;

// The other way: one "my order" endpoint for every client, with every field any client might want.
const oneSizeMyOrder: Screen = async (call, u, id) => {
  const order = await call(`${u.orders}/orders/${id}`);
  const [dishes, payment, customer] = await Promise.all([
    call(`${u.menu}/dishes?ids=${order.dishes.join(",")}`),
    call(`${u.payments}/payments/${id}`),
    call(`${u.customers}/customers/${order.customer}`),
  ]);
  return {
    order: order.id, customer: customer.name, status: payment.status, total: order.total, discount: order.discount,
    dishes: dishes.map((d: any) => ({ name: d.name, description: d.description, price: d.price, photo: d.photo })),
  };
};

const calls = () => Object.values(mp).reduce((n, s) => n + s.state.calls, 0);
// As the gateway would send it: login already checked, customer 7 in the header.
const get = async (base: string, path: string) => {
  const before = calls();
  const r = await fetch(base + path, { headers: { "x-customer-id": "7" } });
  const text = await r.text();
  return { status: r.status, bytes: Buffer.byteLength(text), body: JSON.parse(text), calls: calls() - before };
};

before(async () => {
  mp = await mamaPut();
  const u = { orders: mp.orders.url, menu: mp.menu.url, payments: mp.payments.url, customers: mp.customers.url };
  servers = [bff({ "my-order": appMyOrder }, u), bff({ "my-order": webMyOrder }, u), bff({ "my-order": oneSizeMyOrder }, u)];
  [appUrl, webUrl, oneUrl] = await Promise.all(servers.map(listen));
});
after(() => { for (const s of servers) s.close(); for (const s of Object.values(mp)) s.close(); });

test("each BFF calls only the services its screen needs, and sends only what it shows", async () => {
  const app = await get(appUrl, "/my-order/512");
  const web = await get(webUrl, "/my-order/512");
  const one = await get(oneUrl, "/my-order/512");
  report(`app-bff: ${app.calls} calls, ${app.bytes} bytes; web-bff: ${web.calls} calls, ${web.bytes} bytes; one size: ${one.calls} calls, ${one.bytes} bytes`);
  assert.equal(app.calls, 3);
  assert.equal(web.calls, 4);
  assert.deepEqual([app.bytes, web.bytes, one.bytes], [229, 463, 569]);
  assert.deepEqual(app.body.dishes[0], { name: "jollof", photo: "/img/jollof.webp" });
  assert.equal(web.body.customer, "Ada");
});

test("both screens show the total the orders service worked out, not one of their own", async () => {
  const app = await get(appUrl, "/my-order/512");
  const web = await get(webUrl, "/my-order/512");
  const addedUp = web.body.dishes.reduce((n: number, d: any) => n + d.price, 0);
  report(`app total ${app.body.total}, web total ${web.body.total}; adding up the menu prices gives ${addedUp}`);
  assert.equal(app.body.total, 5100);
  assert.equal(web.body.total, 5100);
  assert.equal(addedUp, 5600);
});

test("the customer the gateway named reaches every service", async () => {
  await get(webUrl, "/my-order/512");
  const seen = Object.values(mp).map((s) => s.state.customer);
  report(`x-customer-id seen by orders, menu, payments, customers: ${seen.join(", ")}`);
  assert.deepEqual(seen, ["7", "7", "7", "7"]);
});

test("a screen the BFF doesn't have is a 404, and a failed service is a 502", async () => {
  const none = await get(appUrl, "/receipt/512");
  mp.payments.close();
  const broken = await get(appUrl, "/my-order/512");
  report(`/receipt/512 → ${none.status}; with payments down, /my-order/512 → ${broken.status}`);
  assert.equal(none.status, 404);
  assert.equal(broken.status, 502);
});
