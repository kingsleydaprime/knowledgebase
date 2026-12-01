import { test } from "node:test";
import assert from "node:assert/strict";
import { inMemoryRepository, makeOrdersService } from "./orders.ts";
import { makeOrdersController } from "./http.ts";
import { makeBotHandler } from "./queue.ts";

const report = (s: string) => console.log(`  # ${s}`);
const service = (pots: Record<string, number>) => makeOrdersService(inMemoryRepository(pots));

test("the controller turns each domain error into its status code", () => {
  const controller = makeOrdersController(service({ jollof: 1 }));
  const empty = controller.create({ customer: "ada", body: { lines: [] } });
  const short = controller.create({ customer: "ada", body: { lines: [{ dish: "jollof", plates: 5 }] } });
  const fine = controller.create({ customer: "ada", body: { lines: [{ dish: "jollof", plates: 1 }] } });
  report(`empty ${empty.status}, sold out ${short.status}, fine ${fine.status}`);
  assert.equal(empty.status, 400);
  assert.deepEqual(short, { status: 409, body: { error: "sold out: jollof", dish: "jollof" } });
  assert.deepEqual(fine, { status: 201, body: { id: 1 } });
});

test("the bot's handler turns the same errors into ack, retry and dead-letter", () => {
  const handle = makeBotHandler(service({ jollof: 1 }));
  const outcomes = [
    handle({ phone: "0803", lines: [] }),
    handle({ phone: "0803", lines: [{ dish: "jollof", plates: 5 }] }),
    handle({ phone: "0803", lines: [{ dish: "jollof", plates: 1 }] }),
  ];
  report(outcomes.join(", "));
  assert.deepEqual(outcomes, ["dead-letter", "retry", "ack"]);
});

test("the 10-plate rule is written once and both ways in obey it", () => {
  const eleven = [{ dish: "jollof", plates: 11 }];
  assert.equal(makeOrdersController(service({ jollof: 20 })).create({ customer: "ada", body: { lines: eleven } }).status, 422);
  assert.equal(makeBotHandler(service({ jollof: 20 }))({ phone: "0803", lines: eleven }), "dead-letter");
});

test("an error the controller doesn't know is a bug, and is thrown on", () => {
  const broken = { place: () => { throw new TypeError("pots is undefined"); } };
  assert.throws(() => makeOrdersController(broken).create({ customer: "ada", body: { lines: [] } }), TypeError);
});
