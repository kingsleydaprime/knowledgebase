// Where things go in the module's memory. Nobody checks this for us.
const NAME = 11;     // right after "Thank you, ", which is 11 bytes long
const PRICES = 256;  // a multiple of 4, with room for a long name before it

export function makeReceipt({ memory, sum, capitals }) {
  function receipt(name, prices) {
    const letters = new TextEncoder().encode(name);
    if (NAME + letters.length > PRICES) throw new RangeError("this name is too long");

    new Int32Array(memory.buffer, PRICES, prices.length).set(prices);
    new Uint8Array(memory.buffer, NAME, letters.length).set(letters);
    capitals(NAME, letters.length);

    const text = new Uint8Array(memory.buffer, 0, NAME + letters.length);
    return { thanks: new TextDecoder().decode(text), total: sum(PRICES, prices.length) };
  }

  // Eight bytes of memory, for people to look at.
  function look(at) {
    const bytes = [...new Uint8Array(memory.buffer, at, 8)];
    const pairs = bytes.map((byte) => byte.toString(16).padStart(2, "0"));
    return `${String(at).padStart(3)}: ${pairs.join(" ")}`;
  }

  return { receipt, look };
}
