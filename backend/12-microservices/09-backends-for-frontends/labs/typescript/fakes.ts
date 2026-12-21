import { createServer } from "node:http";
import type { AddressInfo } from "node:net";

// A stand-in service: answers each request, counts its calls, and remembers the x-customer-id it was sent.
// `routes` maps a path prefix to a function that builds the answer.
export async function fakeService(routes: Record<string, (path: string, query: URLSearchParams) => unknown>) {
  const state = { calls: 0, customer: "" };
  const server = createServer((req, res) => {
    state.calls++;
    state.customer = String(req.headers["x-customer-id"]);
    const u = new URL(req.url!, "http://svc");
    const route = Object.keys(routes).find((p) => u.pathname.startsWith(p));
    if (!route) { res.statusCode = 404; res.end("{}"); return; }
    res.setHeader("content-type", "application/json");
    res.end(JSON.stringify(routes[route](u.pathname, u.searchParams)));
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return { url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`, state, close: () => server.close() };
}

// Mama Put split four ways. Order 512 has 4 dishes; the dishes add up to 5,600 and the orders service took
// ₦500 off, so the order's total is 5,100.
export const DISHES: Record<number, { name: string; price: number; description: string; photo: string }> = {
  1: { name: "jollof", price: 1500, description: "Party jollof rice cooked over firewood, with fried plantain", photo: "/img/jollof.webp" },
  2: { name: "egusi", price: 2000, description: "Egusi soup with assorted meat and pounded yam", photo: "/img/egusi.webp" },
  3: { name: "suya", price: 1200, description: "Spicy grilled beef skewers with onions and yaji", photo: "/img/suya.webp" },
  4: { name: "moi moi", price: 900, description: "Steamed bean pudding with egg and fish", photo: "/img/moi-moi.webp" },
};
const dish = (id: number) => ({ id, ...DISHES[id] });

export async function mamaPut() {
  return {
    orders: await fakeService({ "/orders/": () => ({ id: 512, customer: 7, dishes: [1, 2, 3, 4], total: 5100, discount: 500 }) }),
    menu: await fakeService({ "/dishes": (_, q) => q.get("ids")!.split(",").map((id) => dish(Number(id))) }),
    payments: await fakeService({ "/payments/": () => ({ order: 512, status: "paid" }) }),
    customers: await fakeService({ "/customers/": () => ({ id: 7, name: "Ada" }) }),
  };
}
