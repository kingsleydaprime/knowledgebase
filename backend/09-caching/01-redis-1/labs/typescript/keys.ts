import { createClient } from "redis";

export type Redis = ReturnType<typeof createClient>;

export async function connect(url = process.env.REDIS_URL): Promise<Redis> {
  const r = createClient({ url });
  await r.connect();
  return r;
}

// Today's special: a string that deletes itself after `seconds`.
export async function setSpecial(r: Redis, dish: string, seconds: number) {
  await r.set("special", dish, { expiration: { type: "EX", value: seconds } });
}

// Counting how often a dish's page is viewed, two ways.
// By hand: read the number, add 1, write it back. Two requests at once both read the same number.
export async function addViewByHand(r: Redis, dish: string) {
  const n = Number((await r.get(`views:${dish}`)) ?? 0);
  await r.set(`views:${dish}`, String(n + 1));
}

// INCR: Redis adds 1 itself, one command at a time, so no request's +1 is lost.
export async function addView(r: Redis, dish: string): Promise<number> {
  return r.incr(`views:${dish}`);
}

// A dish as a hash: several named fields under one key, each readable and changeable on its own.
export async function saveDish(r: Redis, dish: string, priceKobo: number, portions: number) {
  await r.hSet(`dish:${dish}`, { price_kobo: String(priceKobo), portions: String(portions) });
}

export async function sellPortion(r: Redis, dish: string): Promise<number> {
  return r.hIncrBy(`dish:${dish}`, "portions", -1);
}
