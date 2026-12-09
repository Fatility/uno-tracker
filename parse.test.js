"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const parse = require("./parse.js");

test("recognizes only complete player phrases and normalizes case, spacing and punctuation", () => {
  const phrases = [
    ["Ammad one", "Ammad"], ["ammad 1", "Ammad"], ["Ammad won", "Ammad"],
    ["Tahir wins", "Tahir"], ["akif one", "Aqib"], ["Akif.", "Aqib"],
    ["Ahmad", "Ammad"], ["  TAHIR\t wins!?  ", "Tahir"],
    ["aqib", "Aqib"], ["akib", "Aqib"], ["aqeeb", "Aqib"], ["akeeb", "Aqib"],
    ["amad", "Ammad"], ["amaad", "Ammad"], ["tair", "Tahir"],
    ["taheer", "Tahir"], ["tahar", "Tahir"],
  ];
  for (const [phrase, player] of phrases) {
    assert.deepEqual(parse(phrase), { player }, phrase);
  }
});

test("recognizes the four command phrases", () => {
  for (const [phrase, cmd] of [["undo", "undo"], ["score", "score"], ["total", "score"], ["new game", "new"]]) {
    assert.deepEqual(parse(phrase), { cmd }, phrase);
  }
});

test("rejects other text, combined phrases and empty input", () => {
  for (const phrase of [
    "Bilal one", "Aqib Tahir", "Tahir and Aqib", "Ammad one Ammad one",
    "undo Ammad", "Ammad: 4 wins", "",
  ]) {
    assert.equal(parse(phrase), null, phrase);
  }
});

test("also exposes the parser as a Node default import", async () => {
  assert.equal((await import("./parse.js")).default, parse);
});
