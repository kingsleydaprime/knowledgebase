import { randomBytes } from "node:crypto";
import { createServer } from "node:http";

// The clock as something passed in. Production passes `() => new Date()`; a test passes a clock it controls.
export type Clock = () => Date;

// Password reset links that last one hour.
export function resetLinks(clock: Clock) {
  const issued = new Map<string, { email: string; expires: number }>();
  return {
    issue(email: string) {
      const token = randomBytes(16).toString("hex");
      issued.set(token, { email, expires: clock().getTime() + 60 * 60 * 1000 });
      return token;
    },
    redeem(token: string) {
      const t = issued.get(token);
      if (!t || clock().getTime() >= t.expires) return null;
      issued.delete(token);                    // a link works once
      return t.email;
    },
  };
}

// "Was this order placed today?" The first version compares UTC dates; Mama Put's day is Lagos's day (UTC+1).
export const isTodayUtc = (placed: Date, clock: Clock) =>
  placed.toISOString().slice(0, 10) === clock().toISOString().slice(0, 10);
const lagosDate = (d: Date) => new Intl.DateTimeFormat("en-CA", { timeZone: "Africa/Lagos" }).format(d);
export const isTodayLagos = (placed: Date, clock: Clock) => lagosDate(placed) === lagosDate(clock());

// GET /orders/:id for a customer identified by their token. The first version checks the caller is logged
// in, and forgets to check the order is theirs. The second answers 404 for someone else's order, so it
// doesn't even confirm the order exists.
const ORDERS = new Map([[512, { id: 512, customer: "ada", total: 3000, address: "12 Herbert Macaulay Way" }],
                        [513, { id: 513, customer: "bola", total: 1500, address: "4 Awolowo Road" }]]);
const TOKENS = new Map([["token-ada", "ada"], ["token-bola", "bola"]]);
export function ordersApi(checkOwner: boolean) {
  return createServer((req, res) => {
    const who = TOKENS.get((req.headers.authorization ?? "").replace("Bearer ", ""));
    const send = (status: number, body: object) => { res.statusCode = status; res.end(JSON.stringify(body)); };
    if (!who) return send(401, { error: "log in first" });
    const order = ORDERS.get(Number(req.url!.split("/").pop()));
    if (!order || (checkOwner && order.customer !== who)) return send(404, { error: "no such order" });
    send(200, order);
  });
}
