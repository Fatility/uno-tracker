(() => {
  const players = ["Aqib", "Ammad", "Tahir"];
  const at = Date.UTC(2026, 11, 9, 18);
  const win = (player, i) => ({ type: "win", player, at: at + i * 60000 });
  const draw = (player, n, i) => ({ type: "draw", player, n, at: at + i * 60000 });
  const events = [
    draw("Aqib", 14, 1), win("Aqib", 2), draw("Ammad", 8, 3), win("Ammad", 4),
    win("Tahir", 5), win("Ammad", 6), win("Aqib", 7), draw("Tahir", 22, 8),
    win("Ammad", 9), win("Aqib", 10), win("Tahir", 11), win("Ammad", 12),
    win("Tahir", 13), win("Ammad", 14), win("Aqib", 15), win("Ammad", 16),
  ];
  const past = [
    { endedAt: at - 86400000 * 3, events: [win("Ammad", -4500), draw("Tahir", 4, -4499), win("Ammad", -4498)] },
    { endedAt: at - 86400000 * 2, events: [win("Aqib", -3000), draw("Ammad", 4, -2999), win("Aqib", -2998)] },
    { endedAt: at - 86400000, events: [
      win("Tahir", -1500), draw("Aqib", 8, -1499), win("Ammad", -1498), win("Tahir", -1497),
    ] },
  ];
  localStorage.setItem("uno.v2", JSON.stringify({ players, events, past }));
})();
