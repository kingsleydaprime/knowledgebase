// TCP delivers a stream of bytes, not messages. This turns the stream back into
// lines: it hands out every complete line and keeps the unfinished end for later.
export class LineBuffer {
  private rest = "";
  private maxLine: number;

  constructor(maxLine = 1024) {
    this.maxLine = maxLine;
  }

  push(chunk: string): string[] {
    this.rest += chunk;
    const lines = this.rest.split("\n");
    this.rest = lines.pop() ?? ""; // the piece after the last \n is unfinished
    if (this.rest.length > this.maxLine) throw new Error("line too long");
    return lines;
  }

  get leftover(): string {
    return this.rest;
  }
}
