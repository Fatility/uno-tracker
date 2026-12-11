"use strict";

const assert = require("node:assert/strict");
const { test } = require("node:test");
const parse = require("./parse.js");
const { resolve, learnableAlias } = parse;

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

test("learned aliases require an explicit win marker", () => {
  const learned = { "a keeb": "Aqib" };
  for (const suffix of ["one", "1", "wins", "won"]) {
    assert.deepEqual(parse("a keeb " + suffix, learned), { player: "Aqib" });
  }
  for (const phrase of ["a keeb", "a keeb takes", "a keeb plus two", "a keeb one won", "a keeb one . !"]) {
    assert.equal(parse(phrase, learned), null, phrase);
  }
  assert.equal(parse("a keeb one", Object.create(learned)), null);
  assert.equal(parse("constructor one"), null);
});

test("learned data cannot shadow commands or built-in names", () => {
  const learned = { undo: "Aqib", "plus two": "Tahir", aqib: "Ammad", amid: "Tahir", "aqib other": "Tahir" };
  assert.deepEqual(parse("undo", learned), { cmd: "undo" });
  assert.deepEqual(parse("plus two", learned), { fx: 2 });
  assert.deepEqual(parse("aqib wins", learned), { player: "Aqib" });
  assert.deepEqual(parse("amid one", learned), { player: "Ammad" });
  assert.equal(parse("aqib other one", learned), null);
});

test("resolves learned aliases across alternatives and rejects disagreements", () => {
  const learned = { "a keeb": "Aqib", "tar here": "Tahir" };
  assert.deepEqual(resolve(["unknown", "a keeb one", "Akif"], learned), { player: "Aqib" });
  for (const other of ["Ammad", "tar here won", "undo", "plus two"]) {
    assert.equal(resolve(["a keeb one", other], learned), null);
    assert.equal(resolve([other, "a keeb one"], learned), null);
  }
});

test("learnable aliases have one win marker, valid words, and no reserved or built-in prefix", () => {
  for (const [phrase, alias] of [
    ["a keeb one", "a keeb"], ["a cave one", "a cave"], ["tar here won", "tar here"],
    ["  A\tKEEB  1!? ", "a keeb"], ["bibi wins", "bibi"],
  ]) {
    assert.equal(learnableAlias(phrase), alias, phrase);
  }
  for (const phrase of [
    "", "hello world", "plus two", "the one", "one one", "aqib x one", "amid one", "x one",
    "a b c one", "undo one", "sara x one", "one sara one", "a bc one", "akif jane one",
    "amid jane one", "a keeb 1 one", "akif one", "a-keeb one",
  ]) {
    assert.equal(learnableAlias(phrase), null, phrase);
  }
});
