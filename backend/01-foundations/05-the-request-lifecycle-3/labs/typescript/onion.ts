// The onion that every framework's middleware chain is: each middleware gets `next`, which runs everything inside it.
// Code before `await next()` runs on the way in, code after it on the way out.
export type Next = () => Promise<void>;
export type Middleware<C> = (ctx: C, next: Next) => Promise<void>;

export function compose<C>(stack: Middleware<C>[]): (ctx: C) => Promise<void> {
  return (ctx) => {
    let last = -1;
    const run = async (i: number): Promise<void> => {
      if (i <= last) throw new Error("next() called twice");
      last = i;
      if (i < stack.length) await stack[i](ctx, () => run(i + 1));
    };
    return run(0);
  };
}

// The smallest context: a list each layer writes to, so we can see the order things ran in.
export type Traced = { trace: string[] };

// A layer that says when it goes in and when it comes out.
export const layer = (name: string): Middleware<Traced> => async (ctx, next) => {
  ctx.trace.push(`${name} in`);
  await next();
  ctx.trace.push(`${name} out`); // skipped if anything inside throws
};

// A timer that records every request, failures too, because it stops the clock in a `finally`.
export const timing = (durations: number[]): Middleware<Traced> => async (ctx, next) => {
  const start = performance.now();
  try {
    await next();
  } finally {
    durations.push(performance.now() - start);
    ctx.trace.push("timing out (finally)");
  }
};

// Catches whatever is thrown inside it and writes it down instead.
export const catcher: Middleware<Traced> = async (ctx, next) => {
  try {
    await next();
  } catch (err) {
    ctx.trace.push(`caught: ${(err as Error).message}`);
  }
};
