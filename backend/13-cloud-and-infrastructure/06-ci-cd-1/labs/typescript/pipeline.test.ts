// Run through ../shared/with-postgres.sh. Runs ci.sh on copies of project/, as a pipeline would on each push.
import { after, test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const report = (s: string) => console.log(`  # ${s}`);
const dirs: string[] = [];
after(() => { for (const d of dirs) rmSync(d, { recursive: true, force: true }); });
// A fresh checkout of the project, changed by `edit`, run through ci.sh.
function push(edit: (dir: string) => void = () => {}) {
  const d = mkdtempSync(join(tmpdir(), "mama-put-ci-"));
  dirs.push(d);
  cpSync(new URL("./project/", import.meta.url).pathname, d, { recursive: true });
  edit(d);
  const r = spawnSync("sh", ["ci.sh"], { cwd: d, encoding: "utf8" });
  return { code: r.status, out: r.stdout + r.stderr };
}
const change = (file: string, from: string, to: string) => (d: string) => {
  const p = join(d, file);
  const s = readFileSync(p, "utf8");
  assert.ok(s.includes(from));
  writeFileSync(p, s.replace(from, to));
};

test("the project as it is: every check passes", () => {
  const r = push();
  report(`clean push: exit ${r.code}; last line "${r.out.trim().split("\n").at(-1)}"`);
  assert.equal(r.code, 0);
});

test("a bug that lets 0 portions through: the pipeline fails and names the test", () => {
  const r = push(change("orders.ts", "portions < 1", "portions < 0"));
  report(`bug pushed: exit ${r.code}; failing test mentioned: ${/zero portions is refused/.test(r.out)}`);
  assert.notEqual(r.code, 0);
  assert.match(r.out, /zero portions is refused/);
});

test("a test left as .only: the pipeline fails before running anything", () => {
  const r = push(change("orders.test.ts", 'test("an order is saved"', 'test.only("an order is saved"'));
  report(`.only pushed: exit ${r.code}; "== tests" reached: ${r.out.includes("== tests")}`);
  assert.notEqual(r.code, 0);
  assert.ok(!r.out.includes("== tests"));
});
