export type FieldError = { field: string; message: string };
export type Result<T> = { ok: true; value: T } | { ok: false; errors: FieldError[] };

// What the database stores about a customer: some of it no client should ever set, and some no client should see.
export type CustomerRow = {
  id: number; name: string; email: string; passwordHash: string;
  role: "customer" | "admin"; walletKobo: number; internalNotes: string; createdAt: Date;
};

// The two shapes on the wire: what a customer may send to change their profile, and what any client is shown.
export type UpdateProfile = { name?: string; email?: string };
export type CustomerView = { id: number; name: string; email: string; memberSince: string };

// The trusting way, in one line each: copy the body onto the row, and send the row back.
export const updateTrusting = (row: CustomerRow, body: Record<string, unknown>) => ({ ...row, ...body }) as CustomerRow;
export const showTrusting = (row: CustomerRow) => JSON.stringify(row);

// The careful way: parse the body into UpdateProfile, apply only its fields, and map the row to a view.
export function parseUpdate(input: unknown): Result<UpdateProfile> {
  const b = (typeof input === "object" && input !== null && !Array.isArray(input) ? input : {}) as Record<string, unknown>;
  const errors: FieldError[] = [];
  const out: UpdateProfile = {};
  for (const [k, v] of Object.entries(b)) {
    if (k === "name" && typeof v === "string" && v.trim().length >= 1 && v.length <= 80) out.name = v.trim();
    else if (k === "email" && typeof v === "string" && /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) out.email = v.toLowerCase();
    else if (k === "name" || k === "email") errors.push({ field: k, message: k === "name" ? "must be 1 to 80 characters" : "must be an email address" });
    else errors.push({ field: k, message: "can't be changed here" });
  }
  return errors.length ? { ok: false, errors } : { ok: true, value: out };
}

export const applyUpdate = (row: CustomerRow, u: UpdateProfile): CustomerRow => ({ ...row, ...u });

export const toView = (row: CustomerRow): CustomerView =>
  ({ id: row.id, name: row.name, email: row.email, memberSince: row.createdAt.toISOString().slice(0, 10) });
