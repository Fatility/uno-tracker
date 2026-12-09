"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const { players, load, save, update } = require("./game.js");

const empty = { stack: 0, events: [] };
const win = { cmd: "win", player: "Ammad" };
const take = { cmd: "take", player: "Tahir" };

test("stack contributions add and take moves the total to a draw event", () => {
  let state = empty;
  for (const stack of [2, 4, 6]) {
    state = update(state, { fx: 2 }, 1);
    assert.deepEqual(state, { stack, events: [] });
  }
  const mixed = update(update(empty, { fx: 2 }, 1), { fx: 4 }, 2);
  assert.deepEqual(mixed, { stack: 6, events: [] });
  assert.deepEqual(update(mixed, take, 3), {
    stack: 0, events: [{ type: "draw", player: "Tahir", n: 6, at: 3 }],
  });
  assert.deepEqual(update(empty, take, 3), empty);
});

test("a win, clear or new game resets the stack with the expected events", () => {
  const stacked = update(empty, { fx: 4 }, 1);
  const won = update(stacked, win, 2);
  assert.deepEqual(won, { stack: 0, events: [{ type: "win", player: "Ammad", at: 2 }] });
  const next = update(won, { fx: 2 }, 3);
  assert.deepEqual(update(next, { cmd: "clearstack" }, 4), won);
  assert.deepEqual(update(next, { cmd: "new" }, 4), empty);
});

test("undo removes the latest event of either type", () => {
  const won = update(empty, win, 1);
  const drawn = update(update(won, { fx: 2 }, 2), take, 3);
  assert.deepEqual(update(drawn, { cmd: "undo" }, 4), won);
  assert.deepEqual(update(won, { cmd: "undo" }, 4), empty);
  assert.deepEqual(update(empty, { cmd: "undo" }, 4), empty);
});

test("undo clears a pending stack first and then removes the latest event", () => {
  const won = update(empty, win, 1);
  const stacked = update(won, { fx: 2 }, 2);
  const cleared = update(stacked, { cmd: "undo" }, 3);
  assert.equal(cleared.stack, 0);
  assert.equal(cleared.events, won.events);
  assert.deepEqual(update(cleared, { cmd: "undo" }, 4), empty);
  assert.deepEqual(update({ stack: 2, events: [] }, { cmd: "undo" }, 5), empty);
});

function storageWith(key, raw) {
  const values = new Map([[key, raw]]);
  return {
    values,
    get length() { return values.size; },
    key: (index) => [...values.keys()][index] ?? null,
    getItem: (name) => values.get(name) ?? null,
    setItem: (name, value) => values.set(name, value),
  };
}

test("v1 migration preserves every win and the original v1 record", () => {
  const wins = [{ player: "Aqib", at: 11 }, { player: "Tahir", at: 21 }, { player: "Aqib", at: 22 }];
  const original = JSON.stringify({ players, wins });
  const storage = storageWith("uno.v1", original);
  const expected = wins.map((entry) => ({ type: "win", ...entry }));
  assert.deepEqual(load(storage), { events: expected, migrated: true });
  save(storage, expected);
  assert.deepEqual(load(storage), { events: expected, migrated: false });
  assert.deepEqual(JSON.parse(storage.getItem("uno.v2")), { players, events: expected });
  assert.equal(storage.getItem("uno.v1"), original);
});

test("invalid v1 and v2 records are backed up under their own keys", () => {
  for (const [key, raw] of [
    ["uno.v1", "{broken"],
    ["uno.v2", JSON.stringify({ players, events: [{ type: "draw", player: "Aqib", at: 3, n: -1 }] })],
  ]) {
    const storage = storageWith(key, raw);
    assert.deepEqual(load(storage), { events: [], invalid: true });
    assert.equal(storage.getItem(key), raw);
    const [backup] = [...storage.values.keys()].filter((name) => name.startsWith(key + ".bad."));
    assert.match(backup, /\.bad\.\d+$/);
    assert.equal(storage.getItem(backup), raw);
  }
});

test("repeat loads reuse the backup for identical invalid data", (t) => {
  const storage = storageWith("uno.v2", "{broken");
  const clock = t.mock.method(Date, "now", () => 1000);
  assert.deepEqual(load(storage), { events: [], invalid: true });
  clock.mock.mockImplementation(() => 2000);
  assert.deepEqual(load(storage), { events: [], invalid: true });
  assert.deepEqual([...storage.values.keys()], ["uno.v2", "uno.v2.bad.1000"]);
});

test("a different invalid value gets its own backup even in the same millisecond", (t) => {
  const storage = storageWith("uno.v2", "{first");
  t.mock.method(Date, "now", () => 1000);
  load(storage);
  storage.setItem("uno.v2", "{second");
  load(storage);
  assert.equal(storage.getItem("uno.v2.bad.1000"), "{first");
  assert.equal(storage.getItem("uno.v2.bad.1001"), "{second");
});
