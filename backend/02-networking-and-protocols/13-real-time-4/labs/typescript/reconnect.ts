// How long to wait before reconnect attempt number `attempt` (1, 2, 3, ...).
export function backoffDelay(attempt: number, baseMs = 1000, capMs = 30_000): number {
  return Math.min(capMs, baseMs * 2 ** (attempt - 1));
}

// "Full jitter": wait a random time between 0 and the delay, so clients spread out.
export function withJitter(delayMs: number, random: () => number = Math.random): number {
  return Math.floor(random() * delayMs);
}

// The client side: reconnect on every drop, resume from the last event seen.
export function connectWithRetry(url: string, onEvent: (seq: number, data: string) => void) {
  let attempt = 0;
  let lastSeq = 0;
  let stopped = false;
  let ws: WebSocket;

  function open(): void {
    ws = new WebSocket(`${url}?since=${lastSeq}`);
    ws.onopen = () => { attempt = 0; }; // a good connection resets the count
    ws.onmessage = (e) => {
      const { seq, data } = JSON.parse(String(e.data));
      lastSeq = seq;
      onEvent(seq, data);
    };
    ws.onclose = () => {
      if (stopped) return;
      attempt += 1;
      setTimeout(open, withJitter(backoffDelay(attempt)));
    };
  }

  open();
  return { stop: () => { stopped = true; ws.close(); } };
}
