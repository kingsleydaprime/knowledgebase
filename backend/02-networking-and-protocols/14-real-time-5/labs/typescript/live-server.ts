// Stands in for Redis PUBLISH / SUBSCRIBE: every subscriber on a channel gets every message.
export class Bus {
  private channels = new Map<string, Set<(message: string) => void>>();

  subscribe(channel: string, handler: (message: string) => void): void {
    if (!this.channels.has(channel)) this.channels.set(channel, new Set());
    this.channels.get(channel)!.add(handler);
  }

  publish(channel: string, message: string): number {
    const handlers = this.channels.get(channel) ?? new Set();
    for (const h of handlers) h(message);
    return handlers.size; // Redis also answers with the number of subscribers
  }
}

// A screen connected to one server. `buffered` is bytes queued but not yet sent,
// what a real WebSocket calls bufferedAmount.
export type Screen = { name: string; received: string[]; buffered: number; open: boolean };

export class LiveServer {
  private screens = new Set<Screen>();
  private bus: Bus | null;
  private maxBuffered: number;
  name: string;

  constructor(name: string, bus: Bus | null, maxBuffered = 1_000_000) {
    this.name = name;
    this.bus = bus;
    this.maxBuffered = maxBuffered;
    bus?.subscribe("orders", (m) => this.sendToMyScreens(m));
  }

  connect(screen: Screen): void { this.screens.add(screen); }

  orderPaid(order: number): void {
    const message = JSON.stringify({ order, status: "paid" });
    if (this.bus) this.bus.publish("orders", message); // reaches every server
    else this.sendToMyScreens(message); // only screens on THIS server
  }

  private sendToMyScreens(message: string): void {
    for (const s of this.screens) {
      if (s.buffered > this.maxBuffered) { // too slow to keep up: cut it loose
        s.open = false;
        this.screens.delete(s);
        continue;
      }
      s.received.push(message);
    }
  }

  get connections(): number { return this.screens.size; }
}
