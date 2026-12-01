import { createHmac, timingSafeEqual } from "node:crypto";
import { createServer, request, type IncomingMessage, type ServerResponse } from "node:http";

// A login token: "<customer id>.<signature>". Only the gateway and the login service know the secret.
export function sign(customer: string, secret: string) {
  return `${customer}.${createHmac("sha256", secret).update(customer).digest("base64url")}`;
}
function verify(token: string | undefined, secret: string): string | null {
  const [customer, sig] = (token ?? "").replace(/^Bearer /, "").split(".");
  if (!customer || !sig) return null;
  const good = Buffer.from(sign(customer, secret).split(".")[1]);
  const given = Buffer.from(sig);
  return good.length === given.length && timingSafeEqual(good, given) ? customer : null;
}

export type Options = {
  routes: Record<string, string>;   // path prefix -> service address, e.g. "/menu" -> "http://10.0.0.5:3000"
  secret: string;
  perSecond: number;                // requests a customer may make each second
  aggregate?: (path: string, customer: string, call: (url: string) => Promise<any>) => Promise<unknown> | null;
};

// The one front door. In order, for each request: check the login, count it against the customer's rate,
// then either answer it by calling several services (aggregate) or pass it to the one service its path names.
// Services trust the x-customer-id header because only the gateway can reach them and it always sets it.
export function gateway(o: Options) {
  const used = new Map<string, { second: number; n: number }>();
  const server = createServer(async (req: IncomingMessage, res: ServerResponse) => {
    const send = (status: number, body: unknown) => { res.statusCode = status; res.end(JSON.stringify(body)); };
    const customer = verify(req.headers.authorization, o.secret);
    if (!customer) return send(401, { error: "log in first" });

    const second = Math.floor(Date.now() / 1000);
    const u = used.get(customer);
    const n = u && u.second === second ? u.n + 1 : 1;
    used.set(customer, { second, n });
    if (n > o.perSecond) return send(429, { error: "slow down" });

    const call = async (url: string) => {
      const r = await fetch(url, { headers: { "x-customer-id": customer } });
      if (!r.ok) throw new Error(`${url} answered ${r.status}`);
      return r.json();
    };
    const combined = o.aggregate?.(req.url!, customer, call);
    if (combined) return combined.then((body) => send(200, body), () => send(502, { error: "a service failed" }));

    const prefix = Object.keys(o.routes).find((p) => req.url!.startsWith(p + "/"));
    if (!prefix) return send(404, { error: "no such route" });
    const target = new URL(req.url!.slice(prefix.length), o.routes[prefix]);
    const headers = { ...req.headers, "x-customer-id": customer };   // whatever the client sent is replaced
    delete headers.authorization;
    const up = request(target, { method: req.method, headers }, (a) => { res.writeHead(a.statusCode!, a.headers); a.pipe(res); });
    up.on("error", () => send(502, { error: "service unavailable" }));
    req.pipe(up);
  });
  return server;
}
