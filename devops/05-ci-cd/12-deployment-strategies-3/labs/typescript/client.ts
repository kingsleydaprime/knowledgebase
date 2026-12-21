const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// What a customer got from one request: "v1" if it worked, "v2 FAIL" if v2 answered with an error,
// "FAIL" if nothing answered at all.
export async function ask(url: string) {
  try {
    const r = await fetch(url);
    const text = await r.text();
    let version = "";
    try { version = JSON.parse(text).version ?? ""; } catch {}
    return r.ok ? version : version ? `${version} FAIL` : "FAIL";
  } catch {
    return "FAIL";
  }
}

// Customers: one request every `everyMs` until stopped, keeping every answer in order.
export function traffic(url: string, everyMs = 20) {
  const answers: string[] = [];
  let on = true;
  const done = (async () => { while (on) { answers.push(await ask(url)); await sleep(everyMs); } })();
  return { answers, stop: async () => { on = false; await done; } };
}
