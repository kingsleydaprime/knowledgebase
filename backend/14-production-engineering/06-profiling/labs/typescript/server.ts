import { createServer } from "node:http";

// Mama Put's menu search, with two problems planted in it, as real code has.
type Dish = { id: number; name: string; tags: string[] };
const MENU: Dish[] = Array.from({ length: 2000 }, (_, i) => ({ id: i, name: `dish ${i}`, tags: [`tag${i % 40}`, `tag${i % 7}`] }));

// Problem 1, CPU: for each dish found, look through every dish again for others sharing a tag.
// Up to 2,000 × 2,000 comparisons a request.
export function relatedDishes(id: number) {
  const dish = MENU[id];
  const hasTag = (t: string) => dish.tags.includes(t);
  const sharesTag = (d: Dish) => d.id !== id && d.tags.some(hasTag);
  return MENU.filter(sharesTag).slice(0, 5).map((d) => d.id);
}
// The fix: build an index from tag to dishes once, and look up instead of searching.
const byTag = new Map<string, number[]>();
for (const d of MENU) for (const t of d.tags) byTag.set(t, [...(byTag.get(t) ?? []), d.id]);
export function relatedDishesIndexed(id: number) {
  const out = new Set<number>();
  for (const t of MENU[id].tags) for (const other of byTag.get(t)!) { if (other !== id) out.add(other); if (out.size === 5) break; }
  return [...out].slice(0, 5);
}
export function searchMenu(q: string, related = relatedDishes) {
  return MENU.filter((d) => d.name.includes(q)).map((d) => ({ ...d, related: related(d.id) }));
}

// Problem 2, memory: every search result is kept "for later", and nothing ever removes them.
export const recent: unknown[] = [];

const server = createServer((req, res) => {
  const q = new URL(req.url!, "http://x").searchParams.get("q") ?? "";
  const result = searchMenu(q);
  if (process.env.LEAK === "1") recent.push(result);
  (globalThis as { gc?: () => void }).gc?.();            // with --expose-gc: measure live memory, not garbage
  res.setHeader("content-type", "application/json");
  res.end(JSON.stringify({ count: result.length, heap: process.memoryUsage().heapUsed }));
});

if (process.argv[1] === import.meta.filename) {
  server.listen(Number(process.env.PORT), "127.0.0.1", () => process.send?.("ready"));
  process.on("SIGTERM", () => server.close(() => process.exit(0)));   // a clean exit writes the CPU profile
}
