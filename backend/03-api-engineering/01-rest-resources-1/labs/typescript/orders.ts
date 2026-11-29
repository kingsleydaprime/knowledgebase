import http from "node:http";

type Order = { id: number; dish: string; plates: number; status: "pending" | "paid" | "cancelled" };

export function startApi(port = 8080) {
  const orders = new Map<number, Order>();
  let nextId = 1;

  const server = http.createServer(async (req, res) => {
    const send = (status: number, body?: unknown, headers: Record<string, string> = {}) => {
      if (body !== undefined) headers["Content-Type"] = "application/json";
      res.writeHead(status, headers).end(body === undefined ? undefined : JSON.stringify(body));
    };
    const parts = new URL(req.url ?? "/", "http://x").pathname.split("/").filter(Boolean);
    if (parts[0] !== "orders" || parts.length > 2) return send(404, { error: "no such resource" });

    if (parts.length === 1) { // the collection: /orders
      if (req.method === "GET") return send(200, [...orders.values()]);
      if (req.method === "POST") {
        const { dish, plates } = JSON.parse(await readBody(req));
        const order: Order = { id: nextId++, dish, plates, status: "pending" };
        orders.set(order.id, order);
        return send(201, order, { Location: `/orders/${order.id}` }); // where the new one lives
      }
      return send(405, { error: "method not allowed" }, { Allow: "GET, POST" });
    }

    const order = orders.get(Number(parts[1])); // one item: /orders/7
    if (!order) return send(404, { error: "no such order" });
    if (req.method === "GET") return send(200, order);
    if (req.method === "PATCH") {
      const { status } = JSON.parse(await readBody(req));
      order.status = status;
      return send(200, order);
    }
    // No DELETE: a cancelled order is still a record the kitchen and the accounts need.
    return send(405, { error: "method not allowed" }, { Allow: "GET, PATCH" });
  });

  server.listen(port);
  return { server, orders };
}

async function readBody(req: http.IncomingMessage): Promise<string> {
  let body = "";
  for await (const chunk of req) body += chunk;
  return body;
}

if (import.meta.main) startApi();
