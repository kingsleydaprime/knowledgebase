// Not in the lesson: checks that the small server gives the right files and nothing else.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import http from "node:http";
import { after, test } from "node:test";

const child = spawn(process.execPath, ["serve.mjs", "0"]);
after(() => child.kill());
const [said] = await once(child.stdout, "data");
const port = Number(/localhost:(\d+)/.exec(said)[1]);

// http.get, because fetch tidies up ".." before it sends the address.
const ask = (path) => new Promise((resolve, reject) => {
  http.get({ host: "127.0.0.1", port, path }, (response) => {
    response.resume();
    resolve([response.statusCode, response.headers["content-type"]]);
  }).on("error", reject);
});

test("the page and the module get the right kind", async () => {
  assert.deepEqual(await ask("/"), [200, "text/html; charset=utf-8"]);
  assert.deepEqual(await ask("/add.wasm"), [200, "application/wasm"]);
});
test("a missing file, another kind and another folder are refused", async () => {
  for (const path of ["/none.wasm", "/lab.json", "/../labs/make.mjs", "/..%2fmake.mjs"]) {
    assert.equal((await ask(path))[0], 404, path);
  }
});
