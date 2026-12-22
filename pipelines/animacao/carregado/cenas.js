// Nº 7 "Eu já venho carregado" (Adoração) — voz do culto original, 1,15x, sem a conversa da mesa de vidro. Gente = celular com bateria.
const CTA = 47.35, FIM = 50.35, DUR = 53.6;
CFG = { title: [["Eu já", "blk"], ["venho", "blk"], ["carregado.", "em"]], titleEnd: wt(6) - .1, cta: CTA, emph: ["recarregar", "Jesus,", "Jesus", "demônio,", "demônio.", "carregado.", "carregado?", "capiroto,", "Espírito", "Santo.", "Santo,", "frito", "tesouro"], shakes: [wt(20)], capY: 1640, noCap: [] };
const nave = t => `<rect width="1080" height="1920" fill="#d9cdb8"/>` + [130, 540, 950].map((x, i) => P(`M${x - 90} 900 L${x - 90} 560 Q${x} 410 ${x + 90} 560 L${x + 90} 900 Z`, ["#a9cbe0", "#f2d58a", "#e0a8a0"][i], 9)).join("") + `<rect y="1330" width="1080" height="600" fill="#9b7653"/>` + P("M0 1330 L1080 1330", "none", 8);
const comBat = (x, y, s, p) => bateria(x, y - 560 * s, .8 * s, p);
const fio = (x0, y0, x1, y1) => P(`M${x0} ${y0} C${x0} ${y0 + 200} ${x1} ${y1 + 200} ${x1} ${y1}`, "none", 18) + P(`M${x0} ${y0} C${x0} ${y0 + 200} ${x1} ${y1 + 200} ${x1} ${y1}`, "none", 8, `stroke="#fff"`);
const tomada = (x, y) => R(x - 55, y - 55, 110, 110, "#fff", 18, 8) + C(x - 20, y, 9, INK, 0) + C(x + 20, y, 9, INK, 0);
const demo = (x, y, s, t, i = 0) => G(`translate(${x} ${y + Math.sin(t * 5 + i) * 12}) rotate(${Math.sin(t * 6 + i) * 10}) scale(${s})`, P("M60 60 Q140 80 130 10 L150 20 L132 -16 L108 10 L122 10", "none", 10) + P("M-62 -60 L-84 -124 L-26 -84 Z M62 -60 L84 -124 L26 -84 Z", "#f7e3c4", 7) + C(0, 0, 90, "#c0392b", 9) + E(-32, -14, 18, 22, "#ffe27a", 6) + E(32, -14, 18, 22, "#ffe27a", 6) + C(-28, -12, 7, INK, 0) + C(28, -12, 7, INK, 0) + P("M-64 -52 L-16 -34 M64 -52 L16 -34", "none", 10) + P("M-42 30 Q0 74 42 30 Q0 46 -42 30 Z", "#fff", 7));
const PV = [[190, "#5aa05a", "curly", "#8a5a3a", .08], [890, "#c9587a", "bun", "#d9a57e", .12]];
// 0 — capa: todo mundo na tomada, ele com 100%
scene(0, wt(6), (t, lt) => {
  let s = nave(t) + presence(540, 900, .7, t);
  PV.forEach(([x, c, h, sk, p], i) => { s += tomada(x + (i ? 80 : -80), 1130) + fio(x, 1500, x + (i ? 80 : -80), 1150) + person({ x, y: 1640, s: .76, shirt: c, hair: h, skin: sk, glasses: false, sad: 1, look: [0, 9], blink: blinkAt(t, i) }) + comBat(x, 1640, .76, p + pr(lt, .5, 2) * .1); });
  return s + eu(t, Object.assign({ x: 540, y: 1760, s: 1.1, brow: .4, armPts: POSE.down }, coverFace(t))) + comBat(540, 1760, 1.1, 1) + scrim(.5);
});
cue(wt(4), "pop", .4);
// 1 — "Eu já venho carregado de Jesus"
scene(wt(6), wt(12), (t, lt) => {
  const p = lerp(.2, 1, ease(pr(t, wt(7), 1.2)));
  return `<rect width="1080" height="1920" fill="url(#dawn)"/>` + presence(540, 880, p, t) + eu(t, { x: 540, y: 1720, s: 1.12, grin: p > .95, smile: 1, brow: .8, armPts: p > .95 ? POSE.up : POSE.down, arm2: p > .95 ? "up" : null }) + comBat(540, 1720, 1.12, p) + (t >= wt(11) ? out(540, 400, "de Jesus", 170) : "");
});
for (let i = 0; i < 6; i++) cue(wt(7) + i * .2, "tick", .6); cue(wt(11), "chime", .6, 0, 1318);
// 2 — "não é de demônio não, senão o Júlio já levanta ali e quer expulsar demônio"
scene(wt(12), wt(28), (t, lt) => {
  const j = wt(20), k = pr(t, j, .55), up = t >= j, y = up ? 1660 - Math.sin(k * 3.14) * 420 : 1690;
  let s = nave(t) + pew(1400) + eu(t, { x: 230, y: 1690, s: .84, look: [9, 0], brow: up ? 1.4 : .6, sweat: up, m: 0, armPts: up ? POSE.open : POSE.down, arm2: up ? "shrug" : null, blink: up ? false : blinkAt(t) }) + comBat(230, 1690, .84, 1);
  s += person({ x: up ? lerp(850, 760, k) : 850, y, s: .92, suit: "#33415c", hair: "slick", glasses: false, skin: "#c98f6a", look: up ? [-9, 0] : [0, 0], frown: up ? 1 : 0, brow: up ? .8 : 0, m: up ? .9 : 0, blink: !up && t % 2 > 1.2, sit: !up, armPts: up ? [[-230, -700], [-350, -760]] : POSE.lap, arm2: up ? "chest" : "lap" }) + (up ? G(`translate(${lerp(850, 760, k) + 60} ${y - 570}) scale(.9)`, item("bible", 0, 0)) : "");
  if (up && k >= 1) for (let i = 0; i < 5; i++) s += P(`M${420 - i * 4} ${960 + (i - 2) * 46} l-70 ${(i - 2) * 16}`, "none", 12, `stroke="${GOLD}"`);
  return s + (t >= wt(25) ? balloonText(640, 480, 720, 200, ["SAI DELE!"], pr(t, wt(25), .2), 124) : t < j ? sticker(540, 460, "NÃO É ESSE!", -4, pr(t, wt(15), .3), "#fff", 72) : "");
});
cue(wt(15), "pop", .5); cue(wt(20), "boing", 1); cue(wt(20) + .5, "thud", 1); cue(wt(25), "thud", .7);
// 3 — "outro termo que a gente usa: fulano de tal tá carregado. Você sentiu?"
scene(wt(28), wt(44), (t, lt) => {
  const f = ease(pr(t, wt(37), 1.4)), x = lerp(1250, 800, f), z = t >= wt(41);
  let s = nave(t) + mulher(t, { x: 190, y: 1690, s: .84, look: [9, 0], brow: 1, m: z ? 0 : talk(t), arm2: "open" }) + mulher(t, { x: 410, y: 1700, s: .8, shirt: "#5a7fa8", hair: "curly", skin: "#8a5a3a", look: z ? [9, 0] : [-8, 0], brow: 1.2, sad: z ? .7 : 0, armPts: POSE.chin });
  s += person({ x, y: 1690, s: .86, shirt: "#7a7a86", hair: "none", glasses: false, skin: "#e9b98f", sad: .9, look: [0, 8], blink: blinkAt(t) }) + G(`translate(${x} 680)`, cloud(0, 0, 1.35).replace(/#fff/g, "#5a5f68") + (Math.sin(t * 9) > .3 ? P("M10 50 L-40 140 L10 130 L-20 220 L60 110 L14 118 Z", "#ffe27a", 7) : "") + [0, 1, 2, 3, 4].map(i => P(`M${-120 + i * 60} ${70 + ((t * 300 + i * 60) % 140)} l-8 34`, "none", 8, `stroke="#7fb6e6"`)).join(""));
  return s + (z ? balloonText(320, 500, 560, 170, ["Tá carregado!"], pr(t, wt(41), .25), 76) : "") + (t >= wt(42) + .1 ? sticker(820, 420, "SENTIU?", 4, pr(t, wt(42) + .1, .25), "#fff", 64) : "");
});
cue(wt(37), "thud", .3); cue(wt(41), "pop", .7); cue(wt(42), "scratch", .3); cue(wt(39), "poof", .4);
// 4 — "a primeira coisa que vem na cabeça: carregado de quê?"
scene(wt(44), wt(59), (t, lt) => {
  const o = ease(pr(t, wt(49), .5)), q = t >= wt(55);
  let s = `<rect width="1080" height="1920" fill="#dfe6d8"/>` + mulher(t, { x: 540, y: 2080, s: 1.5, look: [0, -12], brow: 1, hair: "none", armPts: POSE.chin }) + G(`translate(${-210 * o} ${-130 * o}) rotate(${-24 * o} 420 660)`, P("M382 720 Q380 600 540 590 Q700 600 698 720 Z", "#3b2a22", 10) + C(540, 560, 62, "#3b2a22", 9));
  if (o > .6) s += q ? out(540, 520 + Math.sin(t * 5) * 14, "?", 330, GOLD) : [0, 1, 2].map(i => C(440 + i * 100, 480 - Math.abs(Math.sin(t * 5 + i)) * 50, 34, "#fff", 8)).join("");
  return s;
});
cue(wt(49), "pop", .8); cue(wt(55), "boing", .6);
// 5 — "De capiroto, de coisa ruim, de energia negativa" (o saco nas costas)
scene(wt(59), wt(67), (t, lt) => {
  const a = pr(t, wt(60), .3), b = pr(t, wt(62), .3), c = pr(t, wt(65), .3), w = Math.sin(t * 5) * 8;
  let s = BG("#4a4560", "#332f45") + G(`rotate(${w * .3} 640 1600)`, P("M470 1560 Q330 1100 480 860 Q640 700 830 850 Q1010 1050 900 1560 Z", "#8a7656", 11) + P("M480 870 Q650 960 830 860", "none", 9)) + person({ x: 300, y: 1690, s: .9, shirt: "#7a7a86", hair: "none", glasses: false, skin: "#e9b98f", sad: 1, sweat: true, look: [0, 9], armPts: POSE.down, arm2: "open" });
  if (a) s += demo(640, 700, 1.15 * back(a), t);
  if (b) s += G(`translate(870 860) rotate(${w}) scale(${back(b)})`, C(0, 0, 92, "#6b8a3a", 9) + txt(0, -4, "coisa", "blk", 46, "#fff") + txt(0, 44, "ruim", "blk", 46, "#fff"));
  if (c) s += G(`translate(470 520) rotate(${-w}) scale(${back(c) * 1.3})`, P("M20 -120 L-60 20 L0 10 L-30 130 L80 -20 L18 -12 Z", "#7a4fa8", 9)) + G(`translate(900 560) scale(${back(c)})`, P("M20 -120 L-60 20 L0 10 L-30 130 L80 -20 L18 -12 Z", "#7a4fa8", 9)) + sticker(560, 320, "ENERGIA NEGATIVA", -3, c, "#fff", 60);
  return s;
});
cue(wt(60), "pop", .7, 0, 300); cue(wt(62), "pop", .7, 0, 380); cue(wt(65), "scratch", .7); cue(wt(65), "pop", .7, 0, 460);
// 6 — "Por que não pode chegar em mim e falar: nossa, mano, você tá carregado?"
scene(wt(67), wt(82), (t, lt) => {
  const k = ease(pr(lt, 0, .7)), f = t >= wt(77);
  let s = park(t) + presence(740, 860, .75, t) + cara(t, { x: lerp(-200, 300, k), y: 1690, s: .9, look: [9, 0], brow: f ? 1.4 : .6, grin: f, m: f ? 0 : talk(t), armPts: POSE.down, arm2: f ? "show" : "open" }) + eu(t, { x: 750, y: 1690, s: .95, look: [-9, 0], smile: 1, brow: .5, m: 0, blink: blinkAt(t) }) + comBat(750, 1690, .95, 1);
  return s + (f ? balloonText(400, 440, 720, 230, ["Nossa, mano,", "cê tá carregado!"], pr(t, wt(77), .25), 80) : "");
});
cue(wt(77), "pop", .8);
// 7 — "Tô carregado de Jesus Cristo! Tô carregado do Espírito Santo, gente!" (passa dos 100%)
scene(wt(82), wt(99), (t, lt) => {
  const n = t < wt(85) ? 1 : t < wt(90) ? 2 : t < wt(95) ? 3 : 5, z = 1 + n * .04, r = n > 2 ? Math.sin(t * 42) * n : 0, am = t >= wt(98);
  let s = `<rect width="1080" height="1920" fill="${["", "#6d86b5", "#c98a5a", "#e8a94a", "", "#f2c14e"][n]}"/>` + presence(540, 900, .5 + n * .17, t) + presence(540, 900, .3 + n * .1, -t * 1.4);
  s += G(`translate(${r} 0)`, eu(t, { x: 540, y: 1720, s: 1.05 * z, grin: true, brow: 1.2, blink: false, m: 0, armPts: n > 1 ? POSE.up : POSE.show, arm2: n > 1 ? "up" : "show" }) + bateria(540, 1720 - 560 * 1.05 * z, 1.0, n, n > 2 ? "#e0b030" : "#5aa05a"));
  if (n > 2) for (let i = 0; i < 6; i++) { const a = i * 1.05 + Math.floor(t * 9) * .7; s += P(`M${540 + Math.cos(a) * 230} ${1120 + Math.sin(a) * 210} l${Math.cos(a) * 60 + 20} ${Math.sin(a) * 60} l-22 14 l${Math.cos(a) * 60} ${Math.sin(a) * 60}`, "none", 12, `stroke="#fff6c0"`); }
  return s + (am ? out(540, 380, "Amém?", 200) : out(540, 380, n * 100 + "%", 220, GOLD));
});
cue(wt(85), "chime", .5, 0, 1046); cue(wt(90), "chime", .5, 0, 1318); cue(wt(95), "chime", .6, 0, 1568); cue(wt(95), "choir", .6, 0, 2.2); cue(wt(98), "thud", .7);
// 8 — "sair daqui falando: o culto não foi lá essas coisas, não me carreguei direito, tô frito essa semana"
scene(wt(99), wt(127), (t, lt) => {
  const f = t >= wt(123) - .05;
  if (!f) {
    const k = pr(lt, 0, 5.2), low = Math.max(.03, .3 - k * .27);
    let s = churchOut(t, 12, 0) + person({ x: lerp(560, 480, k), y: 1700 - Math.abs(Math.sin(t * 4)) * 8, s: lerp(.72, .95, k), shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#c98f6a", sad: 1, look: [0, 9], m: talk(t) * .6, armPts: POSE.down, blink: blinkAt(t) }) + comBat(lerp(560, 480, k), 1700, lerp(.72, .95, k), low);
    return s + (t >= wt(119) ? balloonText(700, 640, 600, 180, ["Bateria fraca!"], pr(t, wt(119), .25), 72) : "");
  }
  let s = BG("#5a2f2a", "#3a201d", 1450) + G("translate(0 0)", chamaF(330, 1660, .55, t) + chamaF(540, 1680, .7, t + 1) + chamaF(740, 1660, .55, t + 2));
  s += R(840, 1390, 330, 50, "#2b2829", 20, 8) + person({ x: 540, y: 1400 - Math.abs(Math.sin(t * 9)) * 26, s: .82, sit: true, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#e08a5a", sad: 1, m: .8, sweat: true, blink: false, armPts: POSE.up, arm2: "up" }) + P("M200 1370 Q540 1430 880 1370 L820 1500 Q540 1560 260 1500 Z", "#3a3d44", 11);
  for (let i = 0; i < 6; i++) { const u = (t * 1.6 + i / 6) % 1; s += C(300 + i * 95, 1360 - u * 160, 9 + u * 10, "#ffe9a8", 4, `opacity="${1 - u}"`); }
  return s + sticker(540, 400, "TÔ FRITO", -5, pr(t, wt(123), .25), GOLD, 100);
});
const chamaF = (x, y, s, t) => { let c = ""; for (const [k, col] of [[1, "#ff7a2a"], [.6, "#ffcf55"]]) c += P(`M${-90 * k} 0 Q${-120 * k} ${-140 * k} ${-30 * k + Math.sin(t * 14) * 14} ${-280 * k} Q0 ${-180 * k} ${50 * k} ${-240 * k + Math.sin(t * 11) * 16} Q${130 * k} ${-110 * k} ${90 * k} 0 Z`, col, 8); return G(`translate(${x} ${y}) scale(${s})`, c); };
cue(wt(111), "gulp", .5); cue(wt(119), "pop", .6); cue(wt(119) + .1, "tick", 1); cue(wt(123) - .05, "poof", .8); for (let i = 0; i < 7; i++) cue(wt(123) + i * .16, "coin", .15); cue(wt(123), "boing", .5);
// 9 — "Não, carrega segunda, terça, quarta. Ele está com você."
scene(wt(127), wt(136), (t, lt) => {
  const T3 = [129, 130, 131].map(wt), n = T3.filter(x => t >= x).length, com = t >= wt(132);
  let s = BG("#f3e9d6", "#b98a56", 1400) + ["SEG", "TER", "QUA"].map((d, i) => { const on = t >= T3[i], x = 200 + i * 340; return G(`translate(${x} 470) scale(${on ? 1 + .12 * (1 - pr(t, T3[i], .3)) : 1})`, R(-145, -150, 290, 300, on ? GOLD : "#fff", 24, 9) + R(-145, -150, 290, 80, "#d23b2f", 24, 8) + txt(0, 50, d, "blk", 100, INK) + (on ? P("M-40 92 l26 26 l54 -62", "none", 18, `stroke="#2f7a3a"`) : "")) + (on ? fio(x, 620, 540, 1130) : ""); }).join("");
  s += presence(com ? 760 : 540, 960, com ? .8 : .25 * n, t) + person({ x: 540, y: 1700, s: 1.0, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#c98f6a", grin: n > 2, smile: n > 0 ? 1 : 0, sad: n ? 0 : .7, brow: .7, look: com ? [8, -4] : [0, -9], blink: blinkAt(t) }) + comBat(540, 1700, 1.0, [.05, .4, .7, 1][n]);
  return s;
});
cue(wt(127), "scratch", .7); [129, 130, 131].forEach((i, k) => cue(wt(i), "chime", .5, 0, [880, 1046, 1318][k])); cue(wt(132), "choir", .4, 0, 1.2);
// 10 — "O tesouro você vai encontrar durante o seu dia a dia" (baús no caminho)
scene(wt(136), CTA, (t, lt) => {
  const v = lt * 330, P3 = [["CASA", 760], ["ÔNIBUS", 1330], ["TRABALHO", 1900]], X = 330;
  let s = park(0) + G(`translate(${-v} 0)`, P3.map(([n, x], i) => { const ab = clamp((v + X + 130 - x) / 90, 0, 1); return G(`translate(${x} 720)`, i === 0 ? R(-150, -60, 300, 300, "#efe5d3", 6, 8) + P("M-180 -50 L0 -210 L180 -50 Z", "#a5473a", 9) + R(-40, 90, 80, 150, "#6b4a2f", 6, 6) : i === 1 ? R(-220, -40, 440, 250, "#e8b04a", 30, 9) + [-150, -30, 90].map(q => R(q, 0, 90, 90, "#a9cbe0", 10, 7)).join("") + C(-120, 210, 44, "#222", 8) + C(120, 210, 44, "#222", 8) : R(-150, -200, 300, 440, "#a9b8c9", 6, 9) + [0, 1, 2, 3, 4, 5].map(q => R(-110 + (q % 2) * 130, -160 + Math.floor(q / 2) * 120, 90, 70, "#ffe9a8", 4, 6)).join("")) + sticker(x, 420, n, i % 2 ? 4 : -4, 1, "#fff", 58) + bau(x, 1490, .8, ab); }).join(""));
  return s + person({ x: X, y: 1660 - Math.abs(Math.sin(t * 8)) * 18, s: .95, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#c98f6a", grin: true, brow: 1, look: [9, 4], armPts: armPose("down", "open", (Math.sin(t * 8) + 1) / 2), arm2: "open" }) + comBat(X, 1660, .95, 1);
});
[.95, 2.65].forEach((d, i) => { cue(wt(136) + d, "coin", .8); cue(wt(136) + d, "chime", .4, 0, 1046 + i * 270); });
ctaScene(CTA, FIM, "JESUS", "Do que você está carregado?");
endScene(FIM, DUR);
