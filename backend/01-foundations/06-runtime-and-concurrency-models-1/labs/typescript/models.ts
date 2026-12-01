// How many threads a thread-per-request server needs, and what happens when it hasn't got them. Each request in
// progress holds one thread, so Little's law gives the count, and the pool size caps how fast requests can finish.

// Little's law: the average number of requests in progress = arrival rate × time each one takes.
export function inProgress(arrivalsPerSecond: number, secondsEach: number): number {
  return arrivalsPerSecond * secondsEach;
}

// The most requests a pool can finish per second: every thread busy, each request taking secondsEach.
export function throughput(threads: number, secondsEach: number): number {
  return threads / secondsEach;
}

// How many more requests are waiting for a thread after each second. Zero while the pool keeps up.
export function queueGrowthPerSecond(arrivalsPerSecond: number, threads: number, secondsEach: number): number {
  return Math.max(0, arrivalsPerSecond - throughput(threads, secondsEach));
}

// A second at a time: who is served, and how long the line for a thread has grown.
export function simulate(arrivalsPerSecond: number, threads: number, secondsEach: number, seconds: number) {
  const rows: { second: number; waiting: number }[] = [];
  let waiting = 0;
  for (let s = 1; s <= seconds; s++) {
    waiting += queueGrowthPerSecond(arrivalsPerSecond, threads, secondsEach);
    rows.push({ second: s, waiting });
  }
  return rows;
}
