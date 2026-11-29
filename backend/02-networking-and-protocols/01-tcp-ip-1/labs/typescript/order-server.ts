import net from "node:net";

const PRICES: Record<string, number> = { jollof: 1500, suya: 2000, puff: 300 };

// Turn one line like "ORDER jollof 2" into the server's answer.
export function answer(line: string): string {
  const [command, dish, qtyText] = line.trim().split(" ");
  if (command !== "ORDER") return "ERROR unknown command";
  const price = PRICES[dish];
  const qty = Number(qtyText);
  if (price === undefined) return "ERROR unknown dish";
  if (!Number.isInteger(qty) || qty < 1) return "ERROR bad quantity";
  return `OK ${price * qty}`;
}

export function startServer(port = 4000): net.Server {
  const server = net.createServer((socket) => {
    // One call per connection: the handshake has already finished here.
    socket.setEncoding("utf8");
    socket.on("data", (chunk: string) => {
      socket.write(answer(chunk) + "\n"); // naive: assumes one chunk = one line
    });
  });
  server.listen(port);
  return server;
}

if (import.meta.main) {
  startServer().on("listening", () => console.log("listening on port 4000"));
}
