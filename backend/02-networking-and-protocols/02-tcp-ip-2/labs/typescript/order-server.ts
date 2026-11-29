import net from "node:net";
import { LineBuffer } from "./line-buffer.ts";
import { answer } from "./answer.ts";

export function startServer(port = 4000, idleMs = 30_000): net.Server {
  const server = net.createServer((socket) => {
    const buffer = new LineBuffer();
    socket.setEncoding("utf8");
    socket.setTimeout(idleMs); // a silent client gets hung up on
    socket.on("timeout", () => socket.end("ERROR idle too long\n"));
    socket.on("error", () => socket.destroy()); // a reset must not crash the server
    socket.on("data", (chunk: string) => {
      let lines: string[];
      try {
        lines = buffer.push(chunk);
      } catch {
        socket.end("ERROR line too long\n");
        return;
      }
      for (const line of lines) socket.write(answer(line) + "\n");
    });
  });
  server.maxConnections = 1000; // beyond this, new connections are refused
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on port 4000"));
}
