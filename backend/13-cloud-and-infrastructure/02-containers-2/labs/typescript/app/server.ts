import { createServer } from "node:http";

// Mama Put's API from Containers 1, now with its settings read from the environment, and a clean stop.
//   PORT            where to listen (default 3000)
//   GREETING        a setting that differs between environments, to show the same image configured twice
//   HANDLE_SIGTERM  "1" to stop cleanly on SIGTERM; anything else leaves Node's default, to compare
const port = Number(process.env.PORT ?? 3000);
const greeting = process.env.GREETING ?? "hello";
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

const server = createServer(async (req, res) => {
  if (req.url === "/slow") await sleep(1500);   // a request still running when the stop arrives
  res.setHeader("content-type", "application/json");
  res.end(JSON.stringify({ greeting, pid: process.pid, uid: process.getuid?.() }));
});
server.listen(port, () => console.log(`listening on ${port} as pid ${process.pid}`));

if (process.env.HANDLE_SIGTERM === "1") {
  process.on("SIGTERM", () => {
    console.log("SIGTERM: finishing requests in flight, then exiting");
    server.close(() => process.exit(0));          // stop accepting; exit once the last request is answered
  });
}
