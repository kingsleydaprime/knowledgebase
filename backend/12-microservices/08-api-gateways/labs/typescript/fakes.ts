import { createServer } from "node:http";
import type { AddressInfo } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A stand-in service: answers each request after `ms` (one network round trip plus its own work), counts its
// calls, and can be marked down. `routes` maps a path prefix to a function that builds the answer.
export async function fakeService(ms: number, routes: Record<string, (path: string, query: URLSearchParams) => unknown>) {
  const state = { down: false, calls: 0 };
  const server = createServer(async (req, res) => {
    state.calls++;
    await sleep(ms);
    const u = new URL(req.url!, "http://svc");
    const route = Object.keys(routes).find((p) => u.pathname.startsWith(p));
    if (state.down || !route) { res.statusCode = state.down ? 503 : 404; res.end("{}"); return; }
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify(routes[route](u.pathname, u.searchParams)));
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return { url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, state, close: () => server.close() };
}

// Mama Put split four ways. Order 512 has 4 dishes.
const DISHES: Record<number, string> = { 1: "jollof", 2: "egusi", 3: "suya", 4: "moi moi" };
export async function mamaPut(ms: number) {
  return {
    orders: await fakeService(ms, { "/orders/": () => ({ id: 512, customer: 7, dishes: [1, 2, 3, 4] }) }),
    menu: await fakeService(ms, {
      "/dishes/": (p) => ({ id: Number(p.split("/").pop()), name: DISHES[Number(p.split("/").pop())] }),
      "/dishes": (_, q) => q.get("ids")!.split(",").map((id) => ({ id: Number(id), name: DISHES[Number(id)] })),
    }),
    payments: await fakeService(ms, { "/payments/": () => ({ order: 512, status: "paid" }) }),
    customers: await fakeService(ms, { "/customers/": () => ({ id: 7, name: "Ada" }) }),
  };
}
