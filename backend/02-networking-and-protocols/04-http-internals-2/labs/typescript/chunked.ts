import http from "node:http";

// Each chunk: its size in hexadecimal, \r\n, the bytes, \r\n. A size of 0 ends the body.
export function encodeChunked(parts: string[]): Buffer {
  const pieces: Buffer[] = [];
  for (const part of parts) {
    const bytes = Buffer.from(part);
    pieces.push(Buffer.from(bytes.length.toString(16) + "\r\n"), bytes, Buffer.from("\r\n"));
  }
  pieces.push(Buffer.from("0\r\n\r\n"));
  return Buffer.concat(pieces);
}

export function decodeChunked(wire: Buffer): Buffer {
  const body: Buffer[] = [];
  let at = 0;
  while (true) {
    const lineEnd = wire.indexOf("\r\n", at);
    if (lineEnd === -1) throw new Error("incomplete chunk size line");
    const size = parseInt(wire.subarray(at, lineEnd).toString("latin1"), 16);
    if (Number.isNaN(size)) throw new Error("bad chunk size");
    if (size === 0) return Buffer.concat(body);
    const start = lineEnd + 2;
    body.push(wire.subarray(start, start + size));
    at = start + size + 2; // skip the bytes and their \r\n
  }
}

// Node switches to chunked by itself when you write before you know the length.
export function startServer(port = 8080): http.Server {
  const server = http.createServer((req, res) => {
    res.setHeader("Content-Type", "text/plain");
    res.write("Jollof rice ");
    setTimeout(() => res.end("is ready"), 50); // the rest comes later
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on http://localhost:8080"));
}
