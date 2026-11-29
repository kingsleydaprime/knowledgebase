// A tiny LSM tree. Writes go to a memtable in memory; when it's full it is written out once, sorted, as a
// run that is never changed again. A read checks the memtable, then the runs from newest to oldest.
// `null` is a tombstone: "this key was deleted".
type Entry = [key: string, value: string | null];

export class LsmStore {
  memtable = new Map<string, string | null>();
  runs: Entry[][] = []; // newest first; each run is sorted by key
  written = { flushed: 0, compacted: 0 }; // entries written to disk, by flushes and by compaction
  memLimit: number;

  constructor(memLimit: number) {
    this.memLimit = memLimit;
  }

  put(key: string, value: string | null): void {
    this.memtable.set(key, value);
    if (this.memtable.size >= this.memLimit) this.flush();
  }

  delete(key: string): void {
    this.put(key, null); // can't remove it from an old run, so write a tombstone
  }

  flush(): void {
    const run = [...this.memtable].sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    this.runs.unshift(run); // one sorted file, written in one go
    this.written.flushed += run.length;
    this.memtable.clear();
  }

  get(key: string): { value: string | undefined; runsChecked: number } {
    if (this.memtable.has(key)) return { value: this.memtable.get(key) ?? undefined, runsChecked: 0 };
    let runsChecked = 0;
    for (const run of this.runs) {
      runsChecked++;
      const found = find(run, key);
      if (found) return { value: found[1] ?? undefined, runsChecked }; // the newest copy wins
    }
    return { value: undefined, runsChecked };
  }

  // Merge every run into one: keep only the newest copy of each key, and drop tombstones,
  // since no older run is left for them to hide.
  compact(): void {
    const newest = new Map<string, string | null>();
    for (const run of [...this.runs].reverse()) for (const [k, v] of run) newest.set(k, v); // newer overwrite older
    const merged = [...newest].filter(([, v]) => v !== null).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0));
    this.runs = [merged];
    this.written.compacted += merged.length;
  }
}

// Binary search in one sorted run: about log2(n) steps, like a B-tree inside one file.
function find(run: Entry[], key: string): Entry | undefined {
  let lo = 0;
  let hi = run.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    if (run[mid][0] === key) return run[mid];
    if (run[mid][0] < key) lo = mid + 1;
    else hi = mid - 1;
  }
  return undefined;
}
