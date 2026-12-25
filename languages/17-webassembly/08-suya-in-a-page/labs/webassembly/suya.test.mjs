import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

// "?1" and "?2" make Node load the glue again, so every test gets a module of its own.
let copies = 0;
async function newSuya() {
  const { initSync, play } = await import(`./glue/suya.js?${++copies}`);
  initSync({ module: readFileSync("glue/suya_bg.wasm") });
  return (program) => {
    let printed = "";
    globalThis.show = (text) => { printed += text; };
    try {
      play(program);
      return { printed, problem: "" };
    } catch (problem) {
      return { printed, problem: `${problem.name}: ${problem.message}` };
    }
  };
}

test("functions that remember", async () => {
  const play = await newSuya();
  const { printed, problem } = play(readFileSync("suya/orders.suya", "utf8"));
  assert.equal(printed, "Table 1: 1\nTable 1: 2\nTable 2: 1\n6765\n");
  assert.equal(problem, "");
});
test("every line is shown at once, with its own letters", async () => {
  const play = await newSuya();
  const shown = [];
  play("print 1;");
  assert.equal(play(`print "₦" + 1500; print "ẹba";`).printed, "₦1500\nẹba\n");
  globalThis.show = (text) => shown.push(text);
  const { play: raw } = await import(`./glue/suya.js?${copies}`);
  raw("print 1; print 2;");
  assert.deepEqual(shown, ["1\n", "2\n"]);
});
test("a mistake comes after what was printed", async () => {
  const play = await newSuya();
  assert.deepEqual(play("print 1;\nprint rice;"), { printed: "1\n", problem: "Error: line 2: I don't know the name rice" });
  assert.equal(play("print 2;").printed, "2\n");
});
test("a function that calls itself for ever is stopped by Suya", async () => {
  const play = await newSuya();
  const tooMany = "Error: line 1: f called itself too many times";
  assert.equal(play("fn f() { return f(); } f();").problem, tooMany);
  assert.equal(play("fn f() { while true { if true { return 1 + (1 * (0 + f())); } } } f();").problem, tooMany);
});
test("after a crash the module is spoiled, and a new one works", async () => {
  const play = await newSuya();
  assert.match(play(`print ${"(".repeat(5000)}1${")".repeat(5000)};`).problem, /^R\w+Error/);
  assert.match(play("print 1;").problem, /^R\w+Error/);
  const fresh = await newSuya();
  assert.equal(fresh("print 1;").printed, "1\n");
});
