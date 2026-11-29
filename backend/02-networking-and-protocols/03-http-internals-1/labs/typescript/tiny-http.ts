import net from "node:net";

export type Request = { method: string; path: string; headers: Record<string, string>; body: string };

// "POST /orders HTTP/1.1\r\nHost: ...\r\n..." -> method, path and headers.
export function parseHead(head: string): Omit<Request, "body"> {
  const [requestLine, ...headerLines] = head.split("\r\n");
  const [method, path] = requestLine.split(" ");
  const headers: Record<string, string> = {};
  for (const line of headerLines) {
    const colon = line.indexOf(":");
    headers[line.slice(0, colon).trim().toLowerCase()] = line.slice(colon + 1).trim();
  }
  return { method, path, headers };
}

export function respond(status: number, reason: string, body: string): string {
  return (
    `HTTP/1.1 ${status} ${reason}\r\n` +
    `Content-Type: application/json\r\n` +
    `Content-Length: ${Buffer.byteLength(body)}\r\n` + // bytes, not characters
    `Connection: close\r\n` +
    `\r\n` +
    body
  );
}

function route(req: Request): string {
  if (req.method === "GET" && req.path === "/menu") {
    return respond(200, "OK", JSON.stringify({ jollof: "₦1500", suya: "₦2000" }));
  }
  if (req.method === "POST" && req.path === "/orders") {
    try {
      const order = JSON.parse(req.body);
      return respond(201, "Created", JSON.stringify({ dish: order.dish, qty: order.qty }));
    } catch {
      return respond(400, "Bad Request", JSON.stringify({ error: "body is not JSON" }));
    }
  }
  return respond(404, "Not Found", JSON.stringify({ error: "no such page" }));
}

export function startServer(port = 8080): net.Server {
  const server = net.createServer((socket) => {
    let data = Buffer.alloc(0);
    socket.on("data", (chunk: Buffer) => {
      data = Buffer.concat([data, chunk]);
      const end = data.indexOf("\r\n\r\n");
      if (end === -1) return; // the headers haven't all arrived yet
      const head = parseHead(data.subarray(0, end).toString("latin1"));
      const length = Number(head.headers["content-length"] ?? 0);
      const body = data.subarray(end + 4);
      if (body.length < length) return; // the body hasn't all arrived yet
      socket.end(route({ ...head, body: body.subarray(0, length).toString("utf8") }));
    });
    socket.on("error", () => socket.destroy());
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on http://localhost:8080"));
}
