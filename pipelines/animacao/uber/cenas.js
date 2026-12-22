// Nº 6 "Ser Uber não é adorar?" (Adoração) — voz do culto original, 1,15x. Fala irônica: o desenho mostra o exagero e fecha com a verdade.
const CTA = 37.6, FIM = 40.6, DUR = 43.9;
CFG = { title: [["Ser Uber", "blk"], ["não é", "blk"], ["adorar?", "em"]], titleEnd: wt(5) - .1, cta: CTA, emph: ["convertido", "Uber.", "Uber?", "sementinha", "Santo", "mosteiro.", "adorar.", "Adorar", "toca.", "ironia", "irônico,"], shakes: [], capY: 1640, noCap: [] };
const mot = (t, o) => { const s = o.s || 1; const p = person(Object.assign({ shirt: "#e8b04a", hair: "none", glasses: false, skin: "#c98f6a", pants: "#33415c", blink: blinkAt(t, .5) }, o)); return o.semBone ? p : p + G(`translate(${o.x} ${o.y}) scale(${o.flip ? -s : s} ${s})`, P("M-112 -900 Q-110 -1000 0 -1004 Q110 -1000 112 -900 Z", "#2b6bfb", 8) + P("M20 -908 Q130 -920 190 -890 Q120 -878 20 -886 Z", "#1f4fc0", 7)); };
const rua = (t, v = 0) => { let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>`; for (let i = 0; i < 9; i++) { const x = ((i * 230 - v * 300) % 2070 + 2070) % 2070 - 400, h = 380 + rnd(i) * 360; s += R(x, 1240 - h, 200, h, ["#d8a98a", "#a9b8c9", "#c9bfa4", "#b9a5c4"][i % 4], 4, 7) + [0, 1, 2].map(r => R(x + 34, 1280 - h + r * 100, 46, 56, "#ffe9a8", 4, 5) + R(x + 116, 1280 - h + r * 100, 46, 56, "#fff6d6", 4, 5)).join(""); } s += `<rect x="-600" y="1240" width="2280" height="1200" fill="#5a5f68"/>` + P("M-600 1240 L1680 1240", "none", 8); for (let i = 0; i < 8; i++) s += R(((i * 260 - v * 900) % 2080 + 2080) % 2080 - 400, 1500, 140, 22, "#fff", 4, 0); return s; };
const volante = (x, y, s, a) => G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, C(0, 0, 190, "none", 58) + C(0, 0, 190, "none", 40, `stroke="#3a3d44"`) + P("M-170 0 L170 0 M0 0 L0 170", "none", 48) + P("M-170 0 L170 0 M0 0 L0 170", "none", 32, `stroke="#3a3d44"`) + C(0, 0, 50, "#555a63", 8));
const broto = (x, y, s) => G(`translate(${x} ${y}) scale(${s})`, P("M0 0 Q-6 -40 0 -80", "none", 12, `stroke="#5aa05a"`) + leaf(0, -70, .9, -20) + G("scale(-1 1)", leaf(0, -60, .8, -20)));
function painel(t, o = {}) {   // de frente, pelo para-brisa
  let s = `<rect width="1080" height="1920" fill="#3a3d44"/>` + P("M60 560 Q540 440 1020 560 L1060 1330 L20 1330 Z", "#cfe3ee", 12) + (o.luz ? presence(820, 850, o.luz, t) : "");
  s += R(610, 820, 330, 520, "#8a5a78", 60, 8) + (o.pass ? person(Object.assign({ x: 780, y: 1650, s: .78, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#e9b98f", smile: 1, blink: blinkAt(t, 1.5) }, o.pass)) : "") + (o.broto ? broto(780, 1000 - 60, o.broto) : "");
  s += mot(t, Object.assign({ x: 330, y: 1720, s: .98 }, o.m || {})) + P("M-20 1290 Q540 1220 1100 1290 L1100 1930 L-20 1930 Z", "#2b2829", 10) + volante(330, 1400, 1.0, Math.sin(t * 2) * (o.gira ?? 8)) + C(150, 1395, 34, "#c98f6a", 7) + C(510, 1395, 34, "#c98f6a", 7);
  return s + R(690, 1370, 270, 170, "#111", 14, 8) + R(705, 1385, 240, 140, "#bfe0c4", 8, 0) + P("M730 1500 L790 1440 L850 1470 L920 1405", "none", 12, `stroke="#2b6bfb"`) + P("M60 560 Q540 440 1020 560", "none", 26);
}
// 0 — capa: o motorista de frente, sério
scene(0, wt(5), (t, lt) => painel(t, { luz: .7, m: Object.assign({ brow: .4 }, coverFace(t)) }) + scrim(.55));
// 1 — "não é à toa que Deus te deixou lá onde você está" (o alfinete do mapa cai em cima dele)
scene(wt(5), wt(17), (t, lt) => {
  const k = pr(t, wt(9), .45), y = lerp(-300, 940, k * k), b = k >= 1 ? Math.abs(Math.sin((t - wt(9)) * 9)) * 40 * Math.exp(-(t - wt(9) - .45) * 4) : 0;
  let s = `<rect width="1080" height="1920" fill="#dfe8d6"/>` + [[0, 500, 1080, 760], [0, 1500, 1080, 1180], [260, 0, 420, 1920], [860, 0, 700, 1920]].map(r => P(`M${r[0]} ${r[1]} L${r[2]} ${r[3]}`, "none", 74, `stroke="#fff"`)).join("") + R(480, 180, 220, 200, "#b9d8a4", 10, 5) + R(60, 820, 200, 240, "#c9bfa4", 10, 5) + R(830, 900, 200, 180, "#a9cbe0", 40, 5) + presence(540, -40, 1, t);
  return s + E(540, 1330, 180, 40, "#000", 0, `opacity=".18"`) + carro(540, 1330, .8, t) + G(`translate(540 ${y - b})`, P("M0 110 C-130 -40 -150 -80 -150 -150 A150 150 0 1 1 150 -150 C150 -80 130 -40 0 110 Z", "#d23b2f", 10) + C(0, -150, 78, "#fff", 8) + txt(0, -118, "✝", "blk", 96, "#b9842c")) + (t >= wt(14) ? sticker(540, 1530, "BEM AÍ", -4, pr(t, wt(14), .3)) : "");
});
cue(wt(9) + .42, "thud", 1); cue(wt(14), "pop", .6);
// 2 — "não sei qual é o lugar que você está hoje... às vezes você é Uber" (roleta de profissões)
scene(wt(17), wt(35), (t, lt) => {
  const st = t >= wt(34), P4 = [["PADEIRO", "#f3e3cf"], ["PROFESSORA", "#d9e8d2"], ["ENFERMEIRO", "#d6eef2"], ["MOTORISTA", "#ffe9b8"]], i = st ? 3 : Math.floor(lt * 5) % 4;
  let s = `<rect width="1080" height="1920" fill="#2b2829"/>` + R(110, 300, 860, 1230, P4[i][1], 40, 12, `stroke="${GOLD}"`), q = "";
  const o = { x: 540, y: 1690, s: .98, look: [0, 0], smile: st ? 1 : 0, brow: .5 };
  if (i === 0) q = person(Object.assign({ shirt: "#fff", hair: "none", glasses: false, skin: "#e9b98f" }, o)) + P("M440 780 Q400 640 480 640 Q540 580 600 640 Q680 640 640 780 Z", "#fff", 8);
  if (i === 1) q = mulher(t, o) + R(760, 640, 160, 220, "#2f4a3c", 6, 8) + txt(840, 780, "A+", "bold", 70, "#fff");
  if (i === 2) q = person(Object.assign({ shirt: "#8fd0c9", hair: "curly", glasses: false, skin: "#8a5a3a" }, o)) + P("M470 990 Q540 1150 610 990", "none", 12, `stroke="#33415c"`) + C(540, 1080, 20, "#cfd6dc", 6);
  if (i === 3) q = mot(t, o) + (st ? volante(540, 1250, .6, Math.sin(t * 4) * 20) : "");
  return s + `<clipPath id="rl"><rect x="116" y="306" width="848" height="1218" rx="36"/></clipPath><g clip-path="url(#rl)">${q}</g>` + R(230, 400, 620, 120, "#fff", 60, 8) + txt(540, 485, P4[i][0], "blk", 76, INK) + (st ? confetti(t, wt(34)) : "");
});
for (let i = 0; i < 14; i++) cue(wt(17) + i * .2, "tick", .7); cue(wt(34), "chime", .6, 0, 1318); cue(wt(34), "coin", .7);
// 3 — "Quantas pessoas você carrega num dia, Uber?" (a fila não acaba)
scene(wt(35), wt(42), (t, lt) => {
  const n = Math.min(23, 1 + Math.floor(lt * 9));
  let s = rua(t, 0);
  for (let i = 0; i < 9; i++) { const x = 1250 + i * 170 - lt * 520; if (x < 600 || x > 1250) continue; s += person({ x, y: 1330, s: .5, shirt: ["#d23b2f", "#5aa05a", "#7a4fa8", "#2b6bfb", "#c9587a"][i % 5], hair: ["curly", "bun", "none", "slick"][i % 4], glasses: false, skin: ["#e9b98f", "#8a5a3a", "#c98f6a"][i % 3], look: [-9, 0], smile: 1 }); }
  s += carro(400, 1500 + Math.abs(Math.sin(lt * 14)) * 10, 1.15, t);
  return s + G("translate(540 520)", R(-300, -150, 600, 300, "#111", 30, 10, `stroke="${GOLD}"`) + txt(0, -70, "PASSAGEIROS HOJE", "bold", 44, "#fff") + txt(0, 100, String(n), "blk", 190, GOLD));
});
for (let i = 0; i < 12; i++) cue(wt(35) + i * .2, "pop", .4, 0, 500 + i * 45);
// 4 — "poderia deixar uma sementinha do Espírito Santo entre o ponto A e o ponto B"
scene(wt(42), wt(65), (t, lt) => {
  const sm = pr(t, wt(47), .5), k = ease(pr(t, wt(51), 2.2)), g = pr(t, wt(62), .6);
  if (t < wt(51)) return painel(t, { luz: .5 + sm * .4, pass: { look: [-6, 0], brow: .6 }, m: { look: [9, 0], smile: 1, m: talk(t) } }) + (sm ? G(`translate(${lerp(400, 780, sm)} ${lerp(1000, 1180, sm) - Math.sin(sm * 3.14) * 200})`, `<circle r="90" fill="url(#glow)"/>` + E(0, 0, 24, 34, "#8a5a2a", 7)) : "");
  const px = u => 160 + u * 760, py = u => 1180 + Math.sin(u * 6.28) * 130;
  let d = "M160 1180", s = `<rect width="1080" height="1920" fill="#dfe8d6"/>` + R(420, 330, 260, 240, "#b9d8a4", 14, 5) + R(90, 1500, 300, 160, "#a9cbe0", 40, 5) + R(720, 1480, 260, 200, "#c9bfa4", 14, 5); for (let i = 1; i <= 30; i++) d += ` L${px(i / 30)} ${py(i / 30)}`;
  s += P(d, "none", 46) + P(d, "none", 30, `stroke="#2b6bfb"`) + C(160, 1180, 66, "#5aa05a", 9) + txt(160, 1208, "A", "blk", 80, "#fff") + C(920, 1180, 66, "#d23b2f", 9) + txt(920, 1208, "B", "blk", 80, "#fff");
  for (let i = 1; i < 6; i++) if (k > i / 6) s += broto(px(i / 6), py(i / 6) - 14, .8 * back(clamp((k - i / 6) * 8, 0, 1)));
  if (!g) s += carro(px(k), py(k) + 6, .42, t, { anda: k < 1 && k > 0 });
  else s += carro(px(1) - 330 * g, 1430, .5, t, { flip: 0 }) + person({ x: 700, y: 1090, s: .55, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#e9b98f", grin: true, brow: 1, armPts: POSE.up, arm2: "up" }) + presence(700, 760, .3, t) + broto(700, 560, 1.7 * back(g));
  return s;
});
cue(wt(47), "chime", .5, 0, 1318); for (let i = 1; i < 6; i++) cue(wt(51) + i * .36, "pop", .5, 0, 500 + i * 90); cue(wt(62), "chime", .5, 0, 1568);
// 5 — "Não, agora Deus me separou. Vou largar de ser Uber e vou para um mosteiro"
scene(wt(65), wt(81), (t, lt) => {
  const L = t >= wt(72), k = ease(pr(t, wt(76), 1.9));
  if (!L) return painel(t, { gira: 0, pass: { look: [-9, 0], brow: 1.2, smile: 0 }, m: { look: [0, -12], brow: 1.2, blink: false, m: talk(t) } }) + presence(330, 330, .6, t) + (t >= wt(69) ? sticker(540, 430, "SEPARADO!", -5, pr(t, wt(69), .3)) : "");
  let s = `<rect width="1080" height="1920" fill="url(#dawn)"/>` + P("M300 1200 Q700 560 1200 760 L1200 1950 L300 1950 Z", "#7a8a5a", 9) + R(720, 480, 260, 320, "#d8cbb0", 4, 8) + P("M700 490 L850 340 L1000 490 Z", "#8a5a3a", 8) + R(815, 640, 70, 160, "#5a3a22", 34, 7) + R(842, 250, 16, 90, INK, 0, 0) + R(818, 275, 64, 16, INK, 0, 0) + P("M-20 1480 L1100 1480 L1100 1950 L-20 1950 Z", "#5a5f68", 8);
  s += carro(330, 1470, .85, t) + [0, 1, 2].map(i => person({ x: 110 + i * 190, y: 1690, s: .5, shirt: ["#5aa05a", "#c9587a", "#2b6bfb"][i], hair: ["curly", "bun", "slick"][i], glasses: false, look: [9, -6], brow: 1.2, armPts: POSE.up, arm2: i === 1 ? "shrug" : null, m: .5, skin: "#e9b98f" })).join("");
  const x = lerp(560, 850, k), y = lerp(1430, 860, k), z = lerp(.62, .28, k);
  s += mot(t, { x, y: y - Math.abs(Math.sin(t * 9)) * 10, s: z, look: [6, -10], smile: 1, armPts: POSE.up, blink: false }) + R(x + 90 * z, y - 420 * z, 150 * z, 190 * z, "#a8703c", 6, 6);
  return s + (k < .3 && t >= wt(75) ? balloonText(290, 1010, 440, 150, ["E a corrida?"], pr(t, wt(75), .25), 58) : "");
});
cue(wt(69), "choir", .5, 0, 1.2); cue(wt(72), "flip", .9); cue(wt(75), "pop", .7); for (let i = 0; i < 7; i++) cue(wt(76) + i * .27, "tick", .4);
// 6 — "Ficar lá agora cantando pro Pai" (e o celular tocando)
scene(wt(81), wt(90), (t, lt) => {
  const r = Math.sin(t * 40) * 6;
  let s = BG("#cbbfa6", "#8a7656") + [120, 540, 960].map(x => P(`M${x - 110} 1100 L${x - 110} 640 Q${x} 460 ${x + 110} 640 L${x + 110} 1100 Z`, "#ffe9b8", 9) + P(`M${x} 540 L${x} 1100`, "none", 7)).join("");
  s += person({ x: 540, y: 1680, s: 1.0, robe: "#6b4a2f", hair: "none", glasses: false, skin: "#c98f6a", m: .5 + .4 * Math.sin(t * 7), blink: true, brow: 1, armPts: POSE.chest, arm2: "chest" }) + P("M425 1190 L655 1190", "none", 18, `stroke="#e6d5ac"`) + notas(t, 540, 760, 6, "#b9842c");
  return s + G(`translate(${880 + r} 1420) rotate(${12 + r})`, R(-90, -170, 180, 330, "#1f2430", 24, 9) + R(-74, -148, 148, 286, "#fff", 12, 0) + txt(0, -80, "5 corridas", "bold", 28, INK) + txt(0, -40, "esperando", "bold", 28, INK) + C(0, 60, 42, "#d23b2f", 6) + txt(0, 78, "5", "blk", 52, "#fff")) + P(`M${770 + r} 1290 l-40 -30 M${760 + r} 1400 l-50 0 M${990 + r} 1270 l40 -30`, "none", 9);
});
cue(wt(81), "choir", .7, 0, 3); for (let i = 0; i < 6; i++) cue(wt(84) + i * .3, "click", .9);
// 7 — "Porque ser Uber não é adorar."
scene(wt(90), wt(96), (t, lt) => rua(t, 0) + carro(540, 1480, 1.35, t) + (t >= wt(93) ? bigX(540, 1290, pr(t, wt(93), .2), 260) : "") + out(540, 420, "ser Uber", 130) + out(540, 580, "não é adorar", 110, "#ff6a5a") + G("translate(860 720) rotate(12)", R(-130, -50, 260, 90, "#fff", 20, 7) + txt(0, 14, "será?", "bold", 54, "#888")));
cue(wt(93), "scratch", .8); cue(wt(95), "boing", .5);
// 8 — "Adorar é tocar igual o Victor toca" (o motorista tenta tocar o volante)
scene(wt(96), wt(103), (t, lt) => {
  const h = Math.sin(t * 16) * 8;
  let s = `<rect width="1080" height="1920" fill="#1a1526"/>` + [[180, "#d23b2f"], [540, "#F2C766"], [900, "#2b6bfb"]].map(([x, c], i) => G(`translate(${x} -40) rotate(${Math.sin(t * 2 + i) * 14})`, `<path d="M-30 0 L30 0 L220 1700 L-220 1700 Z" fill="${c}" opacity=".22"/>`)).join("") + `<rect y="1480" width="1080" height="440" fill="#3a2d4a"/>` + P("M0 1480 L1080 1480", "none", 9);
  s += person({ x: 330, y: 1640 + h, s: .95, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#e9b98f", blink: true, grin: true, armPts: [[-180, -560], [-40, -500 + h * 2]], arm2: "show" }) + violao(345, 1130 + h, 1.45, 58) + notas(t, 330, 640, 5);
  return s + mot(t, { x: 800, y: 1660, s: .82, look: [-9, 0], brow: 1, sad: .5, smile: 0, armPts: [[-170, -560], [-60, -470]], arm2: "open", sweat: true }) + volante(800, 1260, .55, h * 3) + txt(935, 1100, "?", "blk", 150, GOLD, `stroke="${INK}" stroke-width="12" paint-order="stroke"`);
});
[0, .35, .7, 1.05, 1.4, 1.75].forEach((d, i) => cue(wt(96) + d, "chime", .3, -.3, [523, 659, 784, 659, 880, 784][i])); cue(wt(101), "boing", .5, .4);
// 9 — "É sério que você pensa assim? Não, né?" (o narrador aparece)
scene(wt(103), wt(111), (t, lt) => cam(540, 760, 1.9 + lt * .06, BG("#d9cdb8", "#a87a50") + eu(t, { x: 540, y: 1480, s: .95, m: mouthAt(t), brow: 1.3, smirk: 1.5, look: [0, 0], arm: "shrug", armPts: POSE.shrug, arm2: "shrug", wink: t >= wt(109) })));
cue(wt(103), "scratch", .5); cue(wt(109), "pop", .4);
// 10 — "Tô brincando aqui, tô sendo irônico" (placa de ironia)
scene(wt(111), wt(125), (t, lt) => {
  const on = Math.sin(t * 12) > -.4;
  return BG("#2b2440", "#1d182e") + eu(t, { x: 540, y: 1690, s: .92, m: mouthAt(t), grin: false, smirk: 1.5, brow: 1, look: [0, 0], armPts: POSE.up, arm2: "up" }) + `<g style="filter:drop-shadow(0 0 ${on ? 26 : 6}px #ff4fd0)" opacity="${on ? 1 : .55}">` + R(130, 420, 820, 270, "#1a1428", 30, 14, `stroke="#ff8ae2"`) + txt(540, 610, "IRONIA", "blk", 180, "#ff8ae2") + `</g>` + setaR(210, 850, 1.1, -55, "#ff8ae2") + setaR(870, 850, 1.1, -125, "#ff8ae2");
});
for (let i = 0; i < 5; i++) cue(wt(111) + i * .45, "click", .8); cue(wt(121), "boing", .5);
// 11 — "sentindo a ironia na frase, né?" → a verdade: dirigindo também se adora
scene(wt(125), CTA, (t, lt) => painel(t, { luz: 1, pass: { look: [-5, 0], grin: true, brow: .8 }, broto: 1.3, m: { grin: true, look: [0, 0], brow: .6 } }) + notas(t, 540, 900, 6, "#b9842c") + sticker(540, 400, "ISSO TAMBÉM É ADORAR", -3, pr(lt, .5, .35), GOLD, 60));
cue(wt(125) + .5, "pop", .6); cue(wt(125) + .55, "choir", .5, 0, 2); cue(wt(125) + .6, "chime", .5, 0, 1568);
ctaScene(CTA, FIM, "AQUI", "Onde Deus te colocou?");
endScene(FIM, DUR);
