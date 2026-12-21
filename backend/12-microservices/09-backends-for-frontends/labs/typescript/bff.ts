import { createServer } from "node:http";
import type { Call, Screen, Urls } from "./app-screens.ts";

// One BFF server per client, serving that client's screens. The gateway in front has already checked the
// login and set x-customer-id; the BFF passes it on to every service, so each service still decides what this
// customer may see. Totals, discounts and every other rule come from the services: a BFF only shapes.
export function bff(screens: Record<string, Screen>, u: Urls) {
  return createServer(async (req, res) => {
    const [, name, id] = req.url!.match(/^\/([a-z-]+)\/(\d+)$/) ?? [];
    const screen = screens[name];
    if (!screen) { res.statusCode = 404; return res.end("{}"); }
    const call: Call = async (url) => {
      const r = await fetch(url, { headers: { "x-customer-id": String(req.headers["x-customer-id"]) } });
      if (!r.ok) throw new Error(`${url} answered ${r.status}`);
      return r.json();
    };
    try {
      const body = JSON.stringify(await screen(call, u, id));
      res.setHeader("content-type", "application/json");
      res.end(body);
    } catch {
      res.statusCode = 502;
      res.end(JSON.stringify({ error: "a service failed" }));
    }
  });
}
