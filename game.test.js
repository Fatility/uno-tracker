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

const v2 = (events, past) => JSON.stringify({ players, events, past });
const localDate = (day, hour = 12, minute = 0) => new Date(2026, 11, day, hour, minute).getTime();
const winAt = (player, at) => ({ type: "win", player, at });
const drawAt = (player, at) => ({ type: "draw", player, n: 4, at });
const summary = (day, Aqib = 0, Ammad = 0, Tahir = 0) => ({
  day: "2026-12-" + String(day).padStart(2, "0"),
  wins: { Aqib, Ammad, Tahir },
});
const currentEvents = [winAt("Ammad", localDate(8))];

test("decode reads saves from before history was added", () => {
  assert.deepEqual(decode(v2(currentEvents)), { events: currentEvents, past: [] });
});

test("reset folds only wins into their local calendar days in one write", (t) => {
  const priorZone = process.env.TZ;
  process.env.TZ = "Asia/Karachi";
  t.after(() => {
    if (priorZone === undefined) delete process.env.TZ;
    else process.env.TZ = priorZone;
  });
  const before = localDate(8, 23, 59);
  const after = localDate(9, 0, 1);
  assert.equal(new Date(before).toISOString().slice(0, 10), new Date(after).toISOString().slice(0, 10));
  const events = [winAt("Aqib", before), drawAt("Tahir", before), winAt("Ammad", after), winAt("Tahir", after)];
  const storage = storageWith("uno.v2", v2(events, []));
  const state = { ...load(storage), stack: 8 };
  const write = t.mock.method(storage, "setItem");
  const result = reset(storage, state);
  const past = [summary(8, 1), summary(9, 0, 1, 1)];
  assert.equal(write.mock.callCount(), 1);
  assert.deepEqual(result, { stack: 0, events: [], past, raw: v2([], past) });
  assert.deepEqual(state.events, events);
});

test("reset adds wins to existing dates and leaves history intact after a draw-only or empty game", () => {
  const events = [winAt("Tahir", localDate(8)), winAt("Tahir", localDate(8)), drawAt("Ammad", localDate(8))];
  const past = [summary(8, 4, 2), summary(9, 1)];
  const storage = storageWith("uno.v2", v2(events, past));
  const result = reset(storage, load(storage));
  const expected = [summary(8, 4, 2, 2), summary(9, 1)];
  assert.deepEqual(result.past, expected);
  assert.deepEqual(past, [summary(8, 4, 2), summary(9, 1)]);
  const draw = [drawAt("Aqib", localDate(10))];
  storage.setItem("uno.v2", v2(draw, expected));
  const drawn = load(storage);
  const next = reset(storage, drawn);
  assert.equal(next.past, drawn.past);
  assert.equal(reset(storage, next).past, drawn.past);
});

test("reset keeps the 30 most recent distinct days in date order", () => {
  const previous = Array.from({ length: 30 }, (_, i) => summary(i + 1, 0, 2)).reverse();
  const storage = storageWith("uno.v2", v2([winAt("Tahir", localDate(31))], previous));
  const result = reset(storage, load(storage));
  const retained = [...previous].reverse().slice(1);
  assert.equal(result.past.length, 30);
  assert.deepEqual(result.past, [...retained, summary(31, 0, 0, 1)]);
  assert.deepEqual(decode(v2([], [summary(31), ...previous])).past, [...retained, summary(31)]);
});

test("reset drops a win dated before the 30 kept days", () => {
  const past = Array.from({ length: 30 }, (_, i) => summary(i + 2, 0, 1));
  const storage = storageWith("uno.v2", v2([winAt("Tahir", localDate(1))], past));
  const result = reset(storage, load(storage));
  assert.deepEqual(result.past, past);
  assert.deepEqual(JSON.parse(storage.getItem("uno.v2")), { players, events: [], past });
});

