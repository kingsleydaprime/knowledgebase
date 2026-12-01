// The honest boundary: errors in the code's own words with one table that turns them into status codes, a parser
// that turns untrusted JSON into a typed order or lists everything wrong with it, ownership checked in the query, and
// response shapes that list the fields allowed to leave.

// ---------- Errors. Only toHttp knows about status codes. ----------

export class AppError extends Error {}
export class NotFoundError extends AppError {}
export class OutOfStockError extends AppError {}
export class UnauthorizedError extends AppError {}
export class BadRequestError extends AppError {}
export class PayloadTooLargeError extends AppError {}
export class TooManyRequestsError extends AppError {}
export class ValidationError extends AppError {
  issues: string[];
  constructor(issues: string[]) {
    super(issues.join("; "));
    this.issues = issues;
  }
}
export class MethodNotAllowedError extends AppError {
  allow: string[];
  constructor(allow: string[]) {
    super(`allowed: ${allow.join(", ")}`);
    this.allow = allow;
  }
}

export type HttpError = { status: number; body: Record<string, unknown>; headers?: Record<string, string> };

// Stage 8 in one place. Anything not on the list is a bug: 500, a plain message, and the request id to quote.
export function toHttp(err: unknown, requestId: string): HttpError {
  if (err instanceof ValidationError) return { status: 422, body: { error: "invalid input", issues: err.issues } };
  if (err instanceof BadRequestError) return { status: 400, body: { error: err.message } };
  if (err instanceof UnauthorizedError) return { status: 401, body: { error: "unauthorized" }, headers: { "www-authenticate": "Bearer" } };
  if (err instanceof NotFoundError) return { status: 404, body: { error: "not found" } };
  if (err instanceof MethodNotAllowedError) return { status: 405, body: { error: "method not allowed" }, headers: { allow: err.allow.join(", ") } };
  if (err instanceof OutOfStockError) return { status: 409, body: { error: "out of stock" } };
  if (err instanceof PayloadTooLargeError) return { status: 413, body: { error: "body too large" } };
  if (err instanceof TooManyRequestsError) return { status: 429, body: { error: "too many requests" }, headers: { "retry-after": "1" } };
  return { status: 500, body: { error: "internal error", requestId } };
}

// ---------- Stage 5: parse, don't validate. ----------

export type Plates = number & { readonly __brand: "Plates" }; // only parseCreateOrder makes one
export type CreateOrder = { dish: string; plates: Plates };

// Turns untrusted JSON into a CreateOrder, or says everything that's wrong with it at once.
export function parseCreateOrder(input: unknown): CreateOrder {
  if (typeof input !== "object" || input === null || Array.isArray(input)) throw new ValidationError(["body must be a JSON object"]);
  const fields = input as Record<string, unknown>;
  const issues: string[] = [];
  for (const key of Object.keys(fields)) {
    if (key !== "dish" && key !== "plates") issues.push(`unknown field: ${key}`); // an allowlist: no mass assignment
  }
  const { dish, plates } = fields;
  if (typeof dish !== "string" || !/^[a-z-]{1,30}$/.test(dish)) issues.push("dish must be a name like jollof");
  if (typeof plates !== "number" || !Number.isInteger(plates) || plates < 1 || plates > 100) issues.push("plates must be a whole number from 1 to 100");
  if (issues.length > 0) throw new ValidationError(issues);
  return { dish: dish as string, plates: plates as Plates };
}

// ---------- The records, and stage 7's response shapes. ----------

export type User = { id: string; name: string; email: string; passwordHash: string }; // the hash must never leave
export type Order = { id: string; customerId: string; dish: string; plates: number; status: "placed"; internalNotes: string };

export function toUserResponse(user: User) {
  return { id: user.id, name: user.name, email: user.email }; // an allowlist of fields, never `return user`
}

export function toOrderResponse(order: Order) {
  return { id: order.id, dish: order.dish, plates: order.plates, status: order.status };
}

export function seedStore() {
  const users = new Map<string, User>([
    ["token-ada", { id: "c7", name: "Ada", email: "ada@example.test", passwordHash: "$scrypt$16384$c2FsdA$aGFzaA" }],
    ["token-bola", { id: "c8", name: "Bola", email: "bola@example.test", passwordHash: "$scrypt$16384$c2FsdDI$aGFzaDI" }],
  ]);
  const orders = new Map<string, Order>([
    ["o1", { id: "o1", customerId: "c7", dish: "jollof", plates: 1, status: "placed", internalNotes: "fraud score 0.12" }],
    ["o2", { id: "o2", customerId: "c8", dish: "egusi", plates: 2, status: "placed", internalNotes: "fraud score 0.81" }],
  ]);
  const stock = new Map([["jollof", 3], ["egusi", 10]]); // plates left
  return {
    users,
    orders,
    stock,
    // The IDOR-shaped query: any order, whoever asks.
    findById: (id: string) => orders.get(id),
    // Ownership in the query itself: only an order this customer owns. Someone else's looks exactly like a missing one.
    findOwned: (id: string, customerId: string) => {
      const order = orders.get(id);
      return order?.customerId === customerId ? order : undefined;
    },
  };
}
