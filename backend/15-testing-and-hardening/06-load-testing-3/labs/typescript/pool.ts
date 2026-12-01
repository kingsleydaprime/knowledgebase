// Log in N test customers once, before the load starts, and hand out their tokens in turn during it. The
// load then measures the menu, not the password hashing, and looks like N customers, not one.
export async function tokenPool(base: string, customers: number) {
  const tokens: string[] = [];
  for (let i = 0; i < customers; i++) {
    const r = await fetch(`${base}/login`, { method: "POST" });
    tokens.push((await r.json()).token);
  }
  let next = 0;
  return () => tokens[next++ % tokens.length];
}

// Open `n` WebSocket connections to /live and resolve once all are open. Each records when it got a message.
export async function connectMany(wsUrl: string, n: number) {
  const received: number[] = [];
  const sockets = await Promise.all(Array.from({ length: n }, () => new Promise<WebSocket>((ok, fail) => {
    const s = new WebSocket(wsUrl);
    s.onopen = () => ok(s);
    s.onerror = fail;
    s.onmessage = () => received.push(Date.now());
  })));
  return { received, close: () => sockets.forEach((s) => s.close()) };
}
