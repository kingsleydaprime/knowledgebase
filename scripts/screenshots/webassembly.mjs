// Take the screenshots of languages/17-webassembly again. Run from the vault root (about a minute):
//
//     node scripts/screenshots/webassembly.mjs           # every picture
//     node scripts/screenshots/webassembly.mjs wasm2     # only the pictures whose name starts with this
//
// Every picture is a real page from a lesson's lab, in a real Firefox, after real clicks. The text on the page is
// checked before the picture is taken, so a picture can't disagree with its lesson. Pages that must go wrong are
// made in a copy, never in the lab itself. Needs Firefox, Node, ImageMagick, wabt, clang, lld,
// Rust and wasm-bindgen. Checked with Firefox 162.
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { withFirefox } from "./firefox.mjs";

const SUBJECT = "languages/17-webassembly";
const lab = (lesson) => `${SUBJECT}/${lesson}/labs/webassembly`;
const [FIRST, SECOND, THIRD, FOURTH, FIFTH, SIXTH, EIGHTH] = ["01-a-module-typed-by-hand", "02-the-text-format", "03-memory",
  "04-a-module-from-c", "05-a-module-from-rust", "06-in-a-page",
  "08-suya-in-a-page"].map(lab);
const MAKE = ["node", "make.mjs"];
const BILL = ["wat2wasm", "bill.wat"];
const RECEIPT = ["wat2wasm", "receipt.wat"];
const ORDER = ["sh", "order.sh"];
const BUKA = ["sh", "buka.sh"];
const RACE = ["sh", "race.sh"];
const SUYA = ["sh", "suya.sh"];
execFileSync(MAKE[0], MAKE.slice(1), { cwd: FIRST });
execFileSync(BILL[0], BILL.slice(1), { cwd: SECOND });
execFileSync(RECEIPT[0], RECEIPT.slice(1), { cwd: THIRD });
execFileSync(ORDER[0], ORDER.slice(1), { cwd: FOURTH });
execFileSync(BUKA[0], BUKA.slice(1), { cwd: FIFTH, stdio: "pipe" });
execFileSync(RACE[0], RACE.slice(1), { cwd: SIXTH });
execFileSync(SUYA[0], SUYA.slice(1), { cwd: EIGHTH, stdio: "pipe" });

// The times differ on every run. The new ones are printed: write them in lesson 6 and in the picture's alt text.
async function race(page, name) {
  await page.shows("#go", "Race");
  await page.click("#go");
  console.log(await page.shows("#times", /^add[^]*split \d+ ms[^]*₦100,000[^]*JavaScript \d+ ms\s+WebAssembly \d+ ms$/, 60));
  await page.picture(name);
}

async function suya(page, folder, program) {
  await page.open(`${await page.serve(folder)}/suya.html`);
  await page.shows("#go", "Run");
  if (program) await page.type("#program", program);
  await page.click("#go");
}

