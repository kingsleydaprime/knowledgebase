// A web server by hand on node:http: a router that matches method and path, the three places a handler's input
// comes from (the path, the query string, the body), and a chain of middleware in the Express style, where each one
// does its job and then calls next() to hand the request on.
import http from "node:http";

export type Req = {
  method: string;
  path: string;
  headers: http.IncomingHttpHeaders;
  params: Record<string, string>; // from the path: /orders/:id
  query: URLSearchParams; // from after the ?: /orders?status=paid
  body: unknown; // from the body, parsed as JSON
  customer?: string; // set by the auth middleware, if it runs
};
export type Send = (status: number, body: unknown, headers?: Record<string, string>) => void;
export type Handler = (req: Req, send: Send) => void;
export type Middleware = (req: Req, send: Send, next: () => void) => void;
export type Route = { method: string; template: string; handler: Handler };

// "/orders/:id" against "/orders/7" gives { id: "7" }; against "/orders" or "/menu/7" it gives null.
export function matchPath(template: string, path: string): Record<string, string> | null {
  const want = template.split("/");
  const got = path.split("/");
  if (want.length !== got.length) return null;
  const params: Record<string, string> = {};
  for (let i = 0; i < want.length; i++) {
    if (want[i].startsWith(":")) params[want[i].slice(1)] = decodeURIComponent(got[i]);
    else if (want[i] !== got[i]) return null;
  }
  return params;
}

export function startServer(routes: Route[], middleware: Middleware[] = []) {
  const server = http.createServer(async (raw, res) => {
    const send: Send = (status, body, headers = {}) => {
      res.writeHead(status, { "content-type": "application/json", ...headers }).end(JSON.stringify(body));
    };
    // Stage one: bytes into a request. node:http has already read the request line and headers; we read the body.
    const url = new URL(raw.url ?? "/", "http://localhost");
    let text = "";
    for await (const chunk of raw) text += chunk;
    let body: unknown;
    try {
      body = text ? JSON.parse(text) : undefined;
    } catch {
      return send(400, { error: "body is not JSON" });
    }
    const req: Req = { method: raw.method ?? "GET", path: url.pathname, headers: raw.headers, params: {}, query: url.searchParams, body };

    // The chain: middleware i runs, and its next() runs middleware i + 1. After the last one comes routing.
    const run = (i: number): void => {
      if (i < middleware.length) return middleware[i](req, send, () => run(i + 1));
      const matches = routes.flatMap((r) => {
        const params = matchPath(r.template, req.path);
        return params ? [{ route: r, params }] : [];
      });
      if (matches.length === 0) return send(404, { error: "not found" });
      const hit = matches.find((m) => m.route.method === req.method);
      if (!hit) return send(405, { error: "method not allowed" }, { allow: matches.map((m) => m.route.method).join(", ") });
      req.params = hit.params;
      hit.route.handler(req, send);
    };
    run(0);
  });
  server.listen(0, "127.0.0.1");
  return {
    ready: new Promise<string>((resolve) => server.once("listening", () => resolve(`http://127.0.0.1:${(server.address() as { port: number }).port}`))),
    close: () => new Promise<void>((resolve) => {
      server.closeAllConnections();
      server.close(() => resolve());
    }),
  };
}

// ---------- Mama Put's first three routes, and three pieces of middleware. ----------

type Order = { id: number; customer: string; dish: string; plates: number; status: "pending" | "paid" };

export function mamaPutRoutes(): Route[] {
  const orders = new Map<number, Order>([
    [1, { id: 1, customer: "ada", dish: "jollof", plates: 2, status: "paid" }],
    [2, { id: 2, customer: "ada", dish: "egusi", plates: 1, status: "pending" }],
  ]);
  return [
    {
      method: "GET", template: "/orders", // the query string filters: /orders?status=paid
      handler: (req, send) => {
        const status = req.query.get("status");
        send(200, [...orders.values()].filter((o) => o.customer === req.customer && (!status || o.status === status)));
      },
    },
    {
      method: "GET", template: "/orders/:id", // the path names one order
      handler: (req, send) => {
        const order = orders.get(Number(req.params.id));
        if (!order || order.customer !== req.customer) return send(404, { error: "no such order" });
        send(200, order);
      },
    },
    {
      method: "POST", template: "/orders", // the body carries the new order
      handler: (req, send) => {
        const { dish, plates } = req.body as { dish: string; plates: number };
        const order: Order = { id: orders.size + 1, customer: req.customer!, dish, plates, status: "pending" };
        orders.set(order.id, order);
        send(201, order, { location: `/orders/${order.id}` });
      },
    },
  ];
}

// Writes one line per request, then hands on.
export const logger = (lines: string[]): Middleware => (req, _send, next) => {
  lines.push(`${req.method} ${req.path} customer=${req.customer}`);
  next();
};

// Answers 401 and stops the chain if there's no customer; otherwise records who it is and hands on.
export const auth: Middleware = (req, send, next) => {
  const customer = /^Bearer (\w+)$/.exec(req.headers.authorization ?? "")?.[1];
  if (!customer) return send(401, { error: "log in first" }); // no next(): the handler never runs
  req.customer = customer;
  next();
};

// A bug on purpose: it neither answers nor calls next(), so the request waits forever.
export const forgetful: Middleware = (req) => {
  req.headers["x-seen"] = "yes";
};
