// Take the screenshots of languages/17-webassembly again. Run from the vault root (about 25 seconds):
//
//     node scripts/screenshots/webassembly.mjs           # every picture
//     node scripts/screenshots/webassembly.mjs wasm2     # only the pictures whose name starts with this
//
// Every picture is a real page from a lesson's lab, in a real Firefox, after real clicks. The text on the page is
// checked before the picture is taken, so a picture can't disagree with its lesson. Pages that must go wrong are
// made in a copy, never in the lab itself. Needs Firefox, Node, ImageMagick and wabt. Checked with Firefox 162.
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { withFirefox } from "./firefox.mjs";

const SUBJECT = "languages/17-webassembly";
const lab = (lesson) => `${SUBJECT}/${lesson}/labs/webassembly`;
const [FIRST, SECOND, THIRD] = ["01-a-module-typed-by-hand", "02-the-text-format", "03-memory"].map(lab);
const MAKE = ["node", "make.mjs"];
const BILL = ["wat2wasm", "bill.wat"];
const RECEIPT = ["wat2wasm", "receipt.wat"];
execFileSync(MAKE[0], MAKE.slice(1), { cwd: FIRST });
execFileSync(BILL[0], BILL.slice(1), { cwd: SECOND });
execFileSync(RECEIPT[0], RECEIPT.slice(1), { cwd: THIRD });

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
};

const wanted = Object.entries(pictures).filter(([name]) => name.startsWith(process.argv[2] ?? ""));
await withFirefox(`${SUBJECT}/images`, async (page) => {
  await page.size(500, 800);
  for (const [name, take] of wanted) await take(page, `${name}.png`);
});
