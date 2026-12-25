// No services needed: the server runs inside this process, and the test reads its /metrics like Prometheus would.
import { after, before, test } from "node:test";
import assert from "node:assert/strict";
import type { AddressInfo } from "node:net";
import { Counter, duration, requests, withMetrics } from "./metrics.ts";

const report = (s: string) => console.log(`  # ${s}`);
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
let url = "", server: ReturnType<typeof withMetrics>;

// GET /orders/:id: 98 in 100 take about 10 ms, 2 in 100 take 800 ms (a slow payment provider), and 3 in 100 fail.
before(async () => {
  server = withMetrics((u) => (u.startsWith("/orders/") ? "/orders/:id" : u), async (req, res) => {
    const id = Number(req.url!.split("/").pop());
    await sleep(id % 50 === 7 ? 800 : 8 + (id % 5));
    res.statusCode = id % 100 < 3 ? 500 : 200;
    res.end("{}");
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  url = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  for (let batch = 0; batch < 10; batch++) {
    await Promise.all(Array.from({ length: 100 }, (_, i) => fetch(`${url}/orders/${batch * 100 + i}`)));
  }
});

after(() => server.close());

test("the average looks healthy; the p99 shows the customers who waited", () => {
  const mean = duration.mean({ route: "/orders/:id" });
  const p50 = duration.quantile(0.5, { route: "/orders/:id" });
  const p99 = duration.quantile(0.99, { route: "/orders/:id" });
  report(`1,000 orders: mean ${mean.toFixed(0)} ms, p50 ${p50.toFixed(0)} ms, p99 ${p99.toFixed(0)} ms`);
  assert.ok(mean < 50, `${mean}`);
  assert.ok(p50 < 25, `${p50}`);
  assert.ok(p99 >= 500, `${p99}`);
});

test("/metrics is plain text a Prometheus server can scrape, and the counts add up", async () => {
  const text = await (await fetch(`${url}/metrics`)).text();
  const line = (re: RegExp) => Number(text.match(re)?.[1]);
  const ok = line(/http_requests_total\{route="\/orders\/:id",status="200"\} (\d+)/);
  const failed = line(/http_requests_total\{route="\/orders\/:id",status="500"\} (\d+)/);
  const count = line(/http_request_duration_ms_count\{route="\/orders\/:id"\} (\d+)/);
  report(`scraped: ${ok} × 200, ${failed} × 500, histogram count ${count}; error rate ${(failed / (ok + failed) * 100).toFixed(1)}%`);
  assert.match(text, /# TYPE http_requests_total counter/);
  assert.match(text, /# TYPE http_request_duration_ms histogram/);
  assert.equal(ok + failed, 1000);
  assert.equal(failed, 30);
  assert.equal(count, 1000);
});

test("labelling by the raw path makes one series per order; by the route, one", () => {
  const byPath = new Counter("bad_requests_total", "labelled by raw path");
  for (let i = 0; i < 1000; i++) byPath.inc({ path: `/orders/${i}` });
  const byRoute = [...requests.series.keys()].filter((k) => k.includes("/orders/:id")).length;
  report(`series: ${byPath.series.size} labelled by path, ${byRoute} labelled by route and status`);
  assert.equal(byPath.series.size, 1000);
  assert.equal(byRoute, 2);
});
