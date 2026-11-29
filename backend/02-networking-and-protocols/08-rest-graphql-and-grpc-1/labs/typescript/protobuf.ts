// Protobuf by hand for:  message Dish { int32 id = 1; string name = 2; }

// A varint stores 7 bits per byte, lowest bits first; a top bit of 1 means "more bytes follow".
export function varint(n: number): number[] {
  const out: number[] = [];
  while (n > 0x7f) {
    out.push((n & 0x7f) | 0x80);
    n >>>= 7;
  }
  out.push(n);
  return out;
}

// Each field starts with a tag: (field number << 3) | wire type. 0 = varint, 2 = length-delimited.
export function encodeDish(id: number, name: string): Uint8Array {
  const nameBytes = new TextEncoder().encode(name);
  return Uint8Array.from([
    (1 << 3) | 0, ...varint(id),
    (2 << 3) | 2, ...varint(nameBytes.length), ...nameBytes,
  ]);
}

export function hex(bytes: Uint8Array): string {
  return [...bytes].map((b) => b.toString(16).padStart(2, "0")).join(" ");
}
