import { createServer } from "node:http";

const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// A backend that answers one request at a time, taking `ms` for each, like a busy single process from lesson 01.
// Requests that arrive while it's busy wait in its line. `ms` is the only difference between a fast and a slow one.
export function kitchen(name: string, ms: number) {
  let line = Promise.resolve();
  return createServer((req, res) => {
    line = line.then(async () => {
      await sleep(ms);
      res.setHeader("content-type", "application/json");
      res.end(JSON.stringify({ kitchen: name }));
    });
  });
}
