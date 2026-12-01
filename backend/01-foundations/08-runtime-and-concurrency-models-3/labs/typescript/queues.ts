// Two queues inside Node that most people never see: libuv's thread pool, where file, DNS and crypto work waits for
// one of 4 threads, and the microtask queue, which the loop empties completely before it runs any timer or I/O.
import { pbkdf2 } from "node:crypto";

// Starts `tasks` pbkdf2 hashes at once and returns when each finished, in ms from the start. pbkdf2 runs on libuv's
// thread pool, which has 4 threads unless UV_THREADPOOL_SIZE says otherwise, set before the pool is first used.
export async function hashCompletionTimes(tasks: number, iterations = 100_000): Promise<number[]> {
  const start = performance.now();
  const done = Array.from({ length: tasks }, (_, i) => new Promise<number>((resolve, reject) => {
    pbkdf2(`password ${i}`, "salt", iterations, 32, "sha256", (err) => (err ? reject(err) : resolve(performance.now() - start)));
  }));
  return (await Promise.all(done)).sort((a, b) => a - b);
}

// Runs `steps` steps, each followed by an await, with a 0 ms timer set before the first. Returns how many steps had
// run when the timer fired. `await null` resumes as a microtask, and the loop runs every queued microtask before any
// timer, so the timer waits for all of them; yielding with setImmediate every `yieldEvery` steps lets it in.
export async function stepsBeforeTimer(steps: number, yieldEvery?: number): Promise<number> {
  let done = 0;
  let firedAt = -1;
  const fired = new Promise<void>((resolve) => setTimeout(() => {
    firedAt = done;
    resolve();
  }, 0));
  for (let i = 0; i < steps; i++) {
    done++;
    if (yieldEvery && done % yieldEvery === 0) await new Promise((resolve) => setImmediate(resolve));
    else await null;
  }
  await fired;
  return firedAt;
}

// `node queues.ts hashes 4` prints the completion times, with whatever UV_THREADPOOL_SIZE it was started with.
if (process.argv[2] === "hashes") {
  console.log(JSON.stringify(await hashCompletionTimes(Number(process.argv[3]))));
}
