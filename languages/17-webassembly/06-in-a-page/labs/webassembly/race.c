#define BIGGEST 100000

// JavaScript writes an order such as "2x1500 1x800" here.
unsigned char text[1000];

// found[b] will be the number of ways to pay a bill of b naira.
unsigned int found[BIGGEST + 1];

// Race 1: a tiny job.
int add(int a, int b) {
  return a + b;
}

// Race 2: read the order, letter by letter.
unsigned int total(int length) {
  unsigned int sum = 0, count = 0, number = 0;
  for (int i = 0; i < length; i++) {
    if (text[i] == 'x') { count = number; number = 0; }
    else if (text[i] == ' ') { sum += count * number; number = 0; }
    else number = number * 10 + (text[i] - '0');
  }
  return sum + count * number;
}

// Race 3: in how many ways can you pay a bill with ₦1, ₦2 and ₦5?
unsigned int ways(int bill) {
  static const int money[3] = {1, 2, 5};
  if (bill < 0 || bill > BIGGEST) __builtin_trap();
  for (int b = 0; b <= bill; b++) found[b] = 0;
  found[0] = 1;
  for (int m = 0; m < 3; m++) {
    for (int b = money[m]; b <= bill; b++) found[b] += found[b - money[m]];
  }
  return found[bill];
}
