import { randomBytes } from "node:crypto";

// One timed step of a request, in one service. Spans with the same traceId are one request's whole journey;
// parentId says which span called this one.
export type Span = { traceId: string; spanId: string; parentId: string | null; service: string; name: string;
                     start: number; end: number; sampled: boolean };

const hex = (bytes: number) => randomBytes(bytes).toString("hex");

// Where finished spans go. In production an OpenTelemetry exporter sends them to Jaeger, Tempo or a vendor.
export const collected: Span[] = [];

// W3C Trace Context: "00-<trace id, 32 hex>-<parent span id, 16 hex>-<flags: 01 sampled, 00 not>".
export const traceparent = (s: Span) => `00-${s.traceId}-${s.spanId}-${s.sampled ? "01" : "00"}`;
export function parseTraceparent(h: string | null | undefined) {
  const m = /^00-([0-9a-f]{32})-([0-9a-f]{16})-0([01])$/.exec(h ?? "");
  return m ? { traceId: m[1], parentId: m[2], sampled: m[3] === "1" } : null;
}

// Keep 1 trace in `every`, decided once, from the trace id, by the first service. Every later service follows
// the sampled flag in the header, so a trace is kept whole or not at all.
export const sampleFor = (traceId: string, every: number) => parseInt(traceId.slice(0, 8), 16) % every === 0;

// Start a span: a child of `parent` (a span in this service, or one parsed from an incoming header), or the
// root of a new trace. `run` does the work; the span ends when it finishes, even if it throws.
export async function span<T>(service: string, name: string,
                              parent: { traceId: string; spanId?: string; parentId?: string; sampled: boolean } | null,
                              run: (s: Span) => Promise<T>, every = 1): Promise<T> {
  const traceId = parent?.traceId ?? hex(16);
  const s: Span = { traceId, spanId: hex(8), parentId: parent ? (parent.spanId ?? parent.parentId ?? null) : null,
                    service, name, start: performance.now(), end: 0, sampled: parent ? parent.sampled : sampleFor(traceId, every) };
  try {
    return await run(s);
  } finally {
    s.end = performance.now();
    if (s.sampled) collected.push(s);
  }
}

// The span in a trace whose own time, not counting its children, is the longest: usually where to look first.
export function slowestStep(trace: Span[]) {
  const self = (s: Span) => (s.end - s.start) -
    trace.filter((c) => c.parentId === s.spanId).reduce((t, c) => t + (c.end - c.start), 0);
  return [...trace].sort((a, b) => self(b) - self(a))[0];
}
