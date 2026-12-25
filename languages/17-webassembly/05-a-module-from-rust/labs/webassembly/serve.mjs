import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const port = Number(process.argv[2] ?? 8000);
const kinds = { html: "text/html; charset=utf-8", mjs: "text/javascript", js: "text/javascript", wasm: "application/wasm" };

const server = createServer(async (request, response) => {
  const name = request.url === "/" ? "index.html" : request.url.slice(1);
  const kind = kinds[name.split(".")[1]];
  try {
    // Only names such as add.wasm and glue/buka_bg.wasm, so nobody can ask for a file outside this folder.
    if (!kind || !/^([a-z]+\/)?[a-z_]+\.[a-z]+$/.test(name)) throw new Error("not ours to give");
    const body = await readFile(name);
    response.writeHead(200, { "content-type": kind, "cache-control": "no-store" });
    response.end(body);
  } catch {
    response.writeHead(404, { "content-type": "text/plain" });
    response.end("not found\n");
  }
});

// 127.0.0.1 means: only this computer can open the page.
server.listen(port, "127.0.0.1", () => {
  console.log(`open http://localhost:${server.address().port} and press Ctrl+C here to stop`);
});
