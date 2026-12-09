"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const parse = require("./parse.js");
const { resolve } = parse;

test("recognizes the approved variants and limits amid to explicit wins", () => {
  for (const phrase of ["Ahmed", "Emad", "amid one", "amid 1", "amid wins", "amid won"]) {
    assert.deepEqual(parse(phrase), { player: "Ammad" }, phrase);
  }
  assert.deepEqual(parse("Akip"), { player: "Aqib" });
  for (const phrase of [
    "amid", "amid amid", "Ammad amid", "amid plus two", "amid takes",
    "ahmet", "amed", "ammed", "imad", "hammad", "aqeb", "akeep", "aquib", "taher", "tahire",
  ]) {
    assert.equal(parse(phrase), null, phrase);
  }
});

test("counts a name repeated two or three times as a single win", () => {
  for (const phrase of ["Ammad Ammad", "Ammad Ammad Ammad", "Ahmed Ammad"]) {
    assert.deepEqual(parse(phrase), { player: "Ammad" }, phrase);
  }
  for (const phrase of ["Ammad Ammad Ammad Ammad", "Ammad Tahir", "Ammad one Ammad one"]) {
    assert.equal(parse(phrase), null, phrase);
  }
});

test("resolves alternatives when the recognized actions agree", () => {
  assert.deepEqual(resolve(["Bilal", "Ahmed"]), { player: "Ammad" });
  assert.deepEqual(resolve(["score", "total"]), { cmd: "score" });
  assert.deepEqual(resolve(["Ahmed", "Ammad won"]), { player: "Ammad" });
  assert.equal(resolve([]), null);
  assert.equal(resolve(["Bilal"]), null);
});

test("rejects conflicting alternatives in either order", () => {
  for (const [first, second] of [
    ["undo", "Ahmed"], ["plus two", "Ahmed plus two"],
    ["Ahmed", "Ahmed takes"], ["Ahmed", "Akip"],
  ]) {
    assert.equal(resolve([first, second]), null);
    assert.equal(resolve([second, first]), null);
  }
});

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
    [4, ["plus four", "+4", "+ 4", "plus 4", "draw four", "wild draw four"]],
  ]) {
    for (const phrase of phrases) {
      assert.deepEqual(parse(phrase), { fx });
      assert.deepEqual(parse(`  Ammad   ${phrase.toUpperCase()}! `), { fx, player: "Ammad" });
    }
  }
  assert.deepEqual(parse("taheer +2"), { fx: 2, player: "Tahir" });
});

test("recognizes take and clear commands and rejects incomplete or combined commands", () => {
  for (const phrase of ["Akif takes", "Aqib draws", "Aqib picks up"]) {
    assert.deepEqual(parse(phrase), { cmd: "take", player: "Aqib" });
  }
  for (const phrase of ["stop", "cancel"]) assert.deepEqual(parse(phrase), { cmd: "clearstack" });
  for (const phrase of [
    "plus five", "plus two Ammad one", "takes", "Ammad takes Tahir",
    "Tahir stop", "draw 2", "unknown plus two",
  ]) {
    assert.equal(parse(phrase), null, phrase);
  }
});
