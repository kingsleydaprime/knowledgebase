// Keys become actions. The game asks "is jump held?" or "was jump pressed
// this step?", never "is the space bar down?".

export type Action = "left" | "right" | "jump";

const KEYS: Record<string, Action> = {
  ArrowLeft: "left", KeyA: "left",
  ArrowRight: "right", KeyD: "right",
  ArrowUp: "jump", KeyW: "jump", Space: "jump",
};

export class Input {
  held = new Set<Action>();
  pressed = new Set<Action>();   // went down since the last step
  released = new Set<Action>();  // came up since the last step

  keyDown(code: string): void {
    const action = KEYS[code];
    if (!action || this.held.has(action)) return;  // ignore the keyboard's auto-repeat
    this.held.add(action);
    this.pressed.add(action);
  }

  keyUp(code: string): void {
    const action = KEYS[code];
    if (!action) return;
    this.held.delete(action);
    this.released.add(action);
  }

  isHeld(action: Action): boolean { return this.held.has(action); }
  wasPressed(action: Action): boolean { return this.pressed.has(action); }
  wasReleased(action: Action): boolean { return this.released.has(action); }

  // Call at the end of every simulation step.
  endStep(): void {
    this.pressed.clear();
    this.released.clear();
  }
}
