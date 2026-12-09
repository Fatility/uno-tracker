"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const { players, decode, load, save, reset, update, StaleWrite, BackupFailed } = require("./game.js");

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
  const migrated = load(storage);
  assert.deepEqual(migrated, { events: expected, past: [], migrated: true, raw: null });
  const raw = save(storage, migrated.events, migrated.past, migrated.raw);
  assert.deepEqual(load(storage), { events: expected, past: [], raw, migrated: false });
  assert.deepEqual(JSON.parse(storage.getItem("uno.v2")), { players, events: expected, past: [] });
  assert.equal(storage.getItem("uno.v1"), original);
});

test("invalid v1 and v2 records are backed up under their own keys", () => {
  for (const [key, raw] of [
    ["uno.v1", "{broken"],
    ["uno.v2", JSON.stringify({ players, events: [{ type: "draw", player: "Aqib", at: 3, n: -1 }] })],
  ]) {
    const storage = storageWith(key, raw);
    assert.deepEqual(load(storage), { events: [], past: [], raw: key === "uno.v2" ? raw : null, invalid: true });
    assert.equal(storage.getItem(key), raw);
    const [backup] = [...storage.values.keys()].filter((name) => name.startsWith(key + ".bad."));
    assert.match(backup, /\.bad\.\d+$/);
    assert.equal(storage.getItem(backup), raw);
  }
});

test("repeat loads reuse the backup for identical invalid data", (t) => {
  const storage = storageWith("uno.v2", "{broken");
  const clock = t.mock.method(Date, "now", () => 1000);
  assert.deepEqual(load(storage), { events: [], past: [], raw: "{broken", invalid: true });
  clock.mock.mockImplementation(() => 2000);
  assert.deepEqual(load(storage), { events: [], past: [], raw: "{broken", invalid: true });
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

const currentEvents = [{ type: "win", player: "Ammad", at: 7 }];
const v2 = (events, past) => JSON.stringify({ players, events, past });

test("decode reads saves from before past games were added", () => {
  assert.deepEqual(decode(v2(currentEvents)), { events: currentEvents, past: [] });
});

test("reset appends the game in one write and drops only the oldest game at the cap", (t) => {
  const past = Array.from({ length: 50 }, (_, endedAt) => ({ endedAt, events: currentEvents }));
  const storage = storageWith("uno.v2", v2(currentEvents, past));
  const state = { ...load(storage), stack: 8 };
  const write = t.mock.method(storage, "setItem");
  const result = reset(storage, state, 50);
  assert.equal(write.mock.callCount(), 1);
  assert.equal(result.stack, 0);
  assert.deepEqual(result.events, []);
  assert.deepEqual(result.past, [...past.slice(1), { endedAt: 50, events: currentEvents }]);
  assert.deepEqual(JSON.parse(storage.getItem("uno.v2")), { players, events: [], past: result.past });
  const emptyReset = reset(storage, result, 51);
  assert.deepEqual(emptyReset.past, result.past);
});

test("an empty reset saves explicit empty scores over a retained v1 record", () => {
  const storage = storageWith("uno.v1", JSON.stringify({ players, wins: [{ player: "Tahir", at: 1 }] }));
  const result = reset(storage, { stack: 4, events: [], past: [], raw: null }, 2);
  assert.deepEqual(JSON.parse(result.raw), { players, events: [], past: [] });
  assert.deepEqual(load(storage).events, []);
  assert.notEqual(storage.getItem("uno.v1"), null);
});

test("a failed reset preserves the state and its retry archives exactly once", (t) => {
  const raw = v2(currentEvents, []);
  const storage = storageWith("uno.v2", raw);
  const state = { ...load(storage), stack: 8 };
  const write = t.mock.method(storage, "setItem", () => { throw new Error("Quota"); });
  assert.throws(() => reset(storage, state, 10), /Quota/);
  assert.deepEqual(state, { ...load(storage), stack: 8 });
  assert.equal(storage.getItem("uno.v2"), raw);
  write.mock.restore();
  assert.deepEqual(reset(storage, state, 11).past, [{ endedAt: 11, events: currentEvents }]);
});

test("malformed archives keep current events and preserve the original JSON value", () => {
  const base = v2(currentEvents).slice(0, -1);
  const badEvent = '[{"endedAt": 2, "events": [{"type":"draw","player":"Tahir","at":2,"n":0}]}]';
  for (const source of [
    'null', '[{"endedAt":-1,"events":[]}]', '[{"endedAt":8640000000000001,"events":[]}]',
    '[{"endedAt":"2","events":[]}]', badEvent,
    '{ "nested": [{"past": "literal }, \\" end"}], "number": 123456789012345678901234 }',
  ]) {
    const raw = base + ', "past": ' + source + ', "extra":{}}';
    const storage = storageWith("uno.v2", raw);
    const loaded = load(storage);
    assert.equal(loaded.pastInvalid, true);
    assert.deepEqual(loaded.events, currentEvents);
    assert.equal(loaded.pastSource, source);
    assert.equal(save(storage, [], loaded.past, raw, loaded.pastSource),
      v2([]).slice(0, -1) + ',"past":' + source + '}');
  }
});

test("reset refuses an invalid archive while backup is blocked and recovers once backed up", (t) => {
  const raw = v2(currentEvents, "broken");
  const storage = storageWith("uno.v2", raw);
  const state = { ...load(storage), stack: 4 };
  const write = t.mock.method(storage, "setItem", () => { throw new Error("Quota"); });
  assert.throws(() => reset(storage, state, 10), BackupFailed);
  assert.equal(storage.getItem("uno.v2"), raw);
  assert.deepEqual(state, { ...load(storage), stack: 4 });
  write.mock.restore();
  assert.deepEqual(reset(storage, state, 11).past, [{ endedAt: 11, events: currentEvents }]);
  const backups = [...storage.values.keys()].filter((key) => key.startsWith("uno.v2.bad."));
  assert.equal(backups.length, 1);
  assert.equal(storage.getItem(backups[0]), raw);
});

test("a stale score or reset cannot overwrite another window or back up the wrong record", (t) => {
  const raw = v2(currentEvents, "broken");
  const storage = storageWith("uno.v2", raw);
  const state = load(storage);
  const replacement = v2([], []);
  storage.setItem("uno.v2", replacement);
  const write = t.mock.method(storage, "setItem");
  assert.throws(() => save(storage, currentEvents, state.past, state.raw, state.pastSource), StaleWrite);
  assert.throws(() => reset(storage, state, 10), StaleWrite);
  assert.equal(storage.getItem("uno.v2"), replacement);
  assert.equal(write.mock.callCount(), 0);
});