test("branch-local games are backed up once before the first load converts them", (t) => {
  const first = localDate(8, 23, 58);
  const second = localDate(9, 0, 2);
  const games = [
    { endedAt: second, events: [winAt("Aqib", first), winAt("Ammad", second), drawAt("Aqib", first)] },
    { endedAt: second, events: [winAt("Tahir", first), winAt("Aqib", first)] },
    { endedAt: second, events: [drawAt("Aqib", localDate(10))] },
  ];
  const raw = v2(currentEvents, games);
  const storage = storageWith("uno.v2", raw);
  t.mock.method(Date, "now", () => 1000);
  const write = t.mock.method(storage, "setItem");
  const past = [summary(8, 2, 0, 1), summary(9, 0, 1)];
  const saved = v2(currentEvents, past);
  assert.deepEqual(load(storage), { events: currentEvents, past, raw: saved, migrated: false });
  assert.deepEqual(write.mock.calls.map((call) => call.arguments), [
    ["uno.v2.bad.1000", raw],
    ["uno.v2", saved],
  ]);
  assert.equal(storage.getItem("uno.v2.bad.1000"), raw);
  assert.deepEqual(load(storage), { events: currentEvents, past, raw: saved, migrated: false });
  assert.equal(write.mock.callCount(), 2);
});

test("blocked backups leave legacy history byte-for-byte intact and use the invalid-history path", (t) => {
  const games = [{ endedAt: localDate(9), events: [winAt("Tahir", localDate(8))] }];
  const raw = v2(currentEvents, games);
  const storage = storageWith("uno.v2", raw);
  const write = t.mock.method(storage, "setItem", () => { throw new Error("Backup blocked"); });
  const blocked = load(storage);
  assert.equal(blocked.pastInvalid, true);
  assert.equal(blocked.pastSource, JSON.stringify(games));
  assert.deepEqual(blocked.events, currentEvents);
  assert.equal(storage.getItem("uno.v2"), raw);
  assert.equal(write.mock.callCount(), 1);
  assert.match(write.mock.calls[0].arguments[0], /^uno\.v2\.bad\./);
});

test("an empty reset saves explicit empty scores over a retained v1 record", () => {
  const storage = storageWith("uno.v1", JSON.stringify({ players, wins: [{ player: "Tahir", at: 1 }] }));
  const result = reset(storage, { stack: 4, events: [], past: [], raw: null });
  assert.deepEqual(JSON.parse(result.raw), { players, events: [], past: [] });
  assert.deepEqual(load(storage).events, []);
  assert.notEqual(storage.getItem("uno.v1"), null);
});

test("a failed reset preserves the state and its retry counts wins exactly once", (t) => {
  const raw = v2(currentEvents, []);
  const storage = storageWith("uno.v2", raw);
  const state = { ...load(storage), stack: 8 };
  const write = t.mock.method(storage, "setItem", () => { throw new Error("Quota"); });
  assert.throws(() => reset(storage, state), /Quota/);
  assert.deepEqual(state, { ...load(storage), stack: 8 });
  assert.equal(storage.getItem("uno.v2"), raw);
  write.mock.restore();
  assert.deepEqual(reset(storage, state).past, [summary(8, 0, 1)]);
});

