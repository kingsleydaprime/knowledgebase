// These sizes must match order.c. Nobody checks that for us. The addresses we ask for.
const GREETING = 11;  // "Thank you, "
const THANKS = 64;    // char thanks[64]
const LINES = 20;     // struct plate plates[20]
const PLATE = 8;      // one struct plate, with its gap
const PRICE = 4;      // where the price starts inside it

export function makeOrder({ memory, thanks, plates, total, capitals }) {
  function order(name, lines) {
    const letters = new TextEncoder().encode(name);
    if (GREETING + letters.length > THANKS) throw new RangeError("this name is too long");
    if (lines.length > LINES) throw new RangeError("this order has too many lines");

    const bytes = new DataView(memory.buffer);
    lines.forEach(([count, price], i) => {
      const at = plates.value + i * PLATE;
      bytes.setUint8(at, count);
      bytes.setInt32(at + PRICE, price, true);  // true: the smallest part first
    });

    const nameAt = thanks.value + GREETING;
    new Uint8Array(memory.buffer, nameAt, letters.length).set(letters);
    capitals(nameAt, letters.length);

    const text = new Uint8Array(memory.buffer, thanks.value, GREETING + letters.length);
    return { thanks: new TextDecoder().decode(text), total: total(lines.length) };
  }

  // The eight bytes of one line of the order, for people to look at.
  function look(line) {
    const at = plates.value + line * PLATE;
    const bytes = [...new Uint8Array(memory.buffer, at, PLATE)];
    return `${at}: ${bytes.map((byte) => byte.toString(16).padStart(2, "0")).join(" ")}`;
  }

  return { order, look };
}
