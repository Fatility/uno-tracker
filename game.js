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

  const pastLimit = 30;

  function validDay(day) {
    if (typeof day !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(day)) return false;
    const date = new Date(day + "T00:00:00Z");
    return Number.isFinite(date.getTime()) && date.toISOString().slice(0, 10) === day;
  }

  function validDayEntry(entry) {
    const wins = entry?.wins;
    return validDay(entry?.day) && wins && typeof wins === "object" && !Array.isArray(wins) &&
      Object.keys(wins).length === players.length && players.every((player) =>
        Object.hasOwn(wins, player) && Number.isSafeInteger(wins[player]) && wins[player] >= 0);
  }

  function localDay(at) {
    const date = new Date(at);
    const year = date.getFullYear();
    if (!Number.isInteger(year) || year < 0 || year > 9999) {
      throw new RangeError("Win date is outside the archive date range");
    }
    const twoDigits = (number) => String(number).padStart(2, "0");
    return String(year).padStart(4, "0") + "-" + twoDigits(date.getMonth() + 1) + "-" + twoDigits(date.getDate());
  }

  function recentDays(days) {
    return [...days].sort((first, second) => first.day.localeCompare(second.day)).slice(-pastLimit);
  }

  function archiveWins(past, events) {
    const wins = events.filter((event) => event.type === "win");
    if (wins.length === 0) return past;
    const byDay = new Map(past.map(({ day, wins }) => [day, { day, wins: { ...wins } }]));
    for (const { at, player } of wins) {
      const day = localDay(at);
      if (!byDay.has(day)) {
        byDay.set(day, { day, wins: Object.fromEntries(players.map((name) => [name, 0])) });
      }
      const scores = byDay.get(day).wins;
      if (!Number.isSafeInteger(scores[player] + 1)) throw new RangeError("Archived win count is too large");
      scores[player] += 1;
    }
    return recentDays(byDay.values());
  }

  function validOldGame(game) {
    return game && !Object.hasOwn(game, "day") && !Object.hasOwn(game, "wins") &&
      Number.isSafeInteger(game.endedAt) && game.endedAt >= 0 &&
      Number.isFinite(new Date(game.endedAt).getTime()) &&
      Array.isArray(game.events) && game.events.every(validEvent);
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
    if (Array.isArray(past)) {
      if (past.every(validDayEntry) && new Set(past.map(({ day }) => day)).size === past.length) {
        return { events, past: recentDays(past) };
      }
      if (past.every(validOldGame)) {
        try {
          return { events, past: archiveWins([], past.flatMap((game) => game.events)), migrated: true };
        } catch (error) {
          if (!(error instanceof RangeError)) throw error;
          // Preserve old records that cannot be represented by the day format.
        }
      }
    }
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

  function load(storage, { backupInvalid = true, migratePast = true } = {}) {
    const raw = storage.getItem(storageKey);
    const legacy = raw === null;
    const source = legacy ? storage.getItem(legacyKey) : raw;
    if (source === null) return { events: [], past: [], raw };
    const record = decode(source, legacy);
    if (record?.migrated) {
      if (migratePast) {
        try {
          assertCurrent(storage, raw);
          backup(storage, storageKey, raw);
          const converted = save(storage, record.events, record.past, raw);
          return { events: record.events, past: record.past, raw: converted, migrated: false };
        } catch (error) {
          if (error instanceof StaleWrite) throw error;
        }
      }
      return { events: record.events, past: [], pastInvalid: true, pastSource: pastSource(raw), raw, migrated: false };
    }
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

  function reset(storage, state) {
    const { raw: expectedRaw, events, past, pastInvalid } = state;
    const archive = pastInvalid ? [] : past;
    const nextPast = archiveWins(archive, events);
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
