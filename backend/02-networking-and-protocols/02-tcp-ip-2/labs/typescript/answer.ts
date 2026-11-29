const PRICES: Record<string, number> = { jollof: 1500, suya: 2000, puff: 300 };

export function answer(line: string): string {
  const [command, dish, qtyText] = line.trim().split(" ");
  if (command !== "ORDER") return "ERROR unknown command";
  const price = PRICES[dish];
  const qty = Number(qtyText);
  if (price === undefined) return "ERROR unknown dish";
  if (!Number.isInteger(qty) || qty < 1) return "ERROR bad quantity";
  return `OK ${price * qty}`;
}
