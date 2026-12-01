// app.ts — all nine stages served on node:http, with the middleware order as a setting so the tests can put it wrong
// on purpose: a request id on everything, metrics by route template, one error handler, CORS, a rate limit in front
// of authentication, and a router that knows 404 from 405. It uses compose from onion.ts and the boundary pieces
// from boundary.ts, the files you wrote in the last two lessons.
import http, { type IncomingHttpHeaders, type IncomingMessage } from "node:http";
import { randomUUID } from "node:crypto";
import { compose, type Middleware } from "./onion.ts";
import {
  BadRequestError, MethodNotAllowedError, NotFoundError, OutOfStockError, PayloadTooLargeError, TooManyRequestsError,
  UnauthorizedError, parseCreateOrder, seedStore, toHttp, toOrderResponse, toUserResponse, type Order, type User,
} from "./boundary.ts";

// The context every stage reads and writes.
export type Ctx = {
  method: string;
  path: string;
  headers: IncomingHttpHeaders;
  ip: string;
  req?: IncomingMessage; // the body is still unread on here
  requestId: string;
  route?: string; // the template that matched, such as "/orders/:id"
  params: Record<string, string>;
  user?: User;
  status: number;
  body: unknown;
  responseHeaders: Record<string, string>;
};
type Mw = Middleware<Ctx>;

export type State = {
  store: ReturnType<typeof seedStore>;
  series: Map<string, number>; // "GET /orders/:id 200" → how many
  rawPaths: Set<string>; // what the series would be keyed by if we used the raw path
  logs: { requestId: string; message: string }[];
  authChecks: number;
};

// Stage 2, first of all: every request gets an id, echoed on the response and written on every log line.
export const requestId: Mw = async (ctx, next) => {
  const incoming = ctx.headers["x-request-id"];
  ctx.requestId = typeof incoming === "string" && /^[\w-]{1,64}$/.test(incoming) ? incoming : randomUUID(); // never trust it blindly
  ctx.responseHeaders["x-request-id"] = ctx.requestId;
  await next();
};

// Stage 9: count each outcome by route template. In a `finally`, so failures are counted too.
export const metrics = (state: State): Mw => async (ctx, next) => {
  try {
    await next();
  } finally {
    const key = `${ctx.method} ${ctx.route ?? "unmatched"} ${ctx.status}`;
    state.series.set(key, (state.series.get(key) ?? 0) + 1);
    state.rawPaths.add(`${ctx.method} ${ctx.path}`);
  }
};

// Wraps everything that can throw, and turns it into a response. The detail goes to the log, not the client.
export const errors = (state: State): Mw => async (ctx, next) => {
  try {
    await next();
  } catch (err) {
    const mapped = toHttp(err, ctx.requestId);
    if (mapped.status === 500) state.logs.push({ requestId: ctx.requestId, message: (err as Error).stack ?? String(err) });
    ctx.status = mapped.status;
    ctx.body = mapped.body;
    Object.assign(ctx.responseHeaders, mapped.headers);
  }
};

// Answers browsers' preflights. They carry no credentials, so this must come before anything that demands them.
export const cors = (allowedOrigin: string): Mw => async (ctx, next) => {
  if (ctx.headers.origin === allowedOrigin) ctx.responseHeaders["access-control-allow-origin"] = allowedOrigin;
  if (ctx.method === "OPTIONS" && ctx.headers["access-control-request-method"]) {
    Object.assign(ctx.responseHeaders, { "access-control-allow-methods": "GET, POST", "access-control-allow-headers": "authorization, content-type" });
    ctx.status = 204;
    return; // a preflight never reaches auth or the router
  }
  await next();
};

// A fixed window per address: a counter, cheap, so it goes in front of the expensive stages.
export const rateLimit = (limit: number, windowMs: number, now: () => number = Date.now): Mw => {
  const windows = new Map<string, { start: number; count: number }>();
  return async (ctx, next) => {
    const t = now();
    let w = windows.get(ctx.ip);
    if (!w || t - w.start >= windowMs) windows.set(ctx.ip, (w = { start: t, count: 0 }));
    if (++w.count > limit) throw new TooManyRequestsError();
    await next();
  };
};

// Stage 4a: every path needs a valid bearer token except the public ones.
export const authenticate = (state: State, publicPaths: string[]): Mw => async (ctx, next) => {
  if (!publicPaths.includes(ctx.path)) {
    state.authChecks++; // in real life a session lookup or a signature check: the expensive part
    const token = /^Bearer (\S+)$/.exec(ctx.headers.authorization ?? "")?.[1];
    ctx.user = token ? state.store.users.get(token) : undefined;
    if (!ctx.user) throw new UnauthorizedError();
  }
  await next();
};

// Stage 3: find the route. A path that exists under another method is a 405, not a 404.
type Route = { method: string; template: string; handle: (ctx: Ctx) => Promise<void> };

function match(template: string, path: string): Record<string, string> | undefined {
  const want = template.split("/");
  const got = path.split("/");
  if (want.length !== got.length) return undefined;
  const params: Record<string, string> = {};
  for (let i = 0; i < want.length; i++) {
    if (want[i].startsWith(":")) params[want[i].slice(1)] = decodeURIComponent(got[i]);
    else if (want[i] !== got[i]) return undefined;
  }
  return params;
}

