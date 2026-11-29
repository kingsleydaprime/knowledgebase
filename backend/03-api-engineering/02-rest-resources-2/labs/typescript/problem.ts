import type http from "node:http";

// RFC 9457: one error shape for the whole API, so a client writes one error handler.
export type FieldError = { field: string; message: string };
export type Problem = { type: string; title: string; status: number; detail?: string; errors?: FieldError[] };

const BASE = "https://mamaput.example/problems/";

export const problems = {
  badJson: (detail: string): Problem => ({ type: BASE + "bad-json", title: "The body is not valid JSON", status: 400, detail }),
  invalid: (errors: FieldError[]): Problem => ({ type: BASE + "invalid-order", title: "The order is not valid", status: 422, errors }),
  notFound: (detail: string): Problem => ({ type: BASE + "not-found", title: "Not found", status: 404, detail }),
  conflict: (detail: string): Problem => ({ type: BASE + "wrong-state", title: "The order can't do that now", status: 409, detail }),
  internal: (): Problem => ({ type: BASE + "internal", title: "Something went wrong on our side", status: 500 }),
};

export function sendProblem(res: http.ServerResponse, p: Problem): void {
  res.writeHead(p.status, { "Content-Type": "application/problem+json" }).end(JSON.stringify(p));
}

export async function readJson(req: http.IncomingMessage): Promise<{ ok: true; value: unknown } | { ok: false; problem: Problem }> {
  let text = "";
  for await (const chunk of req) text += chunk;
  try {
    return { ok: true, value: JSON.parse(text) };
  } catch (e) {
    return { ok: false, problem: problems.badJson((e as Error).message) };
  }
}

// Collect every mistake, not just the first, so the form can mark all the bad fields at once.
export function validateOrder(body: unknown): FieldError[] {
  const b = (typeof body === "object" && body !== null ? body : {}) as Record<string, unknown>;
  const errors: FieldError[] = [];
  if (typeof b.dish !== "string" || b.dish.trim() === "") errors.push({ field: "dish", message: "must be a dish name" });
  if (!Number.isInteger(b.plates) || (b.plates as number) < 1 || (b.plates as number) > 20)
    errors.push({ field: "plates", message: "must be a whole number from 1 to 20" });
  return errors;
}

// The last line of defence: a bug becomes a plain 500, and the details stay in your logs.
export function safe(handler: http.RequestListener): http.RequestListener {
  return async (req, res) => {
    try {
      await handler(req, res);
    } catch (e) {
      console.error("unhandled error", req.method, req.url, e);
      if (!res.headersSent) sendProblem(res, problems.internal());
    }
  };
}
