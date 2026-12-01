import { createServer, type IncomingMessage, type ServerResponse } from "node:http";

type Labels = Record<string, string>;
const key = (l: Labels) => Object.entries(l).sort().map(([k, v]) => `${k}="${v}"`).join(",");

// A counter only goes up: requests served, orders placed, errors. Each set of label values is its own series.
export class Counter {
  series = new Map<string, number>();
  name: string;
  help: string;
  constructor(name: string, help: string) { this.name = name; this.help = help; }
  inc(labels: Labels, by = 1) { const k = key(labels); this.series.set(k, (this.series.get(k) ?? 0) + by); }
  render() {
    return [`# HELP ${this.name} ${this.help}`, `# TYPE ${this.name} counter`,
            ...[...this.series].map(([k, v]) => `${this.name}{${k}} ${v}`)];
  }
}

// A histogram counts observations into buckets ("how many took 50 ms or less"), so percentiles can be worked
// out later from the counts, across every copy of the server, without keeping every single timing.
export class Histogram {
  counts = new Map<string, number[]>();
  sums = new Map<string, number>();
  name: string;
  help: string;
  buckets: number[];
  constructor(name: string, help: string, buckets = [5, 10, 25, 50, 100, 250, 500, 1000, 2500]) {
    this.name = name; this.help = help; this.buckets = buckets;
  }
  observe(labels: Labels, value: number) {
    const k = key(labels);
    const c = this.counts.get(k) ?? new Array(this.buckets.length + 1).fill(0);
    const i = this.buckets.findIndex((b) => value <= b);
    c[i === -1 ? this.buckets.length : i]++;                  // the last slot is "more than the largest bucket"
    this.counts.set(k, c);
    this.sums.set(k, (this.sums.get(k) ?? 0) + value);
  }
  // The q-th quantile (0.99 for p99), estimated as Prometheus's histogram_quantile does: find the bucket the
  // q-th observation falls in, and interpolate linearly inside it.
  quantile(q: number, labels: Labels) {
    const c = this.counts.get(key(labels))!;
    const total = c.reduce((a, b) => a + b, 0);
    let rank = q * total, below = 0;
    for (let i = 0; i < c.length; i++) {
      if (below + c[i] >= rank) {
        const lo = i === 0 ? 0 : this.buckets[i - 1], hi = this.buckets[i] ?? this.buckets.at(-1)!;
        return lo + (hi - lo) * ((rank - below) / c[i]);
      }
      below += c[i];
    }
    return this.buckets.at(-1)!;
  }
  mean(labels: Labels) {
    const c = this.counts.get(key(labels))!;
    return this.sums.get(key(labels))! / c.reduce((a, b) => a + b, 0);
  }
  render() {
    const out = [`# HELP ${this.name} ${this.help}`, `# TYPE ${this.name} histogram`];
    for (const [k, c] of this.counts) {
      let running = 0;
      this.buckets.forEach((b, i) => { running += c[i]; out.push(`${this.name}_bucket{${k},le="${b}"} ${running}`); });
      running += c[this.buckets.length];
      out.push(`${this.name}_bucket{${k},le="+Inf"} ${running}`, `${this.name}_sum{${k}} ${this.sums.get(k)}`,
               `${this.name}_count{${k}} ${running}`);
    }
    return out;
  }
}

export const requests = new Counter("http_requests_total", "Requests answered, by route and status.");
export const duration = new Histogram("http_request_duration_ms", "Time to answer, in milliseconds, by route.");

// Wrap a handler to count every request and time it, labelled by route (the pattern, never the raw path,
// which would make a new series for every order id), and serve all metrics at GET /metrics.
export function withMetrics(route: (url: string) => string,
                            handle: (req: IncomingMessage, res: ServerResponse) => Promise<void>) {
  return createServer(async (req, res) => {
    if (req.url === "/metrics") {
      res.setHeader("content-type", "text/plain; version=0.0.4");
      return res.end([...requests.render(), ...duration.render()].join("\n") + "\n");
    }
    const start = performance.now();
    await handle(req, res).catch(() => { res.statusCode = 500; res.end(); });
    const r = route(req.url!);
    requests.inc({ route: r, status: String(res.statusCode) });
    duration.observe({ route: r }, performance.now() - start);
  });
}
