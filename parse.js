"use strict";

const aliases = new Map([
  ["aqib", "Aqib"], ["akib", "Aqib"], ["akif", "Aqib"],
  ["aqeeb", "Aqib"], ["akeeb", "Aqib"],
  ["ammad", "Ammad"], ["amad", "Ammad"], ["ahmad", "Ammad"], ["amaad", "Ammad"],
  ["tahir", "Tahir"], ["tair", "Tahir"], ["taheer", "Tahir"], ["tahar", "Tahir"],
]);

function parse(text) {
  if (typeof text !== "string") return null;

  const phrase = text.toLowerCase().trim().replace(/\s+/g, " ")
    .replace(/[.,!?]+$/, "").trimEnd();
  if (phrase === "undo") return { cmd: "undo" };
  if (phrase === "score" || phrase === "total") return { cmd: "score" };
  if (phrase === "new game") return { cmd: "new" };

  const name = phrase.match(/^([a-z]+)(?: (?:one|1|wins|won))?$/);
  const player = name && aliases.get(name[1]);
  return player ? { player } : null;
}

if (typeof window !== "undefined") window.parse = parse;
if (typeof module !== "undefined" && module.exports) module.exports = parse;
