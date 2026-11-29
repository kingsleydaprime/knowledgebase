import { test } from "node:test";
import assert from "node:assert/strict";
import { Bus, LiveServer, type Screen } from "./live-server.ts";

const screen = (name: string, buffered = 0): Screen => ({ name, received: [], buffered, open: true });

test("without a bus, a screen on the other server never hears", () => {
  const a = new LiveServer("A", null);
  const b = new LiveServer("B", null);
  const kitchen = screen("kitchen");
  b.connect(kitchen);
  a.orderPaid(42);
  assert.deepEqual(kitchen.received, []);
});

test("with pub/sub, every server tells its own screens", () => {
  const bus = new Bus();
  const a = new LiveServer("A", bus);
  const b = new LiveServer("B", bus);
  const kitchen = screen("kitchen");
  const counter = screen("counter");
  b.connect(kitchen);
  a.connect(counter);
  a.orderPaid(42);
  assert.deepEqual(kitchen.received, ['{"order":42,"status":"paid"}']);
  assert.deepEqual(counter.received, ['{"order":42,"status":"paid"}']);
  assert.equal(bus.publish("orders", "{}"), 2); // two servers subscribed
});

test("a screen that can't keep up is disconnected, the rest carry on", () => {
  const bus = new Bus();
  const a = new LiveServer("A", bus, 1000);
  const slow = screen("slow", 5000);
  const fast = screen("fast");
  a.connect(slow);
  a.connect(fast);
  a.orderPaid(7);
  assert.equal(slow.open, false);
  assert.equal(fast.received.length, 1);
  assert.equal(a.connections, 1);
});
