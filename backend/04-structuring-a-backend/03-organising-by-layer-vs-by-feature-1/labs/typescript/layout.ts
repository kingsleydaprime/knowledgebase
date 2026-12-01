// Two questions about a folder layout, answered by code: how many folders does one change open,
// and which imports reach into another feature's insides?

// The folders a change touches: every distinct folder among the files it edits.
export function foldersTouched(files: string[]): string[] {
  return [...new Set(files.map((f) => f.slice(0, f.lastIndexOf("/"))))].sort();
}

// The feature a file belongs to, or null if it's outside features/.
function featureOf(path: string): string | null {
  const m = path.match(/^features\/([^/]+)\//);
  return m ? m[1] : null;
}

// imports: each file, and the files it imports (already resolved to paths).
// The rules: a feature may use another feature only through that feature's index.ts,
// and shared/ may not import a feature at all.
export function violations(imports: Record<string, string[]>): string[] {
  const found: string[] = [];
  for (const [file, targets] of Object.entries(imports)) {
    const mine = featureOf(file);
    for (const target of targets) {
      const theirs = featureOf(target);
      if (theirs === null) continue; // shared/ or app code: anyone may import it
      if (file.startsWith("shared/")) {
        found.push(`${file} → ${target}: shared/ must not depend on a feature`);
      } else if (mine !== null && theirs !== mine && target !== `features/${theirs}/index.ts`) {
        found.push(`${file} → ${target}: use features/${theirs}/index.ts, not its insides`);
      }
    }
  }
  return found;
}
