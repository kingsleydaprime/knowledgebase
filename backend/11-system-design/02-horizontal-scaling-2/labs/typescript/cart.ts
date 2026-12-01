import { createServer } from "node:http";
import { createClient } from "redis";

// Where a server keeps what it remembers between requests.
export type Store = {
  add(session: string, dish: string): Promise<void>;
  items(session: string): Promise<string[]>;
  hit(phone: string, window: string): Promise<number>; // orders from this phone in this window, counting this one
};

// Inside this process: fast, and invisible to every other copy.
export function memoryStore(): Store {
  const carts = new Map<string, string[]>();
  const hits = new Map<string, number>();
  return {
    async add(s, d) { carts.set(s, [...(carts.get(s) ?? []), d]); },
    async items(s) { return carts.get(s) ?? []; },
    async hit(p, w) { const n = (hits.get(`${p}:${w}`) ?? 0) + 1; hits.set(`${p}:${w}`, n); return n; },
  };
}

// One Redis that every copy shares. A cart is a list that expires a day after its last change; the counter is
// INCR, which Redis does one at a time, so two copies can't both read 9 and both write 10.
export async function redisStore(url: string): Promise<Store> {
  const r = createClient({ url });
  await r.connect();
  return {
    async add(s, d) { await r.rPush(`cart:${s}`, d); await r.expire(`cart:${s}`, 86_400); },
    async items(s) { return r.lRange(`cart:${s}`, 0, -1); },
    async hit(p, w) {
      const n = await r.incr(`orders:${p}:${w}`);
      if (n === 1) await r.expire(`orders:${p}:${w}`, 120);
      return n;
    },
  };
}

export const LIMIT = 10; // orders a phone may place in one window

// POST /cart?session=&dish=  adds a dish;  GET /cart?session=  lists it;  POST /order?phone=&window=  places an order,
// refused with 429 after LIMIT in one window. Every answer says which process gave it.
export function cartServer(store: Store) {
  return createServer(async (req, res) => {
    const u = new URL(req.url!, "http://mama-put");
    const q = (k: string) => u.searchParams.get(k)!;
    let body: object = {};
    if (req.method === "POST" && u.pathname === "/cart") {
      await store.add(q("session"), q("dish"));
    } else if (u.pathname === "/cart") {
      body = { items: await store.items(q("session")) };
    } else if (u.pathname === "/order") {
      const n = await store.hit(q("phone"), q("window"));
      res.statusCode = n > LIMIT ? 429 : 200;
      body = { n };
    }
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify({ pid: process.pid, ...body }));
  });
}

// Run on its own as a child process: node cart.ts <port> memory|redis
if (process.argv[1] === import.meta.filename) {
  const [port, kind] = process.argv.slice(2);
  const store = kind === "redis" ? await redisStore(process.env.REDIS_URL!) : memoryStore();
  cartServer(store).listen({ port: Number(port), host: "127.0.0.1", reusePort: true }, () => process.send?.("ready"));
}
