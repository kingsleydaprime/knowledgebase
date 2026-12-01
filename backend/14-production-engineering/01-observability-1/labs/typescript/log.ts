import { randomUUID } from "node:crypto";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";

const LEVELS = { debug: 10, info: 20, warn: 30, error: 40 } as const;
type Level = keyof typeof LEVELS;
// Keys whose values must never reach a log, at any depth.
const SECRET = /^(authorization|cookie|password|token|card(_?number)?|cvv|secret)$/i;

function redact(v: unknown): unknown {
  if (Array.isArray(v)) return v.map(redact);
  if (v && typeof v === "object") {
    return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, SECRET.test(k) ? "[redacted]" : redact(x)]));
  }
  return v;
}

// A structured logger: every line is one JSON object with a time, a level, a message and fields. `child`
// adds fields to every line it writes, which is how each request's lines all carry its request id.
export function logger(write: (line: string) => void, min: Level = "info", fields: Record<string, unknown> = {}) {
  const log = (level: Level, msg: string, extra: Record<string, unknown> = {}) => {
    if (LEVELS[level] < LEVELS[min]) return;
    write(JSON.stringify({ time: new Date().toISOString(), level, msg, ...(redact({ ...fields, ...extra }) as object) }));
  };
  return {
    debug: (m: string, x?: Record<string, unknown>) => log("debug", m, x),
    info: (m: string, x?: Record<string, unknown>) => log("info", m, x),
    warn: (m: string, x?: Record<string, unknown>) => log("warn", m, x),
    error: (m: string, x?: Record<string, unknown>) => log("error", m, x),
    child: (more: Record<string, unknown>) => logger(write, min, { ...fields, ...more }),
  };
}
export type Logger = ReturnType<typeof logger>;

// Wrap a handler so each request gets a request id (the caller's x-request-id if it sent one), a logger that
// stamps that id on every line, one "request finished" line with status and duration, and the id in the answer.
export function withRequestLog(base: Logger, handle: (req: IncomingMessage, res: ServerResponse, log: Logger) => Promise<void>) {
  return createServer(async (req, res) => {
    const id = String(req.headers["x-request-id"] ?? randomUUID());
    const log = base.child({ request_id: id, method: req.method, path: req.url });
    const start = performance.now();
    res.setHeader("x-request-id", id);
    try {
      await handle(req, res, log);
    } catch (e) {
      log.error("request failed", { error: (e as Error).message });
      res.statusCode = 500;
      res.end();
    }
    log.info("request finished", { status: res.statusCode, ms: Math.round(performance.now() - start) });
  });
}