export const router = (routes: Route[]): Mw => async (ctx) => {
  const candidates = routes.flatMap((r) => {
    const params = match(r.template, ctx.path);
    return params ? [{ route: r, params }] : [];
  });
  if (candidates.length === 0) throw new NotFoundError();
  const hit = candidates.find((c) => c.route.method === ctx.method);
  if (!hit) throw new MethodNotAllowedError(candidates.map((c) => c.route.method));
  ctx.route = hit.route.template;
  ctx.params = hit.params;
  await hit.route.handle(ctx);
};

// Reads the body, refusing more than `limit` bytes: by the declared length if there is one, by counting if not.
export async function readJson(ctx: Ctx, limit: number): Promise<unknown> {
  if (Number(ctx.headers["content-length"] ?? 0) > limit) throw new PayloadTooLargeError();
  let size = 0;
  const chunks: Buffer[] = [];
  for await (const chunk of ctx.req ?? []) {
    size += chunk.length;
    if (size > limit) throw new PayloadTooLargeError();
    chunks.push(chunk);
  }
  try {
    return JSON.parse(Buffer.concat(chunks).toString("utf8"));
  } catch {
    throw new BadRequestError("body is not valid JSON");
  }
}

// Stage 6: Mama Put's handlers.
function routes(state: State, bodyLimit: number): Route[] {
  const { store } = state;
  const reply = (ctx: Ctx, status: number, body: unknown) => void Object.assign(ctx, { status, body });
  return [
    { method: "GET", template: "/health", handle: async (ctx) => reply(ctx, 200, { status: "ok" }) },
    { method: "GET", template: "/me", handle: async (ctx) => reply(ctx, 200, toUserResponse(ctx.user!)) },
    {
      method: "GET", template: "/orders/:id",
      handle: async (ctx) => {
        const order = store.findOwned(ctx.params.id, ctx.user!.id);
        if (!order) throw new NotFoundError();
        reply(ctx, 200, toOrderResponse(order));
      },
    },
    {
      method: "POST", template: "/orders",
      handle: async (ctx) => {
        const input = parseCreateOrder(await readJson(ctx, bodyLimit)); // past this line, input is trusted and typed
        const left = store.stock.get(input.dish);
        if (left === undefined) throw new NotFoundError();
        if (left < input.plates) throw new OutOfStockError();
        store.stock.set(input.dish, left - input.plates);
        const order: Order = { id: `o${store.orders.size + 1}`, customerId: ctx.user!.id, ...input, status: "placed", internalNotes: "" };
        store.orders.set(order.id, order);
        reply(ctx, 201, toOrderResponse(order));
      },
    },
    {
      method: "GET", template: "/boom",
      handle: async () => {
        throw new Error("connect ECONNREFUSED db.internal:5432 as mamaput_admin"); // the kind of detail that must not leak
      },
    },
  ];
}

export const ALLOWED_ORIGIN = "https://mamaput.example";
type Parts = Record<"requestId" | "metrics" | "errors" | "cors" | "rateLimit" | "authenticate", Mw>;
export type Options = {
  rateLimit?: number; // requests per second per address
  bodyLimit?: number; // bytes
  stack?: (p: Parts) => Mw[]; // the middleware order: the default is the right one
};

export async function startApp(options: Options = {}) {
  const state: State = { store: seedStore(), series: new Map(), rawPaths: new Set(), logs: [], authChecks: 0 };
  const parts: Parts = {
    requestId,
    metrics: metrics(state),
    errors: errors(state),
    cors: cors(ALLOWED_ORIGIN),
    rateLimit: rateLimit(options.rateLimit ?? 1000, 1000),
    authenticate: authenticate(state, ["/health"]),
  };
  const order = options.stack ?? ((p: Parts) => [p.requestId, p.metrics, p.errors, p.cors, p.rateLimit, p.authenticate]);
  const app = compose<Ctx>([...order(parts), router(routes(state, options.bodyLimit ?? 1024))]);

  // Stage 1: node:http has parsed the request line and headers; build the context and run the stack.
  const server = http.createServer(async (req, res) => {
    const url = new URL(req.url ?? "/", "http://localhost");
    const ctx: Ctx = {
      method: req.method ?? "GET", path: url.pathname, headers: req.headers, ip: req.socket.remoteAddress ?? "", req,
      requestId: "", params: {}, status: 404, body: null, responseHeaders: {},
    };
    try {
      await app(ctx);
    } catch {
      Object.assign(ctx, { status: 500, body: { error: "internal error" } }); // the last resort, if errors sits too far in
    }
    const body = ctx.body === null ? "" : JSON.stringify(ctx.body);
    res.writeHead(ctx.status, { ...ctx.responseHeaders, ...(body ? { "content-type": "application/json" } : {}) });
    res.end(body);
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address() as { port: number };
  return {
    url: `http://127.0.0.1:${port}`,
    state,
    close: () => new Promise<void>((resolve) => {
      server.closeAllConnections();
      server.close(() => resolve());
    }),
  };
}
