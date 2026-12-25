// One line of the order: how many plates, and what one plate costs.
struct plate {
  unsigned char count;
  int price;
};

// We say how big these are. The compiler picks their addresses.
char thanks[64] = "Thank you, ";
struct plate plates[20];

// What the first `lines` lines of the order cost together.
int total(int lines) {
  int sum = 0;
  for (int i = 0; i < lines; i++) {
    sum += plates[i].count * plates[i].price;
  }
  return sum;
}

// Turn a to z into A to Z, in place, for `count` bytes.
void capitals(char *at, int count) {
  for (int i = 0; i < count; i++) {
    if (at[i] >= 'a' && at[i] <= 'z') at[i] -= 32;
  }
}
