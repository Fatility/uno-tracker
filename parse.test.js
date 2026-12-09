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

test("recognizes complete named and unnamed stack contributions", () => {
  for (const [fx, phrases] of [
    [2, ["plus two", "+2", "+ 2", "plus 2", "draw two"]],
    [4, ["plus four", "+4", "+ 4", "plus 4", "draw four"]],
  ]) {
    for (const phrase of phrases) {
      assert.deepEqual(parse(phrase), { fx });
      assert.deepEqual(parse(`  Ammad   ${phrase.toUpperCase()}! `), { fx, player: "Ammad" });
    }
  }
  assert.deepEqual(parse("wild draw four"), { fx: 4 });
  assert.deepEqual(parse("taheer +2"), { fx: 2, player: "Tahir" });
});

test("recognizes take and clear commands and rejects incomplete or combined commands", () => {
  for (const phrase of ["Akif takes", "Aqib draws", "Aqib picks up"]) {
    assert.deepEqual(parse(phrase), { cmd: "take", player: "Aqib" });
  }
  for (const phrase of ["stop", "cancel"]) assert.deepEqual(parse(phrase), { cmd: "clearstack" });
  for (const phrase of [
    "plus five", "plus two Ammad one", "takes", "Ammad takes Tahir",
    "Ammad wild draw four", "Tahir stop", "draw 2", "unknown plus two",
  ]) {
    assert.equal(parse(phrase), null, phrase);
  }
});
