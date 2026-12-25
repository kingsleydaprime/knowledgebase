const memory = new WebAssembly.Memory({ initial: 1 });
const old = new Uint8Array(memory.buffer);
console.log("one page: ", old.length);

memory.grow(1);
console.log("old view: ", old.length);
console.log("new view: ", new Uint8Array(memory.buffer).length);
