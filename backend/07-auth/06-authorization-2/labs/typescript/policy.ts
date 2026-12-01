export type Role = "customer" | "kitchen" | "support" | "admin";
export type User = { name: string; id: number; role: Role; kitchenId?: number };
export type Order = {
  id: number; customerId: number; kitchenId: number;
  status: "placed" | "cooking" | "ready" | "delivered"; placedAt: number; totalKobo: number;
};
export type Action = "order.read" | "order.cancel" | "order.markReady" | "order.refund";
const MIN = 60_000;

// The scattered way: each handler wrote its own check, on a different day, by a different person.
export const scattered: Record<Action, (u: User, o: Order, now: number) => boolean> = {
  "order.read": (u, o) => u.role === "admin" || u.role === "support" || o.customerId === u.id || o.kitchenId === u.kitchenId,
  "order.cancel": (u, o) => u.role === "customer" && o.status === "placed",
  "order.markReady": (u, o) => u.role === "kitchen" && o.kitchenId === u.kitchenId && o.status === "cooking",
  "order.refund": (u) => u.role === "support" || u.role === "admin",
};

// The policy: every rule in one place. Each looks at the caller, the order and the time, not just the role.
export function can(u: User, action: Action, o: Order, now: number): boolean {
  const owns = u.role === "customer" && o.customerId === u.id;
  const cooks = u.role === "kitchen" && o.kitchenId === u.kitchenId;
  switch (action) {
    case "order.read": return owns || cooks || u.role === "support" || u.role === "admin";
    case "order.cancel": return owns && o.status === "placed" && now - o.placedAt <= 5 * MIN;
    case "order.markReady": return cooks && o.status === "cooking";
    case "order.refund": return u.role === "admin" || (u.role === "support" && o.totalKobo <= 2_000_000);
  }
}

// Every route names its action, and one guard runs before every handler.
// A route that names no action is refused for everyone, so forgetting fails closed.
export type Route = { method: string; path: string; action?: Action };

export function guard(route: Route, u: User | null, o: Order | undefined, now: number): 200 | 401 | 403 | 404 {
  if (!u) return 401;
  if (!route.action) return 403;
  if (!o || !can(u, "order.read", o, now)) return 404;
  return can(u, route.action, o, now) ? 200 : 403;
}

// Who may do what to one order, as a table a test can compare and a person can read.
export function matrix(check: (u: User, a: Action, o: Order, now: number) => boolean, users: User[], o: Order, now: number) {
  const actions: Action[] = ["order.read", "order.cancel", "order.markReady", "order.refund"];
  return Object.fromEntries(users.map((u) => [u.name, actions.filter((a) => check(u, a, o, now)).join(" ") || "-"]));
}
