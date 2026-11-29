// A stand-in for the SMS provider. Each send takes `delayMs`, like a call over the internet,
// and `sent` counts how many texts each phone number got. Set `down` to make every send fail.
export class FakeSms {
  delayMs: number;
  down = false;
  sent = new Map<string, number>();
  constructor(delayMs: number) { this.delayMs = delayMs; }

  async send(phone: string, text: string): Promise<void> {
    await new Promise((z) => setTimeout(z, this.delayMs));
    if (this.down) throw new Error("SMS provider unavailable");
    this.sent.set(phone, (this.sent.get(phone) ?? 0) + 1);
  }

  total(): number {
    return [...this.sent.values()].reduce((a, b) => a + b, 0);
  }
}
