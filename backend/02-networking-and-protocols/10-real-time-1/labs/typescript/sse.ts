import http from "node:http";

export function startSse(port = 8080, heartbeatMs = 15_000) {
  const screens = new Set<http.ServerResponse>();

  const server = http.createServer((req, res) => {
    if (req.url !== "/events") {
      res.writeHead(404).end();
      return;
    }
    res.writeHead(200, {
      "Content-Type": "text/event-stream", // this response never really ends
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
    });
    res.write(": connected\n\n"); // a line starting with ":" is a comment
    screens.add(res);
    const beat = setInterval(() => res.write(": heartbeat\n\n"), heartbeatMs);
    req.on("close", () => { // the screen went away: stop writing to it
      clearInterval(beat);
      screens.delete(res);
    });
  });

  // Every event: an id, a name, the data, then a blank line to say "event over".
  function publish(id: number, event: string, data: unknown): void {
    for (const res of screens) res.write(`id: ${id}\nevent: ${event}\ndata: ${JSON.stringify(data)}\n\n`);
  }

  server.listen(port);
  return { server, publish, screens };
}