const BROKEN = "wasm validation error: at offset";
const pictures = {
  async "wasm1-page"(page, name) {
    await page.open(await page.serve(FIRST));
    await page.click("#go");
    await page.shows("#answer", "₦2300");
    await page.picture(name);
  },
  async "wasm1-minus"(page, name) {
    await page.open(await page.serve(page.copy(FIRST, [["make.mjs", "  6a  ", "  6b  "]], [MAKE])));
    await page.click("#go");
    await page.shows("#answer", "₦700");
    await page.picture(name);
  },
  async "wasm1-refused"(page, name) {
    await page.open(await page.serve(page.copy(FIRST, [["make.mjs", "  6a  ", "  7f  "]], [MAKE])));
    await page.shows("#answer", `CompileError: ${BROKEN} 39: type mismatch: expression has type i32 but expected i64`);
    await page.picture(name);
  },
  async "wasm1-no-server"(page, name) {
    await page.open(`file://${resolve(FIRST)}/index.html`);
    await page.shows("#answer", "TypeError: NetworkError when attempting to fetch resource.");
    await page.picture(name);
  },
  async "wasm2-page"(page, name) {
    await page.open(await page.serve(SECOND));
    await page.click("#go");
    await page.shows("#answer", "Total: ₦15000, each pays ₦2142, ₦6 is left");
    await page.picture(name);
  },
  async "wasm2-changed"(page, name) {
    await page.open(await page.serve(page.copy(SECOND, [["bill.wat", "i32.const 500\n", "i32.const 1000\n"]], [BILL])));
    await page.click("#go");
    await page.shows("#answer", "Total: ₦14500, each pays ₦2071, ₦3 is left");
    await page.picture(name);
  },
  async "wasm2-zero"(page, name) {
    await page.open(await page.serve(SECOND));
    await page.type("#people", 0);
    await page.click("#go");
    await page.shows("#answer", "RuntimeError: integer divide by zero");
    await page.picture(name);
  },
  async "wasm3-page"(page, name) {
    await page.open(await page.serve(THIRD));
    await page.click("#go");
    await page.shows("#answer", "Thank you, ADUNNI: ₦2800");
    await page.shows("#bytes", /^ *0: 54 68 61 6e 6b 20 79 6f\n *8: 75 2c 20 41 44 55 4e 4e\n *16: 49 [^]*\n256: dc 05 00 00 20 03 00 00\n264: f4 01 00 00/);
    await page.picture(name);
  },
  async "wasm3-wrong-bill"(page, name) {
    await page.open(await page.serve(page.copy(THIRD, [["receipt.mjs", "PRICES = 256;", "PRICES = 16;"],
      ["receipt.mjs", '    if (NAME + letters.length > PRICES) throw new RangeError("this name is too long");\n', ""]])));
    await page.click("#go");
    await page.shows("#answer", "Thank you, ADUNNI: ₦2653");
    await page.picture(name);
  },
  async "wasm3-trap"(page, name) {
    await page.open(await page.serve(page.copy(THIRD, [["receipt.mjs", "sum(PRICES, prices.length)", "sum(PRICES, 20000)"]])));
    await page.click("#go");
    await page.shows("#answer", "RuntimeError: index out of bounds");
    await page.picture(name);
  },
  async "wasm4-page"(page, name) {
    await page.open(await page.serve(FOURTH));
    await page.click("#go");
    await page.shows("#answer", "Thank you, ADUNNI: ₦5300");
    await page.shows("#bytes", "65600: 02 00 00 00 dc 05 00 00\n65608: 01 00 00 00 20 03 00 00\n65616: 03 00 00 00 f4 01 00 00");
    await page.picture(name);
  },
  async "wasm4-no-gap"(page, name) {
    await page.open(await page.serve(page.copy(FOURTH, [["order.mjs", "PLATE = 8;", "PLATE = 5;"], ["order.mjs", "PRICE = 4;", "PRICE = 1;"]])));
    await page.click("#go");
    await page.shows("#answer", "Thank you, ADUNNI: ₦104858112");
    await page.picture(name);
  },
  async "wasm4-missing"(page, name) {
    await page.open(await page.serve(page.copy(FOURTH, [["order.c", "struct plate {\n", "int toupper(int letter);\n\nstruct plate {\n"],
      ["order.c", "if (at[i] >= 'a' && at[i] <= 'z') at[i] -= 32;", "at[i] = toupper(at[i]);"],
      ["order.sh", "-Wl,--strip-all", "-Wl,--strip-all -Wl,--allow-undefined"]], [ORDER])));
    await page.shows("#answer", "TypeError: second argument must be an object");
    await page.picture(name);
  },
  async "wasm5-page"(page, name) {
    await page.open(await page.serve(FIFTH));
    await page.click("#go");
    await page.shows("#answer", "Thank you, ADUNNI: ₦5300");
    await page.picture(name);
  },
  async "wasm5-changed"(page, name) {
    await page.open(await page.serve(page.copy(FIFTH, [["src/lib.rs", "Thank you, {}", "Ẹ ṣé, {}"]], [BUKA])));
    await page.type("#name", "ẹba");
    await page.click("#go");
    await page.shows("#answer", "Ẹ ṣé, ẸBA: ₦5300");
    await page.picture(name);
  },
  async "wasm5-refused"(page, name) {
    await page.open(await page.serve(FIFTH));
    await page.type("#plates", "2x1500 fish");
    await page.click("#go");
    await page.shows("#answer", "Error: I can't read fish");
    await page.picture(name);
  },
  async "wasm5-panic"(page, name) {
    await page.open(await page.serve(page.copy(FIFTH, [["src/lib.rs", "cost_of(line).ok_or_else(|| JsError::new(&format!(\"I can't read {line}\")))?", "cost_of(line).unwrap()"]], [BUKA])));
    await page.type("#plates", "2x1500 fish");
    await page.click("#go");
    await page.shows("#answer", "RuntimeError: unreachable executed");
    await page.picture(name);
  },
  async "wasm6-page"(page, name) {
    await page.open(`${await page.serve(SIXTH)}/race.html`);
    await race(page, name);
  },
  async "wasm6-slow-build"(page, name) {
    await page.open(`${await page.serve(page.copy(SIXTH, [["race.sh", "-O3", "-O0"]], [RACE]))}/race.html`);
    await race(page, name);
  },
  async "wasm6-missing"(page, name) {
    await page.open(`${await page.serve(page.copy(SIXTH, [], [["rm", "race.wasm"]]))}/race.html`);
    await page.shows("#problem", "We couldn't load the race. race.wasm: the server said 404");
    await page.shows("#go", "Not working");
    await page.picture(name);
  },
  async "wasm8-page"(page, name) {
    await suya(page, EIGHTH);
    await page.shows("#output", "The bill: ₦3800\nFree zobo for you!");
    await page.picture(name);
  },
  async "wasm8-mistake"(page, name) {
    await suya(page, EIGHTH, 'print "Rice: ₦" + 1500;\nprint "Fish: ₦" + fish;');
    await page.shows("#problem", "line 2: I don't know the name fish");
    await page.shows("#output", "Rice: ₦1500");
    await page.picture(name);
  },
  async "wasm8-stopped"(page, name) {
    await suya(page, EIGHTH, "while true {}");
    await page.click("#stop");
    await page.shows("#problem", "You stopped the program.");
    await page.shows("#go", "Run");
    await page.picture(name);
    // Not in the picture: the new worker works, and a flood of lines is stopped too.
    await page.type("#program", "let i = 0;\nwhile true { i = i + 1; print i; }");
    await page.click("#go");
    await page.shows("#problem", "Stopped after 1000 lines.");
    await page.shows("#output", /^1\n2\n[^]*\n1000$/);
  },
  async "wasm8-too-deep"(page, name) {
    const deep = "fn f(n) {\n  if n == 0 { return 0; }\n  while true { if true { return 1 + (1 * (0 + f(n - 1))); } }\n}\nprint f(999);";
    await suya(page, page.copy(EIGHTH, [["suya/src/interp.rs", "MAX_DEPTH: usize = 500;", "MAX_DEPTH: usize = 1000;"]], [SUYA]), deep);
    await page.shows("#problem", "Suya itself fell over. InternalError: too much recursion");
    await page.picture(name);
    await suya(page, EIGHTH, deep);
    await page.shows("#problem", "line 3: f called itself too many times");
    await suya(page, EIGHTH, deep.replace("999", "499"));
    await page.shows("#output", "499");
  },
};

const wanted = Object.entries(pictures).filter(([name]) => name.startsWith(process.argv[2] ?? ""));
await withFirefox(`${SUBJECT}/images`, async (page) => {
  await page.size(500, 800);
  for (const [name, take] of wanted) await take(page, `${name}.png`);
});
