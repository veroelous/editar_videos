// Ilustrações da história do cruzeiro (palestra "A linha da vida", D+): 4 quadros estáticos, um por segundo de 0 a 4.
// Recontam a história do vídeo de terceiros (que saiu do corte por direitos autorais). Compor só no centro (y 420–1500): vai virar painel quadrado.
CFG = { title: [], titleEnd: 0, emph: [], cta: 999, shakes: [], capY: 1610, noCap: [[0, 99]] };
const PAX = o => person(Object.assign({ shirt: "#e7b54a", pants: "#4a5a7a", glasses: false, hair: "curly", skin: "#d9a57e" }, o));
function ship(x, y, s) {
  let g = P("M-520 0 L520 0 L440 170 L-470 170 Z", "#fff") + R(-500, 40, 960, 34, "#2b6bfb", 0, 0) + P("M-520 0 L520 0 L440 170 L-470 170 Z");
  g += R(-400, -110, 800, 110, "#f4f1ea") + R(-300, -210, 560, 100, "#f4f1ea") + R(-180, -290, 300, 80, "#f4f1ea");
  for (let i = 0; i < 12; i++) g += C(-360 + i * 64, -55, 14, "#7fb6e6", 4);
  for (let i = 0; i < 8; i++) g += R(-270 + i * 64, -180, 34, 40, "#7fb6e6", 6, 4);
  g += P("M-60 -290 L-40 -420 L60 -420 L50 -290 Z", "#d23b2f") + R(-44, -440, 110, 30, "#1d1a17", 6, 0);
  return G(`translate(${x} ${y}) scale(${s})`, g);
}
function can(x, y, s, a = 0) { return G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, R(-40, -60, 80, 120, "#c9c9c9", 10) + R(-40, -30, 80, 60, "#c0392b", 0, 5) + txt(0, 10, "FEIJÃO", "blk", 17, "#fff")); }
function biscuit(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, R(-70, -40, 140, 80, "#f2c14e", 10) + txt(0, 10, "BOLACHA", "blk", 22, INK)); }
function garland(y) { let g = P(`M-60 ${y} Q300 ${y + 90} 540 ${y} Q780 ${y + 90} 1140 ${y}`, "none", 5); const cols = ["#f2c14e", "#d23b2f", "#2b6bfb", "#5aa05a"]; for (let i = 0; i < 16; i++) { const x = -40 + i * 76, yy = y + 40 * Math.sin(Math.PI * ((x + 60) % 600) / 600); g += C(x, yy + 12, 16, cols[i % 4], 5); } return g; }

// 1 — o sonho: navio no Mediterrâneo
scene(0, 1, t => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + C(860, 560, 90, "#ffd96a", 7);
  s += cloud(260, 560, .8) + cloud(720, 700, .55);
  s += R(-600, 1180, 2280, 1500, "#3e86a8", 0, 0) + P("M-100 1250 q60 -20 120 0 t120 0 M520 1300 q60 -20 120 0 t120 0 M200 1420 q60 -20 120 0 t120 0", "none", 6, `stroke="#fff" opacity=".7"`);
  s += ship(540, 1180, .82);
  s += P("M180 820 q20 -20 40 0 q20 -20 40 0 M300 760 q16 -16 32 0 q16 -16 32 0", "none", 6);
  return s;
});
// 2 — a cabine: latas de feijão e bolachas
scene(1, 2, t => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#d8c7a6"/>` + R(-600, 1380, 2280, 1200, "#8a6a4a", 0, 7);
  s += C(800, 720, 120, "#3e86a8", 14) + P("M700 740 q50 -20 100 0 t100 0", "none", 6, `stroke="#fff" opacity=".7"`) + C(800, 720, 120, "none", 14);
  s += R(560, 1080, 420, 300, "#5a3a22", 16) + R(580, 1100, 380, 120, "#7a5a3a", 10, 5);
  s += can(640, 1050, .9) + can(730, 1050, .9) + can(820, 1050, .9, 8) + biscuit(900, 1040, .7);
  s += PAX({ x: 330, y: 1470, s: .78, sit: true, arm: "chest", m: 0, sad: .6, brow: .2, look: [6, 4] });
  s += can(350, 1150, .6, -10);
  return s;
});
// 3 — a festa lá fora, ele na porta da cabine
scene(2, 3, t => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#2a2347"/>` + garland(520);
  for (let i = 0; i < 10; i++) s += C(rnd(i) * 1080, 600 + rnd(i * 3) * 300, 6 + rnd(i * 7) * 8, "#fff", 0, `opacity=".8"`);
  s += R(560, 1150, 520, 60, "#7a4e2e", 10, 7) + C(660, 1120, 36, "#e0603a", 6) + C(760, 1120, 36, "#f2c14e", 6) + C(860, 1120, 36, "#5aa05a", 6) + C(960, 1120, 36, "#d23b2f", 6);
  s += person({ x: 700, y: 1500, s: .52, shirt: "#d23b2f", glasses: false, hair: "bun", skin: "#c98f6a", arm: "up", arm2: "up", smile: 1, m: .5 });
  s += person({ x: 900, y: 1500, s: .52, shirt: "#2b6bfb", glasses: false, hair: "slick", arm: "wave", smile: 1, grin: true });
  s += R(-100, 600, 470, 1000, "#d8c7a6", 0, 7) + R(250, 760, 120, 840, "#5a3a22", 0, 7);
  s += G("translate(300 1560) scale(.62)", face({ m: 0, sad: .8, brow: .4, look: [10, 0], skin: "#d9a57e", hair: "curly", glasses: false }));
  return s;
});
// 4 — o último dia: tudo já estava incluído
scene(3, 4, t => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#efe7d8"/>` + C(540, 1000, 560, "#e4d7c0", 0);
  s += PAX({ x: 420, y: 1640, s: .76, arm: "show", m: .9, brow: 1, sweat: true, look: [8, -4] });
  s += G("translate(220 560) rotate(-8) scale(.7)", R(-150, -90, 300, 180, "#fff", 14, 7) + P("M-150 -30 L150 -30", "none", 4, `stroke-dasharray="12 10"`) + txt(0, -45, "PASSAGEM", "blk", 34, INK) + txt(0, 25, "CRUZEIRO", "med", 28, "#555"));
  s += sticker(250, 690, "TUDO INCLUSO", -8, 1, GOLD, 44);
  s += person({ x: 860, y: 1560, s: .72, suit: "#1f2f5a", glasses: false, hair: "slick", skin: "#c98f6a", smile: 1, arm: "open" });
  return s;
});
