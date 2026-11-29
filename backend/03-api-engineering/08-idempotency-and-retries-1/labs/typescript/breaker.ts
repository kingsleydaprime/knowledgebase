// A circuit breaker wraps every call to one other service, such as the kitchen service.
export type BreakerState = "closed" | "open" | "half-open";

export class BreakerOpenError extends Error {
  constructor() {
    super("circuit open: not calling the service");
  }
}

export class CircuitBreaker {
  state: BreakerState = "closed";
  private failures = 0; // failures in a row
  private openedAt = 0;
  private failureLimit: number;
  private cooldownMs: number;
  private now: () => number;

  constructor(o: { failureLimit: number; cooldownMs: number; now?: () => number }) {
    this.failureLimit = o.failureLimit;
    this.cooldownMs = o.cooldownMs;
    this.now = o.now ?? Date.now;
  }

  async call<T>(fn: () => Promise<T>): Promise<T> {
    if (this.state === "open") {
      if (this.now() - this.openedAt < this.cooldownMs) throw new BreakerOpenError(); // fail fast, no network
      this.state = "half-open"; // cooldown over: let this one call through as a test
    } else if (this.state === "half-open") {
      throw new BreakerOpenError(); // a test call is already out; don't pile on
    }
    try {
      const result = await fn();
      this.state = "closed";
      this.failures = 0;
      return result;
    } catch (e) {
      this.failures++;
      if (this.state === "half-open" || this.failures >= this.failureLimit) {
        this.state = "open";
        this.openedAt = this.now();
      }
      throw e;
    }
  }
}

// Retries at every layer multiply: 3 tries at each of 3 layers is 27 calls to the bottom one.
export function callsReachingBottom(triesPerLayer: number, layers: number): number {
  return triesPerLayer ** layers;
}