test("invalid dates, counts and duplicate dates preserve the original archive JSON", () => {
  const base = v2(currentEvents).slice(0, -1);
  const sources = [
    "null", '[{"endedAt":-1,"events":[]}]', '[{"endedAt":8640000000000001,"events":[]}]',
    '[{"endedAt":"2","events":[]}]', '[{"endedAt":2,"events":[{"type":"draw","player":"Tahir","at":2,"n":0}]}]',
    JSON.stringify([{ endedAt: 2, events: [winAt("Aqib", Number.MAX_SAFE_INTEGER)] }]),
    '{ "nested": [{"past": "literal }, \\" end"}], "number": 123456789012345678901234 }',
    ...["2026-02-29", "2026-2-09", "2026-04-31", "2026-13-01", null].map((day) =>
      JSON.stringify([{ ...summary(8), day }])),
    ...[
      { Aqib: 1, Ammad: 0 },
      { Aqib: 1, Ammad: 0, Tahir: 0, Extra: 1 },
      { Aqib: -1, Ammad: 0, Tahir: 0 },
      { Aqib: 1.5, Ammad: 0, Tahir: 0 },
      { Aqib: Number.MAX_SAFE_INTEGER + 1, Ammad: 0, Tahir: 0 },
      { Aqib: "1", Ammad: 0, Tahir: 0 },
    ].map((wins) => JSON.stringify([{ ...summary(8), wins }])),
    JSON.stringify([summary(8, 1), summary(8, 0, 1)]),
    JSON.stringify([summary(8), { endedAt: 2, events: [] }]),
  ];
  for (const source of sources) {
    const raw = base + ', "past": ' + source + ', "extra":{}}';
    const storage = storageWith("uno.v2", raw);
    const loaded = load(storage);
    assert.equal(loaded.pastInvalid, true, source);
    assert.deepEqual(loaded.events, currentEvents);
    assert.equal(loaded.pastSource, source);
    assert.equal(save(storage, [], loaded.past, raw, loaded.pastSource),
      v2([]).slice(0, -1) + ',"past":' + source + '}');
  }
  const leapDay = [{ ...summary(8), day: "2024-02-29" }];
  assert.deepEqual(decode(v2([], leapDay)).past, leapDay);
});

test("reset preserves scores if an archived total would exceed the safe integer range", () => {
  const raw = v2(currentEvents, [summary(8, 0, Number.MAX_SAFE_INTEGER)]);
  const storage = storageWith("uno.v2", raw);
  assert.throws(() => reset(storage, load(storage)), RangeError);
  assert.equal(storage.getItem("uno.v2"), raw);
});

test("reset refuses an invalid archive while backup is blocked and recovers once backed up", (t) => {
  const raw = v2(currentEvents, "broken");
  const storage = storageWith("uno.v2", raw);
  const state = { ...load(storage), stack: 4 };
  const write = t.mock.method(storage, "setItem", () => { throw new Error("Quota"); });
  assert.throws(() => reset(storage, state), BackupFailed);
  assert.equal(storage.getItem("uno.v2"), raw);
  assert.deepEqual(state, { ...load(storage), stack: 4 });
  write.mock.restore();
  assert.deepEqual(reset(storage, state).past, [summary(8, 0, 1)]);
  const backups = [...storage.values.keys()].filter((key) => key.startsWith("uno.v2.bad."));
  assert.equal(backups.length, 1);
  assert.equal(storage.getItem(backups[0]), raw);
});

test("reset with malformed history and no wins saves an empty archive after a backup", (t) => {
  const raw = v2([drawAt("Aqib", localDate(8))], { invalid: true });
  const storage = storageWith("uno.v2", raw);
  t.mock.method(Date, "now", () => 1000);
  const write = t.mock.method(storage, "setItem");
  const result = reset(storage, load(storage));
  assert.deepEqual(result, { stack: 0, events: [], past: [], raw: v2([], []) });
  assert.deepEqual(write.mock.calls.map((call) => call.arguments), [
    ["uno.v2.bad.1000", raw],
    ["uno.v2", v2([], [])],
  ]);
});

test("a stale score or reset cannot overwrite another window or back up the wrong record", (t) => {
  const raw = v2(currentEvents, "broken");
  const storage = storageWith("uno.v2", raw);
  const state = load(storage);
  const replacement = v2([], []);
  storage.setItem("uno.v2", replacement);
  const write = t.mock.method(storage, "setItem");
  assert.throws(() => save(storage, currentEvents, state.past, state.raw, state.pastSource), StaleWrite);
  assert.throws(() => reset(storage, state), StaleWrite);
  assert.equal(storage.getItem("uno.v2"), replacement);
  assert.equal(write.mock.callCount(), 0);
});
