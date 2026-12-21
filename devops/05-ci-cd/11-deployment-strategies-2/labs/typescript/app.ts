import { createServer } from "node:http";
import type { AddressInfo } from "node:net";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));
export type App = { url: string; version: string; stop: () => Promise<void> };

// One instance of Mama Put's API. It takes `bootMs` to start (loading the menu, warming caches) before it can
// answer, and answers with its version. A `broken` one answers every request with a 500.
export async function startApp(version: string, bootMs: number, broken = false): Promise<App> {
  await sleep(bootMs);
  const server = createServer((_, res) => {
    res.statusCode = broken ? 500 : 200;
    res.end(JSON.stringify({ version }));
  });
  await new Promise<void>((ok) => server.listen(0, "127.0.0.1", () => ok()));
  return {
    url: `http://127.0.0.1:${(server.address() as AddressInfo).port}`,
    version,
    // Stop taking new connections; requests already in flight finish first.
    stop: () => new Promise<void>((ok) => { server.close(() => ok()); server.closeIdleConnections(); }),
  };
}
