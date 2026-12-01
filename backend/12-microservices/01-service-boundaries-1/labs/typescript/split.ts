import { createServer } from "node:http";
import type pg from "pg";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// The menu service: the only code that reads the menu database. GET /dishes/:id answers with the price after
// `ms`, the time a real call takes on a network. `down` makes it answer 503, as during a deploy or an outage.
export function menuService(menu: pg.Pool, ms: number) {
  const state = { down: false };
  const server = createServer(async (req, res) => {
    await sleep(ms);
    const id = Number(req.url!.split("/").pop());
    const { rows } = state.down ? { rows: [] } : await menu.query("SELECT price_kobo FROM dishes WHERE id = $1", [id]);
    res.statusCode = state.down ? 503 : rows.length ? 200 : 404;
    res.end(JSON.stringify(rows[0] ?? {}));
  });
  return { server, state };
}

export type Item = { dishId: number; portions: number };

async function saveOrder(orders: pg.Pool, phone: string, items: Item[], prices: number[]) {
  const total = items.reduce((t, it, i) => t + it.portions * prices[i], 0);
  const { rows: [o] } = await orders.query("INSERT INTO orders (phone, total_kobo) VALUES ($1, $2) RETURNING id", [phone, total]);
  for (const it of items) await orders.query("INSERT INTO order_items VALUES ($1, $2, $3)", [o.id, it.dishId, it.portions]);
  return { id: Number(o.id), total };
}

// Way 1: ask the menu service for each dish's price, every order. Always the current price; as slow as the
// calls, and impossible while the menu service is down.
export async function placeOrderAsking(orders: pg.Pool, menuUrl: string, phone: string, items: Item[]) {
  const prices = [];
  for (const it of items) {
    const r = await fetch(`${menuUrl}/dishes/${it.dishId}`);
    if (r.status === 404) throw new Error(`no dish ${it.dishId}`);
    if (!r.ok) throw new Error("menu service unavailable");
    prices.push((await r.json()).price_kobo);
  }
  return saveOrder(orders, phone, items, prices);
}

// Way 2: read the orders service's own copy of the prices. Fast, and works with the menu service down;
// as old as the last `dish_changed` event applied.
export async function placeOrderFromCopy(orders: pg.Pool, phone: string, items: Item[]) {
  const prices = [];
  for (const it of items) {
    const { rows } = await orders.query("SELECT price_kobo FROM dish_prices WHERE dish_id = $1", [it.dishId]);
    if (!rows.length) throw new Error(`no dish ${it.dishId}`);
    prices.push(rows[0].price_kobo);
  }
  return saveOrder(orders, phone, items, prices);
}

// The menu service announces every change to a dish; the orders service applies it to its copy. The `WHERE`
// keeps an older event, arriving late, from overwriting a newer price (Event-Driven Architecture 2).
export async function applyDishChanged(orders: pg.Pool, e: { dishId: number; priceKobo: number; at: string }) {
  await orders.query(`
    INSERT INTO dish_prices VALUES ($1, $2, $3)
    ON CONFLICT (dish_id) DO UPDATE SET price_kobo = EXCLUDED.price_kobo, changed_at = EXCLUDED.changed_at
    WHERE dish_prices.changed_at < EXCLUDED.changed_at`, [e.dishId, e.priceKobo, e.at]);
}
