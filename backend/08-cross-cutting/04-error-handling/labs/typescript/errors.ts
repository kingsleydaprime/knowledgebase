import type http from "node:http";
import { randomUUID } from "node:crypto";

// An error the app expects: a stable code clients can branch on, a status, and a message safe to show anyone.
export class AppError extends Error {
  code: string;
  status: number;
  headers: Record<string, string>;
  constructor(code: string, status: number, message: string, headers: Record<string, string> = {}, cause?: unknown) {
    super(message, { cause });
    this.code = code;
    this.status = status;
    this.headers = headers;
  }
}
export const notFound = (what: string) => new AppError("NOT_FOUND", 404, `No such ${what}`);
export const conflict = (code: string, message: string) => new AppError(code, 409, message);
export const unavailable = (dependency: string, cause?: unknown) =>
  new AppError("TEMPORARILY_UNAVAILABLE", 503, `We can't reach ${dependency} right now; please try again shortly`, { "Retry-After": "5" }, cause);

// Call something the API depends on with a deadline. Slow or failed, the caller gets a 503 with Retry-After,
// not a request that hangs until the client gives up, and the original error is kept as the cause for the log.
export async function call<T>(dependency: string, ms: number, work: () => Promise<T>): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  const deadline = new Promise<never>((_, reject) => {
    timer = setTimeout(() => reject(new Error(`${dependency} took longer than ${ms} ms`)), ms);
  });
  try {
    return await Promise.race([work(), deadline]);
  } catch (e) {
    throw unavailable(dependency, e);
  } finally {
    clearTimeout(timer);
  }
}

export type Route = (req: http.IncomingMessage) => Promise<{ status: number; body: unknown }>;
export type Log = (entry: Record<string, unknown>) => void;

// Every route runs inside this, and it's the only place an error becomes a response. The client gets a code,
// a safe message and a trace id; the log gets the same trace id with everything else.
export function handle(route: Route, log: Log): http.RequestListener {
  return async (req, res) => {
    const traceId = randomUUID().replaceAll("-", "");
    try {
      const { status, body } = await route(req);
      res.writeHead(status, { "Content-Type": "application/json", "X-Trace-Id": traceId }).end(JSON.stringify(body));
    } catch (e) {
      const err = e instanceof AppError ? e : new AppError("INTERNAL", 500, "Something went wrong on our side", {}, e);
      log({
        level: err.status >= 500 ? "error" : "info", traceId, method: req.method, url: req.url, status: err.status, code: err.code,
        error: err.cause instanceof Error ? err.cause.stack : err.stack,
      });
      if (res.headersSent) return void res.destroy();
      res.writeHead(err.status, { "Content-Type": "application/problem+json", "X-Trace-Id": traceId, ...err.headers }).end(JSON.stringify({
        type: `https://mamaput.example/problems/${err.code.toLowerCase().replaceAll("_", "-")}`,
        title: err.message, status: err.status, code: err.code, traceId,
      }));
    }
  };
}
