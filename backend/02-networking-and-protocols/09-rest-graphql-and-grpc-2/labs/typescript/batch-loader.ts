// Collects every load() made in the same tick, then fetches them all in ONE call.
export class BatchLoader<K, V> {
  private waiting: { key: K; resolve: (v: V) => void; reject: (e: unknown) => void }[] = [];
  private fetchMany: (keys: K[]) => Promise<V[]>;

  constructor(fetchMany: (keys: K[]) => Promise<V[]>) {
    this.fetchMany = fetchMany;
  }

  load(key: K): Promise<V> {
    return new Promise((resolve, reject) => {
      if (this.waiting.length === 0) queueMicrotask(() => this.flush());
      this.waiting.push({ key, resolve, reject });
    });
  }

  private async flush(): Promise<void> {
    const batch = this.waiting;
    this.waiting = [];
    const unique = [...new Set(batch.map((w) => w.key))];
    try {
      const values = await this.fetchMany(unique);
      const byKey = new Map(unique.map((k, i) => [k, values[i]]));
      for (const w of batch) w.resolve(byKey.get(w.key)!);
    } catch (e) {
      for (const w of batch) w.reject(e);
    }
  }
}
