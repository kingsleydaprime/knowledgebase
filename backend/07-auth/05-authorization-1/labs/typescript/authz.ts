export type Role = "customer" | "kitchen" | "admin";
export type User = { id: number; role: Role; kitchenId?: number };
export type Order = { id: number; customerId: number; kitchenId: number; address: string; status: "cooking" | "ready" };
export type Answer = { status: 200 | 401 | 403 | 404; body?: unknown };

// What each role may do. The role comes from the session, never from the request.
export const PERMISSIONS: Record<Role, string[]> = {
  customer: ["order:read"],
  kitchen: ["order:read", "order:mark-ready"],
  admin: ["order:read", "order:mark-ready", "order:refund"],
};
export const can = (u: User, permission: string) => PERMISSIONS[u.role].includes(permission);

// The first way: check the role, then fetch the order by the id in the URL. Any customer can read any order.
export function getOrderRoleOnly(user: User | null, orders: Order[], id: number): Answer {
  if (!user) return { status: 401 };
  if (!can(user, "order:read")) return { status: 403 };
  const o = orders.find((x) => x.id === id);
  return o ? { status: 200, body: o } : { status: 404 };
}

// Whose order is it to see? The customer who placed it, the kitchen cooking it, or an admin.
const mayRead = (u: User, o: Order) =>
  u.role === "admin" || (u.role === "customer" && o.customerId === u.id) || (u.role === "kitchen" && o.kitchenId === u.kitchenId);

// The careful way: the role, then this order. Someone else's order is 404, the same as one that doesn't exist.
export function getOrder(user: User | null, orders: Order[], id: number): Answer {
  if (!user) return { status: 401 };
  if (!can(user, "order:read")) return { status: 403 };
  const o = orders.find((x) => x.id === id);
  return o && mayRead(user, o) ? { status: 200, body: o } : { status: 404 };
}

// Changing an order: if you may see it but not do this, 403 (hiding an order you can see is pointless).
export function markReady(user: User | null, orders: Order[], id: number): Answer {
  if (!user) return { status: 401 };
  const o = orders.find((x) => x.id === id);
  if (!o || !mayRead(user, o)) return { status: 404 };
  if (!can(user, "order:mark-ready")) return { status: 403 };
  o.status = "ready";
  return { status: 200, body: o };
}

// A list is filtered by who's asking, as part of fetching it. In SQL: WHERE customer_id = $1.
export const listOrders = (user: User, orders: Order[]) => orders.filter((o) => mayRead(user, o));
