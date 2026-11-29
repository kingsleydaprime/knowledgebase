export type Event = { seq: number; data: string };

// Keeps the last `keep` events, each with a number, so a screen that reconnects
// can ask "what happened after event 41?" instead of missing orders.
export class OrderFeed {
  private events: Event[] = [];
  private nextSeq = 1;
  private keep: number;

  constructor(keep = 1000) {
    this.keep = keep;
  }

  publish(data: string): Event {
    const event = { seq: this.nextSeq++, data };
    this.events.push(event);
    if (this.events.length > this.keep) this.events.shift();
    return event;
  }

  // Everything after `seq`, or "too-old" if we've already forgotten some of it:
  // then the screen must reload the full list (the snapshot) and start again.
  since(seq: number): Event[] | "too-old" {
    const oldest = this.events[0]?.seq ?? this.nextSeq;
    if (seq < oldest - 1) return "too-old";
    return this.events.filter((e) => e.seq > seq);
  }
}

// Server side of the heartbeat: a screen that hasn't answered a ping in time is dead.
export class Heartbeat {
  private lastPong: number;
  private timeoutMs: number;

  constructor(now: number, timeoutMs = 30_000) {
    this.lastPong = now;
    this.timeoutMs = timeoutMs;
  }

  pong(now: number): void { this.lastPong = now; }
  isDead(now: number): boolean { return now - this.lastPong > this.timeoutMs; }
}
