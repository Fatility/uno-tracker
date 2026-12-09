"use strict";

const unoGame = (() => {
  const storageKey = "uno.v2";
  const legacyKey = "uno.v1";
  const players = ["Aqib", "Ammad", "Tahir"];

  function update({ stack, events }, action, at) {
    if (action.fx) return { stack: stack + action.fx, events };
    if (action.cmd === "take" && stack > 0) {
      return { stack: 0, events: [...events, { type: "draw", player: action.player, n: stack, at }] };
    }
    if (action.cmd === "win") {
      return { stack: 0, events: [...events, { type: "win", player: action.player, at }] };
    }
    if (action.cmd === "clearstack") return { stack: 0, events };
    if (action.cmd === "new") return { stack: 0, events: [] };
    if (action.cmd === "undo" && stack > 0) return { stack: 0, events };
    if (action.cmd === "undo" && events.length) return { stack, events: events.slice(0, -1) };
    return { stack, events };
  }

  function validEntry(entry) {
    return players.includes(entry?.player) && Number.isSafeInteger(entry.at) && entry.at >= 0;
  }

  function validEvent(event) {
    return validEntry(event) && (event.type === "win" ||
      (event.type === "draw" && Number.isSafeInteger(event.n) && event.n > 0));
  }

  function pastSource(raw) {
    // Read the final top-level "past" member without normalizing its JSON value.
    const tokens = /"(?:[^"\\]|\\[\s\S])*"|[{}\[\],:]|[^\s{}\[\],:"]+/g;
    let depth = 0;
    let key;
    let start;
    let source;
    for (const token of raw.matchAll(tokens)) {
      const value = token[0];
      if (depth === 1) {
        if (value === "," || value === "}") {
          if (start !== undefined) source = raw.slice(start, token.index).trim();
          key = start = undefined;
        } else if (key === undefined) {
          key = JSON.parse(value);
        } else if (value === ":" && key === "past" && start === undefined) {
          start = token.index + 1;
        }
      }
      if (value === "{" || value === "[") depth += 1;
      if (value === "}" || value === "]") depth -= 1;
    }
    return source;
  }

  function decode(raw, legacy) {
    let saved;
    try {
      saved = JSON.parse(raw);
    } catch {
      return null;
    }
    if (!Array.isArray(saved?.players) || saved.players.length !== players.length ||
        !players.every((player, i) => saved.players[i] === player)) return null;
    if (legacy && Array.isArray(saved.wins) && saved.wins.every(validEntry)) {
      return { events: saved.wins.map(({ player, at }) => ({ type: "win", player, at })), past: [] };
    }
    if (legacy || !Array.isArray(saved.events) || !saved.events.every(validEvent)) return null;
    const { events, past = [] } = saved;
    const validPast = Array.isArray(past) && past.every((game) =>
      Number.isSafeInteger(game?.endedAt) && game.endedAt >= 0 &&
      Number.isFinite(new Date(game.endedAt).getTime()) &&
      Array.isArray(game.events) && game.events.every(validEvent));
    if (validPast) return { events, past };
    return { events, past, pastInvalid: true, pastSource: pastSource(raw) };
  }

  function backup(storage, key, raw) {
    const prefix = key + ".bad.";
    for (let i = 0; i < storage.length; i += 1) {
      const backupKey = storage.key(i);
      if (backupKey?.startsWith(prefix) && storage.getItem(backupKey) === raw) return;
    }
    let timestamp = Date.now();
    while (storage.getItem(prefix + timestamp) !== null) timestamp += 1;
    storage.setItem(prefix + timestamp, raw);
  }

  function load(storage, { backupInvalid = true } = {}) {
    const raw = storage.getItem(storageKey);
    const legacy = raw === null;
    const source = legacy ? storage.getItem(legacyKey) : raw;
    if (source === null) return { events: [], past: [], raw };
    const record = decode(source, legacy);
    if (record) return { ...record, raw, migrated: legacy };
    if (backupInvalid) {
      try {
        backup(storage, legacy ? legacyKey : storageKey, source);
      } catch {
        // The original remains available if storage is readable but writes are blocked.
      }
    }
    return { events: [], past: [], raw, invalid: true };
  }

  class StaleWrite extends Error {}
  class BackupFailed extends Error {}

  function assertCurrent(storage, expectedRaw) {
    if (storage.getItem(storageKey) !== expectedRaw) throw new StaleWrite();
  }

  function save(storage, events, past, expectedRaw, originalPast) {
    const body = JSON.stringify({ players, events });
    const raw = body.slice(0, -1) + ',"past":' + (originalPast ?? JSON.stringify(past)) + "}";
    assertCurrent(storage, expectedRaw);
    storage.setItem(storageKey, raw);
    return raw;
  }

  function reset(storage, state, at) {
    const { raw: expectedRaw, events, past, pastInvalid } = state;
    const archive = pastInvalid ? [] : past;
    const nextPast = events.length ? [...archive, { endedAt: at, events }].slice(-50) : archive;
    if (pastInvalid) {
      assertCurrent(storage, expectedRaw);
      try {
        backup(storage, storageKey, expectedRaw);
      } catch {
        throw new BackupFailed();
      }
    }
    const raw = save(storage, [], nextPast, expectedRaw);
    return { stack: 0, events: [], past: nextPast, raw };
  }

  return { storageKey, players, update, decode, load, save, reset, StaleWrite, BackupFailed };
})();

if (typeof window !== "undefined") window.unoGame = unoGame;
if (typeof module !== "undefined" && module.exports) module.exports = unoGame;
