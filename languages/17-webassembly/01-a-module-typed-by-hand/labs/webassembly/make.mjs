import { writeFileSync } from "node:fs";

// Each pair is one byte. The words after // are for us. The computer never sees them.
const typed = `
  00 61 73 6d                 // the first four bytes of every module
  01 00 00 00                 // version 1
  01 07 01 60 02 7f 7f 01 7f  // types: two numbers go in, one comes out
  03 02 01 00                 // functions: there is one, and it has that type
  07 07 01 03 61 64 64 00 00  // exports: others may call it by the name "add"
  0a 09 01 07 00              // code: one function, 7 bytes long
  20 00                       //   take the first number
  20 01                       //   take the second number
  6a                          //   add them
  0b                          //   end
`;

const pairs = typed.replace(/\/\/.*/g, "").trim().split(/\s+/);
const bytes = Uint8Array.from(pairs, (pair) => parseInt(pair, 16));

writeFileSync("add.wasm", bytes);
console.log(`add.wasm: ${bytes.length} bytes`);
