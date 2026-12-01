import { monitorEventLoopDelay } from "node:perf_hooks";

// A V8 CPU profile (.cpuprofile, written by `node --cpu-prof`) is a tree of call frames and, every sample
// interval, which frame was on top of the stack. A function's self time is how many samples it was on top for.
type ProfileNode = { id: number; callFrame: { functionName: string; url: string }; hitCount?: number };
export function selfTimeByFunction(profile: { nodes: ProfileNode[]; samples: number[]; timeDeltas: number[] }) {
  const byNode = new Map<number, number>();
  profile.samples.forEach((id, i) => byNode.set(id, (byNode.get(id) ?? 0) + (profile.timeDeltas[i] ?? 0)));
  const byName = new Map<string, number>();
  for (const n of profile.nodes) {
    const name = `${n.callFrame.functionName || "(anonymous)"} ${n.callFrame.url.split("/").pop()}`;
    byName.set(name, (byName.get(name) ?? 0) + (byNode.get(n.id) ?? 0) / 1000);   // microseconds → ms
  }
  return [...byName].sort((a, b) => b[1] - a[1]);
}

// How long callbacks waited to run while `work` ran: the event loop's delay. A busy loop delays every
// request on the process, not just the one doing the work.
export async function loopDelayDuring(work: () => Promise<void>) {
  const h = monitorEventLoopDelay({ resolution: 10 });
  h.enable();
  await work();
  h.disable();
  return { p99ms: h.percentile(99) / 1e6, maxMs: h.max / 1e6 };
}
