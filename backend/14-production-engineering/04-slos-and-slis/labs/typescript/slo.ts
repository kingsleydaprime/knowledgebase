// One minute of traffic: how many requests, and how many were bad (a 5xx, or slower than the target).
export type Minute = { total: number; bad: number };

// The SLI: the share of requests that were good, over some minutes.
export function sli(m: Minute[]) {
  const total = m.reduce((t, x) => t + x.total, 0), bad = m.reduce((t, x) => t + x.bad, 0);
  return { total, bad, good: (total - bad) / total };
}

// The error budget: how many bad requests an objective (say 0.999) allows over these minutes, and how much of
// it has been spent.
export function budget(objective: number, m: Minute[]) {
  const { total, bad } = sli(m);
  const allowed = Math.round((1 - objective) * total);
  return { allowed, spent: bad, left: allowed - bad, spentShare: bad / allowed };
}

// Burn rate over the last `window` minutes up to minute `end`: how many times faster than "exactly on budget"
// bad requests are arriving. 1 means the budget runs out exactly at the end of the period; 14.4 means a
// 30-day budget would be gone in about 2 days.
export function burnRate(m: Minute[], end: number, window: number, objective: number) {
  const slice = m.slice(Math.max(0, end - window + 1), end + 1);
  const { total, bad } = sli(slice);
  return total === 0 ? 0 : (bad / total) / (1 - objective);
}

// Multi-window burn-rate alerts, as in Google's SRE workbook: a page when both the last hour and the last
// 5 minutes burn at more than 14.4 times the rate (fast and still happening), a ticket when both the last
// 6 hours and the last 30 minutes burn at more than 6 (slow but steady). Returns the minute each alert starts.
export function alerts(m: Minute[], objective: number) {
  const out: { minute: number; kind: "page" | "ticket" }[] = [];
  let paging = false, ticketing = false;
  for (let i = 0; i < m.length; i++) {
    const page = burnRate(m, i, 60, objective) > 14.4 && burnRate(m, i, 5, objective) > 14.4;
    const ticket = burnRate(m, i, 360, objective) > 6 && burnRate(m, i, 30, objective) > 6;
    if (page && !paging) out.push({ minute: i, kind: "page" });
    if (ticket && !ticketing && !page) out.push({ minute: i, kind: "ticket" });
    paging = page;
    ticketing = ticket;
  }
  return out;
}

// The alert most teams write first: page whenever the last 5 minutes' error rate passes `threshold`.
export function naiveAlerts(m: Minute[], threshold: number) {
  const out: number[] = [];
  let on = false;
  for (let i = 0; i < m.length; i++) {
    const { total, bad } = sli(m.slice(Math.max(0, i - 4), i + 1));
    const fire = bad / total > threshold;
    if (fire && !on) out.push(i);
    on = fire;
  }
  return out;
}
