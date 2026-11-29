import http from "node:http";
import crypto from "node:crypto";
import type { Duplex } from "node:stream";

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"; // fixed by the WebSocket standard, RFC 6455

export function acceptValue(key: string): string {
  return crypto.createHash("sha1").update(key + GUID).digest("base64");
}

export function startServer(port = 8080) {
  const open = new Set<Duplex>();
  const server = http.createServer((req, res) => {
    res.writeHead(426, { Upgrade: "websocket" }).end("this address only speaks WebSocket");
  });

  server.on("upgrade", (req, socket) => {
    const key = req.headers["sec-websocket-key"];
    if (req.headers.upgrade?.toLowerCase() !== "websocket" || typeof key !== "string") {
      socket.end("HTTP/1.1 400 Bad Request\r\n\r\n");
      return;
    }
    socket.write(
      "HTTP/1.1 101 Switching Protocols\r\n" +
      "Upgrade: websocket\r\n" +
      "Connection: Upgrade\r\n" +
      `Sec-WebSocket-Accept: ${acceptValue(key)}\r\n\r\n`,
    );
    // From here on this socket carries WebSocket frames, not HTTP (next lesson).
    open.add(socket);
    socket.on("close", () => open.delete(socket));
    socket.on("error", () => socket.destroy());
  });

  function stop(): void {
    for (const s of open) s.destroy();
    server.close();
  }

  server.listen(port);
  return { server, stop };
}
