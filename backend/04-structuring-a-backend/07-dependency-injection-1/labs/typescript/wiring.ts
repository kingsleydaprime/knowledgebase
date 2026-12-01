// Dependency injection for Mama Put's orders: each class is handed what it needs,
// and one function, the composition root, builds the real ones.
export type Line = { dish: string; plates: number };

// ---- what the service needs, described by what it does ----
export interface Pots {
  platesLeft(dish: string): number;
  take(dish: string, plates: number): void;
}
export interface Sms {
  send(phone: string, text: string): Promise<void>;
}

// ---- the service: handed its tools through the constructor ----
export class OrdersService {
  pots: Pots;
  sms: Sms;
  constructor(pots: Pots, sms: Sms) {
    this.pots = pots;
    this.sms = sms;
  }
  async place(phone: string, lines: Line[]): Promise<string> {
    for (const line of lines) {
      if (this.pots.platesLeft(line.dish) < line.plates) return `sold out: ${line.dish}`;
    }
    for (const line of lines) this.pots.take(line.dish, line.plates);
    await this.sms.send(phone, `Mama Put: ${lines.map((l) => `${l.plates} ${l.dish}`).join(", ")} is on its way`);
    return "placed";
  }
}

// ---- the real implementations ----
export class MemoryPots implements Pots {
  plates: Record<string, number>;
  constructor(plates: Record<string, number>) {
    this.plates = { ...plates };
  }
  platesLeft(dish: string) {
    return this.plates[dish] ?? 0;
  }
  take(dish: string, plates: number) {
    this.plates[dish] -= plates;
  }
}

export class HttpSms implements Sms {
  url: string;
  constructor(url: string) {
    this.url = url;
  }
  async send(phone: string, text: string) {
    const res = await fetch(this.url, { method: "POST", body: JSON.stringify({ phone, text }) });
    if (!res.ok) throw new Error(`SMS provider answered ${res.status}`);
  }
}

// ---- for contrast: a service that builds its own tools ----
export class WeldedOrdersService extends OrdersService {
  constructor() {
    super(new MemoryPots({ jollof: 10 }), new HttpSms(process.env.SMS_URL ?? "http://127.0.0.1:9/sms"));
  }
}

// ---- the composition root: the only code that calls `new` on a real implementation ----
export type Config = { smsUrl: string; pots: Record<string, number> };

export function compose(config: Config, overrides: { sms?: Sms } = {}) {
  const pots = new MemoryPots(config.pots); // one pot, shared by everything that needs it
  const sms = overrides.sms ?? new HttpSms(config.smsUrl);
  const orders = new OrdersService(pots, sms);
  return { orders, pots };
}
