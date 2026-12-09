"use strict";

const aliases = new Map([
  ["aqib", "Aqib"], ["akib", "Aqib"], ["akif", "Aqib"],
  ["aqeeb", "Aqib"], ["akeeb", "Aqib"],
  ["ammad", "Ammad"], ["amad", "Ammad"], ["ahmad", "Ammad"], ["amaad", "Ammad"],
  ["tahir", "Tahir"], ["tair", "Tahir"], ["taheer", "Tahir"], ["tahar", "Tahir"],
]);

function drawAmount(phrase) {
  if (/^(?:\+ ?2|plus (?:two|2)|draw two)$/.test(phrase)) return 2;
  if (/^(?:\+ ?4|plus (?:four|4)|draw four)$/.test(phrase)) return 4;
  return 0;
}

function parse(text) {
  if (typeof text !== "string") return null;

  const phrase = text.toLowerCase().trim().replace(/\s+/g, " ")
    .replace(/[.,!?]+$/, "").trimEnd();
  if (phrase === "undo") return { cmd: "undo" };
  if (phrase === "score" || phrase === "total") return { cmd: "score" };
  if (phrase === "new game") return { cmd: "new" };
  if (phrase === "stop" || phrase === "cancel") return { cmd: "clearstack" };

  const fx = phrase === "wild draw four" ? 4 : drawAmount(phrase);
  if (fx) return { fx };

  const name = phrase.match(/^([a-z]+)(?: (.+))?$/);
  const player = name && aliases.get(name[1]);
  if (!player) return null;
  const suffix = name[2];
  if (suffix === undefined || /^(?:one|1|wins|won)$/.test(suffix)) return { player };
  if (/^(?:takes|draws|picks up)$/.test(suffix)) return { cmd: "take", player };
  const namedFx = drawAmount(suffix);
  return namedFx ? { fx: namedFx, player } : null;
}

if (typeof window !== "undefined") window.parse = parse;
if (typeof module !== "undefined" && module.exports) module.exports = parse;
