import { createServer, type IncomingMessage } from "node:http";

const MAX_JSON = 16 * 1024, MAX_PHOTO = 5 * 1024 * 1024, MAX_TEXT = 2000;
// The first bytes of real image files. A file's name and its Content-Type are whatever the sender typed.
const IMAGE = [{ type: "jpeg", magic: [0xff, 0xd8, 0xff] }, { type: "png", magic: [0x89, 0x50, 0x4e, 0x47] }];

class TooLarge extends Error {}
// Read a request body, keeping at most `limit` bytes: past that, the rest is read and thrown away (never held
// in memory) and the request is refused with 413. A server under attack can close the connection instead.
async function readBody(req: IncomingMessage, limit: number) {
  const chunks: Buffer[] = [];
  let size = 0;
  for await (const c of req as AsyncIterable<Buffer>) {
    size += c.length;
    if (size <= limit) chunks.push(c);
  }
  if (size > limit) throw new TooLarge();
  return Buffer.concat(chunks);
}

// Mama Put's review, photo, dish and order endpoints. `careful: false` trusts what arrives, as a first
// version often does; `careful: true` checks each thing before using it.
export function api(careful: boolean) {
  const reviews: unknown[] = [], photos: Buffer[] = [];
  return createServer(async (req, res) => {
    const send = (status: number, body: object) => { res.statusCode = status; res.setHeader("content-type", "application/json"); res.end(JSON.stringify(body)); };
    const url = new URL(req.url!, "http://mama-put");
    try {
      if (url.pathname === "/reviews" && req.method === "POST") {
        const raw = careful ? await readBody(req, MAX_JSON) : await readBody(req, Infinity);
        const r = JSON.parse(raw.toString() || "{}");
        if (careful) {
          const errors: Record<string, string> = {};
          if (!Number.isInteger(r.rating) || r.rating < 1 || r.rating > 5) errors.rating = "a whole number from 1 to 5";
          if (typeof r.text !== "string" || r.text.trim() === "") errors.text = "required";
          else if (r.text.length > MAX_TEXT) errors.text = `at most ${MAX_TEXT} characters`;
          if (r.website !== undefined && !/^https?:\/\//i.test(String(r.website))) errors.website = "must start with http:// or https://";
          if (Object.keys(errors).length) return send(400, { errors });
        }
        reviews.push({ rating: r.rating, text: r.text.trim(), website: r.website });
        return send(201, { saved: reviews.length });
      }
      if (url.pathname === "/photos" && req.method === "POST") {
        const body = await readBody(req, careful ? MAX_PHOTO : Infinity);
        if (careful && !IMAGE.some((i) => i.magic.every((b, k) => body[k] === b))) {
          return send(415, { error: "only JPEG or PNG photos" });
        }
        photos.push(body);
        return send(201, { bytes: body.length });
      }
      const dish = url.pathname.match(/^\/dishes\/([^/]+)$/);
      if (dish) {
        const id = Number(dish[1]);
        if (careful && !Number.isInteger(id)) return send(404, { error: "no such dish" });
        const found = [{ id: 1, name: "jollof" }].find((d) => d.id === id);
        if (!found) return careful ? send(404, { error: "no such dish" }) : send(200, (found as any).name);
        return send(200, found);
      }
      if (url.pathname === "/orders") {
        const mine: unknown[] = [];                                // a brand-new customer has none
        if (!careful && mine.length === 0) return send(404, { error: "not found" });
        return send(200, { orders: mine });
      }
      send(404, { error: "no such route" });
    } catch (e) {
      if (e instanceof TooLarge) return send(413, { error: "too large" });
      send(500, { error: "something went wrong" });
    }
  });
}
