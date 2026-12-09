// Loudness in decibels, the way sound people talk about it, turned into
// the plain multiplier (gain) that Web Audio wants.

// Every −6 dB roughly halves the signal; −20 dB is a tenth.
export function dbToGain(db: number): number {
  return 10 ** (db / 20);
}

export function gainToDb(gain: number): number {
  return 20 * Math.log10(gain);
}

export type Mix = { master: number; music: number; sfx: number };   // in dB, 0 = full

// The gain a sound on one bus really gets: its bus, then the master.
export function effectiveGain(mix: Mix, bus: "music" | "sfx"): number {
  return dbToGain(mix.master + mix[bus]);
}
