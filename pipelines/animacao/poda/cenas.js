// Nº 12 "Deus vai dando corda" (Videira) — voz do próprio Short. O rapaz amarrado na corda e o Galho são a mesma história. Deus = luz.
const CTA = 57.6, FIM = 60.6, DUR = 63.9;
CFG = { title: [["Deus", "blk"], ["vai dando", "blk"], ["corda.", "em"]], titleEnd: wt(7) - .1, cta: CTA, emph: ["dói,", "dói.", "cuidado.", "fruto.", "pertinho", "besteiras,", "compra.", "corda.", "apodrecer,", "galho.", "podar.", "perder."], shakes: [wt(114)], capY: 1640, noCap: [] };
const parreira = (t, L = 0) => { let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + (L ? presence(860, 480, L, t) : "") + P("M-600 1480 Q300 1400 1680 1500 L1680 2400 L-600 2400 Z", "#8fb35f"); const v = "M190 1580 C120 1350 270 1200 180 1000 C120 840 240 700 190 480"; return s + P(v, "none", 118) + P(v, "none", 100, `stroke="#7a5230"`) + leaf(160, 520, 1.5, -150) + leaf(240, 640, 1.4, -20) + leaf(120, 900, 1.4, 170) + leaf(230, 1300, 1.4, -10); };
const luzCorda = (x, y, k, t) => presence(x, y, k, t);
// 0 — capa: o galho encara a câmera, a tesoura chegando
scene(0, wt(7), (t, lt) => parreira(t, .7) + galho(230, 1080, 1.6, t, Object.assign({ fruit: .9, kind: "uva", brow: .8, sad: .7, sweat: true, look: [0, 0] }, t < .45 ? { blink: false } : { look: [9, -8] })) + sciss(930, 700 - Math.sin(t * 3) * 14, .95, -150, .6 + Math.sin(t * 5) * .4) + (t >= wt(6) ? sticker(330, 700, "É CUIDADO", -4, pr(t, wt(6), .3), "#fff", 60) : "") + scrim(.5));
cue(.5, "click", 1); cue(wt(2), "click", 1); cue(wt(6), "pop", .5);
// 1 — "Está podando pra quê? Pra dar mais fruto."
scene(wt(7), wt(16), (t, lt) => {
  const c = wt(9) + .3, cut = t >= c, f = pr(t, c, 1.1), g = pr(t, wt(14), .6);
  let s = parreira(t, .6) + galho(230, 940, 1.45, t, { look: cut ? [0, 0] : [10, 0], brow: 1, smile: g ? 1 : 0, sad: cut && !g ? .6 : 0, fruit: g ? 1.25 * back(g) : 0, kind: "uva", band: cut });
  s += G(`translate(${840 + f * 60} ${900 + f * f * 900}) rotate(${f * 160})`, P("M-60 0 Q40 -30 150 -10", "none", 40) + P("M-60 0 Q40 -30 150 -10", "none", 26, `stroke="#7d6a58"`) + leaf(100, -20, .9, -30, "#a8904a"));
  if (g) s += grapes(330, 1130, 1.0 * back(g)) + grapes(500, 1140, .9 * back(g));
  return s + sciss(cut ? 860 + f * 300 : 880, cut ? 800 - f * 500 : 780, .85, -165, cut ? 0 : .5 + .5 * Math.sin(t * 10)) + (g ? sticker(620, 460, "MAIS FRUTO", -4, pr(t, wt(14), .3)) : "");
});
cue(wt(9) + .28, "click", 2.4); cue(wt(9) + .3, "flip", .8); cue(wt(14), "pop", .7); cue(wt(14) + .1, "chime", .4, 0, 1318);
// 2 — "a presença de Deus não é tão real quanto no vale da poda"
scene(wt(16), wt(32), (t, lt) => {
  const L = ease(pr(t, wt(20), 1.6));
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#4a5578"/>` + stars(t, 26) + P("M-600 500 L-100 300 L380 1450 L-600 1800 Z", "#2f3650", 9) + P("M1680 480 L1140 260 L690 1450 L1680 1800 Z", "#2f3650", 9) + P("M-600 1450 L1680 1450 L1680 2400 L-600 2400 Z", "#262c42", 8);
  s += presence(690, 1080, L * .8, t) + cara(t, { x: 470, y: 1610, s: .72, sit: true, sad: L > .6 ? 0 : 1, smile: L > .6 ? 1 : 0, look: L > .3 ? [9, -4] : [0, 8], brow: .5, armPts: POSE.lap, arm2: "lap" });
  return s + (t >= wt(29) ? out(540, 430, "vale da poda", 150, GOLD, "em") : "");
});
cue(wt(20), "choir", .5, 0, 2.4); cue(wt(29), "chime", .35, 0, 880);
// 3 — "fique feliz quando está sendo podado, porque pra podar Deus vem pertinho"
scene(wt(32), wt(51), (t, lt) => {
  const k = ease(pr(t, wt(43), 1.2));
  let s = parreira(t) + presence(lerp(1000, 740, k), lerp(200, 800, k), lerp(.35, .85, k), t) + galho(230, 1080, 1.5, t, { smile: t >= wt(34) ? 1 : 0, brow: 1, look: [9, -9], band: true, fruit: 1, kind: "uva", arms: k > .9 ? "up" : null });
  return s + (t >= wt(45) ? sticker(540, 420, "PERTINHO", -4, pr(t, wt(45), .3)) : "");
});
cue(wt(43), "choir", .4, 0, 1.6); cue(wt(45), "pop", .7);
// 4 — "você está fazendo as suas besteiras, Deus está lá de longe só olhando"
const amarrado = (t, x, y, s, o) => cara(t, Object.assign({ x, y, s }, o)) + R(x - 118 * s, y - 480 * s, 236 * s, 44 * s, "#d9b36a", 12 * s, 6);
scene(wt(51), wt(64), (t, lt) => {
  let s = park(t) + presence(880, 420, .34, t) + rope([[430, 1290], [620, 1500, 720, 1000], [780, 700, 870, 470]], 12);
  const w = Math.sin(t * 8) * 12;
  s += G(`translate(400 1650) rotate(${w * .6})`, C(-60, 0, 46, "#333", 9) + C(-60, 0, 14, "#999", 4) + P("M-60 -46 L-60 -96 M-110 -96 L-10 -96", "none", 14)) + G(`rotate(${w} 340 1590)`, amarrado(t, 340, 1570, .78, { grin: true, brow: 1, armPts: POSE.up, arm2: "up", blink: false, look: [0, 0] }) + item("melon", 180, 860) + item("dumbbell", 500, 850));
  return s + (t >= wt(61) ? sticker(720, 640, "SÓ OLHANDO", 4, pr(t, wt(61), .3), "#fff", 60) : "");
});
cue(wt(56), "boing", .6); cue(wt(61), "pop", .5);
// 5 — "Hum, vai, compra. Quer comprar? Vai, compra."
scene(wt(64), wt(72), (t, lt) => {
  const n = Math.min(6, 1 + Math.floor(lt * 1.9));
  let s = store(t, "LOJA", "#d23b2f", "shelf") + presence(960, 130, .4, t) + rope([[600, 1330], [900, 1500, 980, 900], [1010, 500, 960, 180]], 12) + amarrado(t, 520, 1690, .92, { grin: true, brow: 1, armPts: [[-190, -590], [-190, -450]], arm2Pts: [[-190, -590], [-190, -450]], blink: false });
  for (let i = 0; i < n; i++) { const sd = i % 2 ? 1 : -1, yy = 1310 - Math.floor(i / 2) * 150, c = ["#2b6bfb", "#e8b04a", "#5aa05a", "#c9587a", "#7a4fa8", "#e88a3a"][i]; s += G(`translate(${520 + sd * 270} ${yy}) scale(${back(pr(lt, i / 1.9 - .5, .25))})`, R(-85, -70, 170, 150, c, 10, 8) + P("M-40 -70 Q0 -130 40 -70", "none", 9) + txt(0, 28, "R$", "blk", 60, "#fff")); }
  return s + (t >= wt(70) ? sticker(400, 480, "VAI, COMPRA", -4, pr(t, wt(70), .3)) : "");
});
for (let k = 0; k < 6; k++) cue(wt(64) + .1 + k * .53, "coin", .6); cue(wt(70), "pop", .6);
// 6 — "quer começar a fazer amizade com essas pessoas?"
scene(wt(72), wt(82), (t, lt) => {
  let s = BG("#3a3550", "#2a263a") + presence(980, 150, .3, t) + R(80, 560, 340, 200, "#4a4566", 6, 6) + R(600, 480, 380, 260, "#4a4566", 6, 6);
  [[700, "#1d1a17", "slick", "#e9b98f"], [900, "#5a2f35", "none", "#c98f6a"], [560, "#2f4a3c", "curly", "#8a5a3a"]].forEach(([x, c, h, sk], i) => { const y = 1560 + (i === 2 ? 0 : 70), S = .84; s += person({ x, y, s: S, shirt: c, hair: h, skin: sk, glasses: false, smirk: 2, blink: true, armPts: i === 0 ? armPose("open", "wave", (Math.sin(t * 5) + 1) / 2) : POSE.down }) + P(`M${x - 88 * S} ${y - 895 * S} L${x + 88 * S} ${y - 895 * S} L${x + 78 * S} ${y - 840 * S} L${x + 20 * S} ${y - 840 * S} L${x} ${y - 872 * S} L${x - 20 * S} ${y - 840 * S} L${x - 78 * S} ${y - 840 * S} Z`, "#0d0d10", 6); });
  s += rope([[250, 1300], [60, 1500, 40, 900], [30, 400, 900, 180]], 10) + amarrado(t, 230, 1640, .84, { smile: 1, look: [9, 0], brow: .9, armPts: POSE.down, arm2: "open" });
  return s + (t >= wt(80) ? sticker(480, 420, "ESSAS PESSOAS", -4, pr(t, wt(80), .3), "#fff", 66) : "");
});
cue(wt(80), "pop", .6); cue(wt(79), "boing", .4);
// 7 — "quer ir em tal lugar? Vai nesse lugarzinho... Eu vou deixando"
scene(wt(82), wt(99), (t, lt) => {
  const k = ease(pr(t, wt(88), 3.0)), n = Math.sin(t * 14) > -.6;
  let s = BG("#171326", "#241d38", 1430) + presence(110, 170, .32, t) + R(560, 560, 440, 880, "#2f2547", 8, 9) + R(650, 850, 260, 590, "#0d0a18", 6, 8) + `<rect x="650" y="850" width="260" height="590" fill="#d23bbf" opacity="${.25 + .15 * Math.sin(t * 9)}"/>`;
  s += `<g style="filter:drop-shadow(0 0 22px #ff4fd0)" opacity="${n ? 1 : .35}">` + txt(780, 760, "LUGARZINHO", "blk", 66, "#ff8ae2") + P("M900 520 l60 60 l-60 60", "none", 16, `stroke="#ff8ae2"`) + `</g>`;
  const x = lerp(230, 740, k), z = lerp(.9, .62, k), y = lerp(1680, 1490, k);
  s += rope([[x - 40, y - 450 * z], [lerp(160, 420, k), 1700, 180, 900], [100, 500, 110, 220]], 12) + amarrado(t, x, y - Math.abs(Math.sin(t * 8)) * 12 * (k < 1 ? 1 : 0), z, { smile: 1, look: [8, 0], brow: .8, blink: blinkAt(t) });
  return s;
});
for (let k = 0; k < 8; k++) cue(wt(88) + k * .36, "flip", .3); cue(wt(82), "tick", .5);
// 8 — "é tipo aquele negócio, Deus vai dando corda" (carretel)
scene(wt(99), wt(107), (t, lt) => {
  const a = lt * 420, u = lt * 60;
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#dawn)"/>` + presence(300, 560, .85, t) + P("M-600 1500 Q400 1420 1680 1540 L1680 2400 L-600 2400 Z", "#9a8566");
  s += R(130, 700, 40, 420, "#8a5a3a", 10, 8) + R(430, 700, 40, 420, "#8a5a3a", 10, 8) + R(170, 790, 260, 240, "#d9b36a", 20, 9) + [0, 1, 2, 3, 4, 5].map(i => P(`M${190 + ((i * 44 + a * .4) % 240)} 792 L${175 + ((i * 44 + a * .4) % 240)} 1028`, "none", 5, `stroke="#8a6a2a"`)).join("") + G(`translate(490 910) rotate(${a})`, P("M0 0 L0 -90 L50 -90", "none", 26) + P("M0 0 L0 -90 L50 -90", "none", 12, `stroke="#cfd6dc"`));
  s += rope([[400, 1020], [420, 1420 + Math.sin(t * 3) * 20, 600, 1300], [760, 1180, 880, 1395]], 14) + amarrado(t, 920 + u * .3, 1540, .3, { grin: true, armPts: POSE.up, arm2: "up", blink: false });
  return s + (t >= wt(105) ? out(640, 420, "dando corda…", 140, GOLD, "em") : "");
});
for (let k = 0; k < 9; k++) cue(wt(99) + k * .22, "tick", .7); cue(wt(105), "pop", .5);
// 9 — "chega uma hora que Deus fala: agora, se eu continuar deixando, vai apodrecer, vou perder o galho"
scene(wt(107), wt(119), (t, lt) => {
  const st = t >= wt(114), tr = st ? Math.sin(t * 40) * 3 : 0;
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#8a9bab"/>` + cloud(800, 480, 1.1) + presence(130, 480, .7, t) + P("M-600 1080 L560 1080 L500 1300 L580 1600 L520 2400 L-600 2400 Z", "#7a5a3a", 9) + `<rect x="-600" y="1080" width="1150" height="40" fill="#8fb35f"/>`;
  s += st ? rope([[150, 540], [350, 760, 560, 1070 + tr], [640, 1130, 730, 1260 + tr]], 14) : rope([[150, 540], [240, 1040, 480, 1040], [600, 1040, 700, 1110]], 14);
  s += G(`rotate(${st ? 28 + tr : 10 + lt * 5} 760 1200)`, amarrado(t, 760, 1200 + 460 * .7 + (st ? 60 : 0), .7, { m: st ? .9 : 0, brow: 1.2, sweat: true, armPts: POSE.up, arm2: "up", look: [st ? -8 : 0, st ? -10 : 8], blink: false }));
  return s + (st ? sticker(620, 330, "AGORA CHEGA", -4, pr(t, wt(114), .2)) : "");
});
cue(wt(114) - .02, "thud", 1.1); cue(wt(114), "scratch", .9);
scene(wt(119), wt(136), (t, lt) => {
  const d = pr(t, wt(119), .8);
  let s = parreira(t, lerp(.3, .6, pr(t, wt(132), 1.5))) + `<rect width="1080" height="1920" fill="#2a2620" opacity="${.35 * d}"/>` + galho(230, 960, 1.6, t, { dry: d > .5 ? 1 : 0, sad: 1, rot: 14 * d, look: [0, 6], brow: 0, sweat: d < .5 });
  for (let i = 0; i < 4; i++) { const a = t * (3 + i * .4) + i * 1.7, x = 620 + Math.cos(a) * 280, y = 960 + Math.sin(a * 1.7) * 170; s += E(x, y, 11, 8, "#111", 0) + E(x - 8, y - 11, 11, 6, "#dfe9ef", 2) + E(x + 8, y - 11, 11, 6, "#dfe9ef", 2); }
  return s + (t >= wt(133) ? out(560, 430, "não quero perder.", 128, GOLD, "em") : "");
});
cue(wt(120), "scratch", .5); for (let k = 0; k < 5; k++) cue(wt(121) + k * .9, "cricket", .15); cue(wt(133), "chime", .4, 0, 880);
// 10 — "agora eu vou chegar perto e vou podar"
scene(wt(136), wt(145), (t, lt) => {
  const k = ease(pr(t, wt(138), 1.0)), c = wt(144), cut = t >= c, f = pr(t, c, .8);
  let s = parreira(t) + presence(lerp(1050, 800, k), lerp(150, 640, k), lerp(.4, 1, k), t) + galho(230, 1040, 1.45, t, { dry: cut ? 0 : 1, sad: cut ? 0 : .8, brow: 1, look: [10, -8], rot: 6, band: cut, blink: cut && f < .5 });
  s += G(`translate(${820 + f * 80} ${1080 + f * f * 900}) rotate(${10 + f * 160})`, P("M-60 0 Q40 -30 150 -10", "none", 44) + P("M-60 0 Q40 -30 150 -10", "none", 30, `stroke="#5a4c3f"`));
  return s + sciss(lerp(1250, 870, k), lerp(500, 960, k) - f * 160, .9, -165, cut ? 0 : .5 + .5 * Math.sin(t * 9)) + (cut ? flash(t, c) : "");
});
cue(wt(138), "choir", .5, 0, 1.6); cue(wt(144), "click", 2.6); cue(wt(144) + .02, "flip", .9);
// 11 — "Dói a poda, dói, mas Deus está pertinho de você"
scene(wt(145), CTA, (t, lt) => {
  const n = t >= wt(152), g = pr(t, wt(155), .5);
  let s = parreira(t) + presence(640, 860, n ? 1 : .5, t) + galho(230, 1080, 1.5, t, { band: true, sad: n ? 0 : .7, smile: n ? 1 : 0, blink: n ? Math.sin(t * 2) > .3 : blinkAt(t), look: n ? [3, -10] : [0, 0], fruit: g ? 1.2 * back(g) : 0, kind: "uva", brow: .7, arms: n ? "up" : null });
  if (g) s += leaf(560, 990, 1.5 * back(g), -60) + grapes(420, 1270, .95 * back(g));
  return s + (t >= wt(149) && !n ? sticker(560, 480, "DÓI", -6, pr(t, wt(149), .2), "#fff", 110) : n ? out(540, 420, "pertinho de você.", 128, GOLD, "em") : "");
});
cue(wt(149), "thud", .6); cue(wt(152), "chime", .5, 0, 1318); cue(wt(155), "pop", .7);
ctaScene(CTA, FIM, "PODA", "O que Deus está podando em você?");
endScene(FIM, DUR);
