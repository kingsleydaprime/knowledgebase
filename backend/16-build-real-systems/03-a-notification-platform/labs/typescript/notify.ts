export type Channel = "sms" | "email" | "push";
export type Kind = "order_update" | "promo";              // order updates must go; promos are optional
export type Event = { id: string; customer: string; kind: Kind; text: string };
export type Provider = { name: string; send(to: string, text: string): Promise<void> };
export type Delivery = { event: string; channel: Channel; via: string; at: string };
type Prefs = Record<string, Partial<Record<Kind, Channel[]>>>;

const DEFAULT: Record<Kind, Channel[]> = { order_update: ["sms", "push"], promo: ["push"] };
const PROMOS_PER_DAY = 5;
// Lagos local hour and date, from any instant.
const lagos = (d: Date) => {
  const parts = new Intl.DateTimeFormat("en-CA", { timeZone: "Africa/Lagos", hour12: false, year: "numeric",
    month: "2-digit", day: "2-digit", hour: "2-digit" }).formatToParts(d);
  const get = (t: string) => parts.find((p) => p.type === t)!.value;
  return { day: `${get("year")}-${get("month")}-${get("day")}`, hour: Number(get("hour")) % 24 };
};

// One notification service for all of Mama Put. Each event goes through, in order: deduplication, the
// customer's preferences, the daily promo cap, quiet hours (22:00 to 07:00 Lagos time, promos only),
// then each channel's providers in turn until one succeeds.
export function notifier(o: { clock: () => Date; prefs: Prefs; providers: Record<Channel, Provider[]> }) {
  const seen = new Map<string, number>();           // event id → when it was handled
  const promosSent = new Map<string, number>();      // "customer day" → promos sent that day
  const deferred: Event[] = [];
  const deliveries: Delivery[] = [];
  const failed: { event: string; channel: Channel }[] = [];

  async function deliver(e: Event) {
    for (const channel of o.prefs[e.customer]?.[e.kind] ?? DEFAULT[e.kind]) {
      let sent = false;
      for (const p of o.providers[channel]) {
        try { await p.send(e.customer, e.text); deliveries.push({ event: e.id, channel, via: p.name, at: o.clock().toISOString() }); sent = true; break; }
        catch { /* try the next provider */ }
      }
      if (!sent) failed.push({ event: e.id, channel });          // a job retries these later
    }
  }

  return {
    deliveries, failed, deferred,
    async notify(e: Event) {
      const now = o.clock().getTime();
      if (seen.has(e.id) && now - seen.get(e.id)! < 86_400_000) return "duplicate";
      seen.set(e.id, now);
      const { day, hour } = lagos(o.clock());
      if (e.kind === "promo") {
        const key = `${e.customer} ${day}`;
        if ((promosSent.get(key) ?? 0) >= PROMOS_PER_DAY) return "over the daily limit";
        promosSent.set(key, (promosSent.get(key) ?? 0) + 1);
        if (hour >= 22 || hour < 7) { deferred.push(e); return "deferred to 07:00"; }
      }
      await deliver(e);
      return "sent";
    },
    // Run every few minutes: send deferred promos once quiet hours are over.
    async release() {
      const { hour } = lagos(o.clock());
      if (hour >= 22 || hour < 7) return 0;
      const due = deferred.splice(0);
      for (const e of due) await deliver(e);
      return due.length;
    },
  };
}
