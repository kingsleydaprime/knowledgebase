import { posix } from "path";

/**
 * Put `$$` alone on its line when a maths block runs over several lines.
 *
 *     $$\begin{aligned}          $$
 *     a &= b              ->     \begin{aligned}
 *     \end{aligned}$$            a &= b
 *                                \end{aligned}
 *                                $$
 *
 * remark-math drops what follows an opening `$$` and never sees the closing one, so the rest
 * of the page becomes one broken formula. Code blocks and `$$x$$` on one line are left alone.
 * EruditeMe has the same rules in src/lib/markdown/math-fences.ts: change both together.
 */
export function splitMathFences(markdown) {
  const out = [];
  let code = null; // the character of the open code fence, if we're inside one
  let inMath = false;

  for (const line of markdown.split("\n")) {
    const indent = line.match(/^\s*/)[0];
    const text = line.slice(indent.length).trimEnd();

    const fence = text.match(/^(`{3,}|~{3,})/);
    if (!inMath && fence) {
      if (code === null) code = fence[1][0];
      else if (text.startsWith(code.repeat(3))) code = null;
      out.push(line);
    } else if (code !== null) {
      out.push(line);
    } else if (text === "$$") {
      inMath = !inMath;
      out.push(line);
    } else if (!inMath && text.startsWith("$$") && !text.slice(2).includes("$$")) {
      inMath = true;
      out.push(`${indent}$$`, `${indent}${text.slice(2)}`);
    } else if (inMath && text.endsWith("$$")) {
      inMath = false;
      out.push(`${indent}${text.slice(0, -2)}`, `${indent}$$`);
    } else {
      out.push(line);
    }
  }
  return out.join("\n");
}

/**
 * The path of a picture from the top of the vault. `page` is the lesson's own path:
 * "../images/a.svg" in "languages/x/01-y/index.md" is "languages/x/images/a.svg".
 * Web addresses, and paths that lead out of the vault, stay as they are.
 */
export function pictureFromTop(url, page) {
  if (/^([a-z][a-z0-9+.-]*:|\/|#)/i.test(url)) return url;
  const path = posix.join(posix.dirname(page), url);
  return path.startsWith("../") ? url : path;
}
