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
    { day: "2026-12-06", wins: { Aqib: 2, Ammad: 2, Tahir: 1 } },
    { day: "2026-12-07", wins: { Aqib: 3, Ammad: 1, Tahir: 2 } },
    { day: "2026-12-08", wins: { Aqib: 3, Ammad: 4, Tahir: 1 } },
  ];
  localStorage.setItem("uno.v2", JSON.stringify({ players, events, past }));
})();
