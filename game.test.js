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

function storageWith(key, raw) {
  const values = new Map([[key, raw]]);
  return {
    values,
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
