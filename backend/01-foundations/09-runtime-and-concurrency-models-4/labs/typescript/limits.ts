// The limits that are really in charge of concurrency, whatever the model: how many calls you let out at once,
// and how many database connections there are. Plus the wait for a connection, measured, because nothing else shows it.

// A downstream service that counts how many calls it has in progress at once.
export function fakeDownstream(ms: number) {
  const state = { inFlight: 0, maxInFlight: 0 };
  return {
    state,
    call: async () => {
      state.inFlight++;
      state.maxInFlight = Math.max(state.maxInFlight, state.inFlight);
      await new Promise((resolve) => setTimeout(resolve, ms));
      state.inFlight--;
    },
  };
}

// Like Promise.all(items.map(fn)), but with at most `limit` calls in progress: a fixed set of workers pulling from a queue.
export async function mapLimit<T, R>(items: T[], limit: number, fn: (item: T) => Promise<R>): Promise<R[]> {
  const results: R[] = new Array(items.length);
  let next = 0;
  const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
    while (next < items.length) {
      const i = next++; // safe without a lock: nothing else runs between reading and adding on one thread
      results[i] = await fn(items[i]);
    }
  });
  await Promise.all(workers);
  return results;
}

// A connection pool: `size` connections, first come first served, recording how long each caller waited for one.
export class Pool {
  waitsMs: number[] = [];
  #free: number;
  #queue: (() => void)[] = [];

  constructor(size: number) {
    this.#free = size;
  }

  async use<R>(fn: () => Promise<R>): Promise<R> {
    const asked = performance.now();
    if (this.#free > 0) this.#free--;
    else await new Promise<void>((resolve) => this.#queue.push(resolve)); // a connection is handed over directly on release
    this.waitsMs.push(performance.now() - asked);
    try {
      return await fn();
    } finally {
      const nextInLine = this.#queue.shift();
      if (nextInLine) nextInLine();
      else this.#free++;
    }
  }
}
