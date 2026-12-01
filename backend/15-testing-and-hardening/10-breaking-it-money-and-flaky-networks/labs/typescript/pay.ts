import { randomUUID } from "node:crypto";
import { createServer } from "node:http";
import type pg from "pg";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in card provider: each charge takes `ms` and is recorded. Real providers also accept an
// idempotency key; this one doesn't, so the server's own key is all that stands between a double tap and
// a double charge.
export function fakeProvider(ms: number) {
  const charges: { order: number; amount: number }[] = [];
  return { charges, async charge(order: number, amount: number) { await sleep(ms); charges.push({ order, amount }); return randomUUID(); } };
}
type Provider = ReturnType<typeof fakeProvider>;

// POST /orders/:id/pay. With `idempotent`, the Idempotency-Key header is claimed in the payments table
// before charging; a repeat with the same key gets the first attempt's result instead of a new charge.
// With `stopOnDisconnect`, the server gives up and rolls the order back if the customer's connection drops,
// which is the mistake: the charge may already have happened.
export function payApi(db: pg.Pool, provider: Provider, o: { idempotent: boolean; stopOnDisconnect: boolean }) {
  // Close connections whose headers or body arrive too slowly, so a slow or hostile client can't hold them
  // open. Node checks these every connectionsCheckingInterval (30 seconds unless set).
  const timeouts = { headersTimeout: 2_000, requestTimeout: 10_000, connectionsCheckingInterval: 500 };
  return createServer(timeouts, async (req, res) => {
    const send = (status: number, body: object) => { if (!res.destroyed) { res.statusCode = status; res.end(JSON.stringify(body)); } };
    const id = Number(req.url!.match(/^\/orders\/(\d+)\/pay$/)?.[1]);
    const { rows: [order] } = await db.query("SELECT * FROM orders WHERE id = $1", [id]);
    if (!order) return send(404, {});
    let gone = false;
    res.on("close", () => { if (!res.writableEnded) gone = true; });

    if (!o.idempotent) {
      if (order.status === "paid") return send(200, { status: "paid" });
      await provider.charge(id, order.total_kobo);
      if (o.stopOnDisconnect && gone) return;                 // "they left, so forget it": but the money's gone
      await db.query("UPDATE orders SET status = 'paid' WHERE id = $1", [id]);
      return send(200, { status: "paid" });
    }

    const key = String(req.headers["idempotency-key"] ?? "");
    if (!key) return send(400, { error: "Idempotency-Key header required" });
    const claimed = await db.query(
      "INSERT INTO payments (idempotency_key, order_id, status) VALUES ($1, $2, 'charging') ON CONFLICT DO NOTHING", [key, id]);
    if (claimed.rowCount === 0) {
      // A repeat: wait for the first attempt to finish, then give the same answer.
      for (let i = 0; i < 100; i++) {
        const { rows: [p] } = await db.query("SELECT status FROM payments WHERE idempotency_key = $1", [key]);
        if (p.status !== "charging") return send(200, { status: p.status, repeat: true });
        await sleep(50);
      }
      return send(409, { status: "charging", repeat: true });
    }
    const charge = await provider.charge(id, order.total_kobo);   // carries on even if the customer has gone
    await db.query("UPDATE payments SET status = 'paid', charge_id = $2 WHERE idempotency_key = $1", [key, charge]);
    await db.query("UPDATE orders SET status = 'paid' WHERE id = $1", [id]);
    send(200, { status: "paid" });
  });
}
