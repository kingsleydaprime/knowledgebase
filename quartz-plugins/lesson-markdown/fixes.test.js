import assert from "node:assert/strict";
import { test } from "node:test";
import { pictureFromTop, splitMathFences } from "./fixes.js";

const lines = (...all) => all.join("\n");

test("both $$ of a block get their own line, with the indent", () => {
  assert.equal(splitMathFences(lines("   $$\\begin{aligned}", "   a &= b", "   \\end{aligned}$$", "after")),
    lines("   $$", "   \\begin{aligned}", "   a &= b", "   \\end{aligned}", "   $$", "after"));
});
test("a block may be open or closed properly at one end only", () => {
  assert.equal(splitMathFences(lines("$$x +", "y", "$$", "after")), lines("$$", "x +", "y", "$$", "after"));
  assert.equal(splitMathFences(lines("$$", "x", "y$$", "after")), lines("$$", "x", "y", "$$", "after"));
});
test("good blocks, one-line maths and code stay the same", () => {
  for (const same of [lines("$$", "x", "$$"), "$$x$$ (4 marks)", "costs $5 or $$x$$", lines("```bash", "echo $$", "$$x", "```"), lines("~~~", "```", "$$x", "~~~")]) {
    assert.equal(splitMathFences(same), same);
  }
});
test("after a code block, blocks are mended again", () => {
  assert.equal(splitMathFences(lines("```", "$$x", "```", "$$a", "b$$")), lines("```", "$$x", "```", "$$", "a", "b", "$$"));
});

test("pictures are found from the lesson's own folder", () => {
  const page = "languages/x/01-y/index.md";
  assert.equal(pictureFromTop("../images/a.svg", page), "languages/x/images/a.svg");
  assert.equal(pictureFromTop("images/a.svg", "graphics/01-z.md"), "graphics/images/a.svg");
  assert.equal(pictureFromTop("./a.png", page), "languages/x/01-y/a.png");
  assert.equal(pictureFromTop("../../../other/images/a.svg", page), "other/images/a.svg");
});
test("web addresses and paths out of the vault stay the same", () => {
  for (const url of ["https://a.b/c.png", "data:image/png;base64,AA", "/a.png", "../../../../a.png"]) {
    assert.equal(pictureFromTop(url, "languages/x/01-y/index.md"), url);
  }
});
