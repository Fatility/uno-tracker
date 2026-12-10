"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const { create, key } = require("./aliases.js");
const { players } = require("./game.js");
const { learnableAlias } = require("./parse.js");

function setup(input = null) {
  let raw = input;
  const storage = {
    getItem: () => raw,
    setItem(name, value) {
      assert.equal(name, key);
      raw = value;
    },
    removeItem(name) {
      assert.equal(name, key);
      raw = null;
    },
  };
  let listener;
  const events = {
    addEventListener(event, callback) {
      assert.equal(event, "storage");
      listener = callback;
    },
  };
  const store = create({ getStorage: () => storage, events, players, learnableAlias });
  return { store, storage, changed: (name, area = storage) => listener({ key: name, storageArea: area }) };
}

test("validates aliases and players on load and save", () => {
  const { store } = setup(JSON.stringify({
    "a keeb": "Aqib", amid: "Ammad", "jo anne": "Someone", "Tar here": "Tahir", "sara x": "Tahir",
  }));
  assert.deepEqual(store.get(), { "a keeb": "Aqib" });
  assert.equal(store.save("tar here", "Tahir"), "");
  assert.equal(store.save("ahmed", "Tahir"), "Couldn’t save that name");
  assert.equal(store.save("james", "Other"), "Couldn’t save that name");
  assert.deepEqual(store.get(), { "a keeb": "Aqib", "tar here": "Tahir" });
  for (const input of ["{", "[]", "null", '"text"']) assert.deepEqual(setup(input).store.get(), {});
});

test("caps loaded and newly saved aliases at 50 entries", () => {
  const entries = Array.from({ length: 51 }, (_, i) => [
    "name " + String.fromCharCode(97 + Math.floor(i / 26), 97 + i % 26), "Aqib",
  ]);
  const { store } = setup(JSON.stringify(Object.fromEntries(entries)));
  assert.deepEqual(store.get(), Object.fromEntries(entries.slice(0, 50)));
  assert.equal(store.save("newname", "Aqib"), "Too many learned names");
  assert.equal(store.save(entries[0][0], "Tahir"), "");
  assert.equal(Object.keys(store.get()).length, 50);
});

test("failed writes leave prior aliases intact and successful forget clears the store", () => {
  const { store, storage } = setup('{"a keeb":"Aqib"}');
  const removeItem = storage.removeItem;
  storage.setItem = storage.removeItem = () => { throw Error("Blocked"); };
  assert.equal(store.save("tar here", "Tahir"), "Couldn’t save that name");
  assert.equal(store.forget(), "Couldn’t forget learned names");
  assert.deepEqual(store.get(), { "a keeb": "Aqib" });
  storage.removeItem = removeItem;
  assert.equal(store.forget(), "");
  assert.equal(storage.getItem(key), null);
  assert.deepEqual(store.get(), {});
});

test("storage events refresh aliases from local storage and ignore other areas and keys", () => {
  const { store, storage, changed } = setup();
  storage.setItem(key, '{"tar here":"Tahir"}');
  changed("uno.v2");
  changed(key, {});
  assert.deepEqual(store.get(), {});
  changed(key);
  assert.deepEqual(store.get(), { "tar here": "Tahir" });
  storage.removeItem(key);
  changed(null);
  assert.deepEqual(store.get(), {});
});
