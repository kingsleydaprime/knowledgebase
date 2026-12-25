// The same three jobs as race.c, in plain JavaScript.
const found = new Uint32Array(100_001);

export function add(a, b) {
  return (a + b) | 0;
}

// The short way: cut the text into pieces.
export function totalSplit(order) {
  let sum = 0;
  for (const line of order.split(" ")) {
    const [count, price] = line.split("x");
    sum += count * price;
  }
  return sum;
}

// The careful way: letter by letter, like the C.
export function total(order) {
  let sum = 0, count = 0, number = 0;
  for (let i = 0; i < order.length; i++) {
    const letter = order.charCodeAt(i);
    if (letter === 120) { count = number; number = 0; }       // x
    else if (letter === 32) { sum += count * number; number = 0; }  // a space
    else number = number * 10 + (letter - 48);                // 48 is "0"
  }
  return sum + count * number;
}

export function ways(bill) {
  found.fill(0);
  found[0] = 1;
  for (const money of [1, 2, 5]) {
    for (let b = money; b <= bill; b++) found[b] += found[b - money];
  }
  return found[bill];
}
