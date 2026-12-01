import { createHmac, randomBytes } from "node:crypto";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import type pg from "pg";

const SECRET = "lab-only-secret";
const sign = (body: string) => createHmac("sha256", SECRET).update(body).digest("base64url");

// Two ways to remember who's logged in.
//   "signed": a token holding the customer id and an expiry, signed so it can't be forged. Nothing is stored,
//             so nothing can be taken back: logging out only asks the browser to forget it.
//   "stored": a random session id, kept in the sessions table. Logging out, changing the password or deleting
//             the account deletes rows, and the id stops working at once.
export function accountsApi(db: pg.Pool, mode: "signed" | "stored", o: { noStore: boolean }) {
  async function whoIs(req: IncomingMessage): Promise<number | null> {
    const token = (req.headers.cookie ?? "").match(/session=([^;]+)/)?.[1];
    if (!token) return null;
    if (mode === "signed") {
      const [body, sig] = token.split(".");
      const [id, exp] = Buffer.from(body, "base64url").toString().split(":");
      return sig === sign(body) && Number(exp) > Date.now() ? Number(id) : null;
    }
    const { rows } = await db.query("SELECT customer_id FROM sessions WHERE id = $1 AND expires_at > now()", [token]);
    return rows[0] ? Number(rows[0].customer_id) : null;
  }
  async function startSession(customer: number) {
    if (mode === "signed") {
      const body = Buffer.from(`${customer}:${Date.now() + 7 * 86_400_000}`).toString("base64url");
      return `${body}.${sign(body)}`;
    }
    const id = randomBytes(24).toString("base64url");
    await db.query("INSERT INTO sessions VALUES ($1, $2, now() + interval '7 days')", [id, customer]);
    return id;
  }

  return createServer(async (req, res: ServerResponse) => {
    const send = (status: number, body: object, headers: Record<string, string> = {}) => {
      res.writeHead(status, { "content-type": "application/json", ...headers });
      res.end(JSON.stringify(body));
    };
    if (req.url === "/login" && req.method === "POST") {
      const token = await startSession(1);
      return send(200, { ok: true }, { "set-cookie": `session=${token}; HttpOnly; Secure; SameSite=Lax; Path=/` });
    }
    const who = await whoIs(req);
    if (!who) {
      // A browser asking for a page is sent to log in; an API call gets 401. Neither gets the page.
      if ((req.headers.accept ?? "").includes("text/html")) return send(302, {}, { location: `/login?next=${encodeURIComponent(req.url!)}` });
      return send(401, { error: "log in first" });
    }
    const token = (req.headers.cookie ?? "").match(/session=([^;]+)/)![1];
    const clear = { "set-cookie": "session=; Max-Age=0; Path=/" };
    if (req.url === "/logout" && req.method === "POST") {
      if (mode === "stored") await db.query("DELETE FROM sessions WHERE id = $1", [token]);
      return send(200, { ok: true }, clear);
    }
    if (req.url === "/password" && req.method === "POST") {
      // A new password ends every other session: if the old one leaked, its sessions shouldn't outlive it.
      if (mode === "stored") await db.query("DELETE FROM sessions WHERE customer_id = $1 AND id <> $2", [who, token]);
      return send(200, { ok: true });
    }
    if (req.url === "/account" && req.method === "DELETE") {
      await db.query("DELETE FROM customers WHERE id = $1", [who]);
      return send(200, { ok: true }, clear);
    }
    const { rows } = await db.query("SELECT email, address FROM customers WHERE id = $1", [who]);
    if (!rows[0]) return send(401, { error: "log in first" });
    // no-store: the browser must not keep this page, so the back button after logout can't show it again.
    return send(200, rows[0], o.noStore ? { "cache-control": "no-store" } : {});
  });
}
