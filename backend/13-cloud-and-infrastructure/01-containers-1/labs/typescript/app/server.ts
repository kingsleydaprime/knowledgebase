import { createServer } from "node:http";
import pg from "pg";

// Mama Put's API, cut down to what a container needs to show: it reads its settings from the environment,
// answers /health without a database, and /menu from PostgreSQL when DATABASE_URL is set.
const port = Number(process.env.PORT ?? 3000);
const db = process.env.DATABASE_URL ? new pg.Pool({ connectionString: process.env.DATABASE_URL }) : null;

const server = createServer(async (req, res) => {
  res.setHeader("content-type", "application/json");
  if (req.url === "/health") return res.end(JSON.stringify({ ok: true, pid: process.pid }));
  if (req.url === "/menu" && db) {
    const { rows } = await db.query("SELECT name, price_kobo FROM dishes ORDER BY name");
    return res.end(JSON.stringify(rows));
  }
  res.statusCode = 404;
  res.end("{}");
});
server.listen(port, () => console.log(`listening on ${port}`));
