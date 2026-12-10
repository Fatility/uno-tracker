"use strict";

const unoAliases = (() => {
  const key = "uno.aliases.v1";
  const limit = 50;

  function create({ getStorage, events, players, learnableAlias }) {
    function valid(alias, player) {
      return typeof alias === "string" && learnableAlias(alias + " one") === alias && players.includes(player);
    }

    function read(storage) {
      const raw = storage.getItem(key);
      let saved;
      try {
        saved = JSON.parse(raw);
      } catch {
        return {};
      }
      if (!saved || typeof saved !== "object" || Array.isArray(saved)) return {};
      return Object.fromEntries(Object.entries(saved).filter(([alias, player]) => valid(alias, player)).slice(0, limit));
    }

    let learned = {};
    function refresh() {
      try {
        learned = read(getStorage());
      } catch {
        learned = {};
      }
    }

    refresh();
    events.addEventListener("storage", (event) => {
      try {
        if ((event.key === key || event.key === null) && event.storageArea === getStorage()) refresh();
      } catch {
        // Access to local storage may be blocked.
      }
    });

    function save(alias, player) {
      try {
        if (!valid(alias, player)) return "Couldn’t save that name";
        const storage = getStorage();
        learned = read(storage);
        if (!Object.hasOwn(learned, alias) && Object.keys(learned).length >= limit) return "Too many learned names";
        const next = { ...learned, [alias]: player };
        storage.setItem(key, JSON.stringify(next));
        learned = next;
        return "";
      } catch {
        return "Couldn’t save that name";
      }
    }

    function forget() {
      try {
        getStorage().removeItem(key);
        learned = {};
        return "";
      } catch {
        return "Couldn’t forget learned names";
      }
    }

    return { get: () => learned, save, forget };
  }

  return { key, create };
})();

if (typeof window !== "undefined") window.unoAliases = unoAliases;
if (typeof module !== "undefined" && module.exports) module.exports = unoAliases;
