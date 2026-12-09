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
      return saved.wins.map(({ player, at }) => ({ type: "win", player, at }));
    }
    if (!legacy && Array.isArray(saved.events) && saved.events.every(validEvent)) return saved.events;
    return null;
  }

  function load(storage) {
    let key = storageKey;
    let raw = storage.getItem(key);
    if (raw === null) {
      key = legacyKey;
      raw = storage.getItem(key);
    }
    if (raw === null) return { events: [] };
    const legacy = key === legacyKey;
    const events = decode(raw, legacy);
    if (events) return { events, migrated: legacy };
    const invalid = { events: [], invalid: true };
    try {
      const prefix = key + ".bad.";
      for (let i = 0; i < storage.length; i += 1) {
        const backupKey = storage.key(i);
        if (backupKey?.startsWith(prefix) && storage.getItem(backupKey) === raw) return invalid;
      }
      let timestamp = Date.now();
      while (storage.getItem(prefix + timestamp) !== null) timestamp += 1;
      storage.setItem(prefix + timestamp, raw);
    } catch {
      // Storage can be readable even when writes are blocked.
    }
    return invalid;
  }

  function save(storage, events) {
    storage.setItem(storageKey, JSON.stringify({ players, events }));
  }

  return { players, update, load, save };
})();

if (typeof window !== "undefined") window.unoGame = unoGame;
if (typeof module !== "undefined" && module.exports) module.exports = unoGame;
