import http from "node:http";
import crypto from "node:crypto";
import type { Duplex } from "node:stream";
import { CLOSE, PING, PONG, TEXT, decodeFrame, encodeFrame } from "./ws-frames.ts";

const GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11";

export function startServer(port = 8080) {
  const open = new Set<Duplex>();
  const server = http.createServer((req, res) => res.writeHead(426).end());

  server.on("upgrade", (req, socket) => {
    const key = String(req.headers["sec-websocket-key"]);
    const accept = crypto.createHash("sha1").update(key + GUID).digest("base64");
    socket.write(`HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ${accept}\r\n\r\n`);
    open.add(socket);

    let pending = Buffer.alloc(0);
    socket.on("data", (chunk: Buffer) => {
      pending = Buffer.concat([pending, chunk]);
      let frame: ReturnType<typeof decodeFrame>;
      while ((frame = decodeFrame(pending))) { // a chunk can hold several frames, or half of one
        pending = pending.subarray(frame.size);
        if (frame.opcode === TEXT) socket.write(encodeFrame(TEXT, frame.payload));
        else if (frame.opcode === PING) socket.write(encodeFrame(PONG, frame.payload));
        else if (frame.opcode === CLOSE) { socket.end(encodeFrame(CLOSE, frame.payload)); return; }
      }
    });
    socket.on("close", () => open.delete(socket));
    socket.on("error", () => socket.destroy());
  });

  server.listen(port);
  return { server, stop: () => { for (const s of open) s.destroy(); server.close(); } };
}
