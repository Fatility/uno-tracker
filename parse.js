"use strict";

const aliases = new Map([
  ["aqib", "Aqib"], ["akib", "Aqib"], ["akif", "Aqib"],
  ["aqeeb", "Aqib"], ["akeeb", "Aqib"], ["akip", "Aqib"],
  ["ammad", "Ammad"], ["amad", "Ammad"], ["ahmad", "Ammad"], ["amaad", "Ammad"],
  ["ahmed", "Ammad"], ["emad", "Ammad"],
  ["tahir", "Tahir"], ["tair", "Tahir"], ["taheer", "Tahir"], ["tahar", "Tahir"],
]);
const winMarker = /^(?:one|1|wins|won)$/;
const reservedTokens = new Set([
  "undo", "score", "total", "new", "game", "stop", "cancel", "plus", "draw",
  "draws", "takes", "picks", "up", "wild", "two", "four", "one", "wins", "won",
]);

function normalize(text) {
  return text.toLowerCase().trim().replace(/\s+/g, " ")
    .replace(/[.,!?]+$/, "").trimEnd();
}

function learnableAlias(text) {
  if (typeof text !== "string") return null;
  const words = normalize(text).split(" ");
  if (!winMarker.test(words.pop())) return null;
  const alias = words.join(" ");
  if (!/^(?:[a-z]{4,}|[a-z]+ [a-z]{2,})$/.test(alias) || alias.replace(" ", "").length < 4) return null;
  if (aliases.has(words[0]) || words[0] === "amid" ||
      words.some((word) => reservedTokens.has(word))) return null;
  return alias;
}

function drawAmount(phrase) {
  if (/^(?:\+ ?2|plus (?:two|2)|draw two)$/.test(phrase)) return 2;
  if (/^(?:\+ ?4|plus (?:four|4)|draw four|wild draw four)$/.test(phrase)) return 4;
  return 0;
}

function parse(text, learned = {}) {
  if (typeof text !== "string") return null;

  const phrase = normalize(text);
  if (phrase === "undo") return { cmd: "undo" };
  if (phrase === "score" || phrase === "total") return { cmd: "score" };
  if (phrase === "new game") return { cmd: "new" };
  if (phrase === "stop" || phrase === "cancel") return { cmd: "clearstack" };

  const fx = drawAmount(phrase);
  if (fx) return { fx };
  if (/^amid (?:one|1|wins|won)$/.test(phrase)) return { player: "Ammad" };

  const name = phrase.match(/^([a-z]+)(?: (.+))?$/);
  const player = name && aliases.get(name[1]);
  if (!player) {
    const alias = learnableAlias(text);
    return alias && Object.hasOwn(learned, alias) ? { player: learned[alias] } : null;
  }
  const suffix = name[2];
  if (suffix === undefined || winMarker.test(suffix)) return { player };
  const repeatedNames = suffix.split(" ");
  if (repeatedNames.length <= 2 && repeatedNames.every((token) => aliases.get(token) === player)) {
    return { player };
  }
  if (/^(?:takes|draws|picks up)$/.test(suffix)) return { cmd: "take", player };
  const namedFx = drawAmount(suffix);
  return namedFx ? { fx: namedFx, player } : null;
}

function resolve(transcripts, learned = {}) {
  const results = transcripts.map((text) => parse(text, learned)).filter((result) => result !== null);
  const [first] = results;
  if (!first) return null;
  return results.every(({ cmd, fx, player }) =>
    cmd === first.cmd && fx === first.fx && player === first.player
  ) ? first : null;
}

if (typeof window !== "undefined") {
  window.parse = parse;
  window.resolve = resolve;
  window.learnableAlias = learnableAlias;
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = parse;
  module.exports.resolve = resolve;
  module.exports.learnableAlias = learnableAlias;
}
