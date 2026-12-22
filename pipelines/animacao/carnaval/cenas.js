// Nº 21 "Por que eu não fui evangelizar no Carnaval" (Adoração) — voz do culto original, 1,15x. O pé dele dança sozinho.
const CTA = 51.95, FIM = 54.95, DUR = 58.2;
CFG = { title: [["Evangelizar", "blk"], ["no", "blk"], ["Carnaval?", "em"]], titleEnd: wt(5) - .1, cta: CTA, emph: ["evangelizar", "carnaval.", "carnaval?", "carnaval,", "Jesus,", "pulando", "fraco.", "sérias.", "proteja,", "fortaleça,", "logo!", "responsabilidade"], shakes: [wt(64)], capY: 1640, noCap: [] };
const bloco = (t, k = 1) => { let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#4a2f6a"/>` + `<rect x="-600" y="1330" width="2280" height="1200" fill="#6a5a7a"/>` + P("M-600 1330 L1680 1330", "none", 8); for (let i = 0; i < 12; i++) { const x = -40 + i * 105; s += P(`M${x} ${360 + Math.abs(i - 5.5) * -12} l80 0 l-40 80 Z`, ["#F2C766", "#d23b2f", "#5aa05a", "#2b6bfb", "#ff8ae2"][i % 5], 6); } for (let i = 0; i < 7; i++) { const b = Math.abs(Math.sin(t * 8 + i)) * 70 * k; s += person({ x: 70 + i * 160, y: 1420 - b, s: .5, shirt: ["#F2C766", "#d23b2f", "#5aa05a", "#2b6bfb", "#ff8ae2", "#e88a3a", "#7fd0c9"][i], hair: ["curly", "bun", "none", "slick"][i % 4], glasses: false, skin: ["#8a5a3a", "#e9b98f", "#c98f6a"][i % 3], grin: true, armPts: POSE.up, arm2: "up", blink: false }); } return s + (k ? confete(t, 44) : ""); };
const pe = (x, y, s, t) => { const b = Math.max(0, Math.sin(t * 15)) * 26; return G(`translate(${x + 44 * s} ${y - 20 * s - b}) rotate(${-b * .7})`, E(0, 0, 58 * s, 28 * s, "#222")) + P(`M${x + 120 * s} ${y - 70 * s} q22 14 8 40 M${x + 152 * s} ${y - 92 * s} q34 24 14 66`, "none", 9, `stroke="${GOLD}"`); };
const medidor = (x, y, s, k, nome = "FORÇA") => G(`translate(${x} ${y}) scale(${s})`, R(-330, -80, 660, 160, "#2b2829", 30, 9) + `<text x="-300" y="-22" class="blk" font-size="48" fill="#fff">${nome}</text>` + R(-300, 0, 600, 50, "#4a4648", 25, 5) + R(-300, 0, Math.max(50, 600 * k), 50, k < .3 ? "#e0463a" : k < .7 ? "#f2b63a" : "#5aa05a", 25, 5));
const missao = (x, y, s) => G(`translate(${x} ${y}) scale(${s})`, R(-190, -190, 380, 190, "#a8703c", 10, 10) + P("M-190 -120 L190 -120", "none", 7) + txt(0, -45, "MISSÃO", "blk", 76, "#fff", `stroke="${INK}" stroke-width="9" paint-order="stroke"`));
const colete = (t, x, y, s, i, o = {}) => person(Object.assign({ x, y, s, shirt: "#5aa05a", hair: ["bun", "curly", "none"][i % 3], glasses: false, skin: ["#d9a57e", "#8a5a3a", "#e9b98f"][i % 3], blink: blinkAt(t, i) }, o)) + R(x - 75 * s, y - 640 * s, 150 * s, 50 * s, "#fff", 8, 5);
const coberto = (t, x, y, s, o = {}) => eu(t, Object.assign({ x, y, s, sit: true, sad: 1, blush: true, armPts: POSE.lap, arm2: "lap", blink: blinkAt(t) }, o)) + G(`translate(${x} ${y}) scale(${s})`, P("M-150 -420 Q-230 -200 -260 -20 L260 -20 Q230 -200 150 -420 Q70 -350 0 -350 Q-70 -350 -150 -420 Z", "#7f9fc9", 9) + P("M-190 -180 Q0 -120 190 -180 M-60 -340 L-80 -30 M70 -340 L90 -30", "none", 6) + P("M20 -500 L120 -550", "none", 20) + P("M20 -500 L120 -550", "none", 9, `stroke="#fff"`) + C(120, -550, 13, "#d23b2f", 5));
// 0 — capa: ele sério com a Bíblia no meio do bloco
scene(0, wt(5), (t, lt) => bloco(t) + eu(t, Object.assign({ x: 540, y: 1760, s: 1.12, brow: .3, armPts: POSE.chest, hold: "bible" }, coverFace(t))) + scrim(.6));
for (let i = 0; i < 5; i++) cue(.1 + i * .42, "thud", .5);
// 1 — "me chamaram para evangelizar, acho que foi no carnaval"
scene(wt(5), wt(12), (t, lt) => {
  let s = park(t) + eu(t, { x: 270, y: 1690, s: .92, look: [9, 0], brow: .9, armPts: POSE.down });
  s += [0, 1].map(i => colete(t, 640 + i * 230, 1690 + i * 20, .86, i, { grin: true, look: [-9, 0], armPts: i ? POSE.down : armPose("open", "wave", (Math.sin(t * 7) + 1) / 2), arm2: null })).join("");
  return s + balloonText(620, 560, 700, 210, ["Bora evangelizar", "no Carnaval?"], pr(lt, .1, .3), 72) + (t >= wt(11) ? confete(t, 22) : "");
});
cue(wt(5) + .1, "pop", .7); cue(wt(11), "coin", .5);
// 2 — "E eu não fui. Mas por que eu não fui?"
scene(wt(12), wt(22), (t, lt) => {
  const k = ease(pr(lt, 0, 1.3)), q = t >= wt(17);
  let s = rua2(t) + G(`translate(${lerp(640, 1500, k)} 1430)`, R(-300, -340, 600, 300, "#5aa05a", 40, 10) + R(-260, -300, 150, 120, "#a9cbe0", 14, 7) + R(-80, -300, 150, 120, "#a9cbe0", 14, 7) + R(100, -300, 160, 120, "#a9cbe0", 14, 7) + txt(0, -100, "EVANGELISMO", "blk", 58, "#fff") + C(-180, -30, 58, "#222", 9) + C(180, -30, 58, "#222", 9));
  s += eu(t, { x: 330, y: 1690, s: .92, look: q ? [0, 0] : [9, 0], sad: q ? 0 : .7, brow: q ? 1.2 : .2, m: 0, arm2: k < 1 ? "wave" : q ? "shrug" : null, armPts: q ? POSE.shrug : POSE.down });
  return s + (q ? qmark(720, 900, 2.0, 8) : t >= wt(14) ? sticker(620, 560, "NÃO FUI", -5, pr(t, wt(14), .25)) : "");
});
const rua2 = t => `<rect width="1080" height="1920" fill="url(#sky)"/>` + [0, 1, 2, 3, 4, 5].map(i => R(-40 + i * 200, 760 + (i % 3) * 70, 190, 600, ["#d8a98a", "#a9b8c9", "#c9bfa4"][i % 3], 4, 7) + R(20 + i * 200, 850 + (i % 3) * 70, 60, 80, "#ffe9a8", 4, 5)).join("") + `<rect y="1330" width="1080" height="600" fill="#8a8f96"/>` + P("M0 1330 L1080 1330", "none", 8);
cue(wt(12), "rocket", .35); cue(wt(14), "pop", .6); cue(wt(17), "boing", .5);
// 3 — "Porque era errado ir evangelizar no carnaval? Não."
scene(wt(22), wt(30), (t, lt) => {
  const n = t >= wt(29) - .05;
  return `<rect width="1080" height="1920" fill="${n ? "#cfe6c6" : "#ecd9d0"}"/>` + eu(t, { x: 540, y: 1720, s: .95, m: 0, brow: 1, look: [0, -10], armPts: POSE.up, arm2: "up" }) + G(`translate(540 520) rotate(${Math.sin(t * 3) * 2})`, R(-430, -170, 860, 320, "#fff", 26, 11) + txt(0, 60, "É ERRADO?", "blk", 140, INK)) + (n ? stamp(540, 1210, wt(29) - .05, t, "NÃO") : "");
});
cue(wt(24), "pop", .5); cue(wt(29) - .05, "thud", 1.1);
// 4 — "do jeito que eu estava na época" (o tambor toca longe e o pé começa sozinho)
scene(wt(30), wt(49), (t, lt) => {
  const d = t >= wt(35), p = t >= wt(42);
  let s = BG("#cfd6c4", "#a07a52") + R(640, 480, 340, 320, "#4a2f6a", 10, 10) + (d ? confete(t, 0) + [0, 1, 2, 3, 4, 5].map(i => R(670 + i * 48, 540 + ((t * 160 + i * 47) % 220), 18, 12, ["#F2C766", "#d23b2f", "#5aa05a"][i % 3], 3, 3)).join("") + notas(t, 830, 780, 4, "#d23b2f") : "") + P("M810 480 L810 800 M640 640 L980 640", "none", 9);
  s += eu(t, { x: 380, y: 1690, s: 1.0, m: 0, look: p ? [4, 11] : d ? [9, -6] : [0, 0], brow: p ? 1.3 : .5, sweat: p, armPts: POSE.chest, hold: "bible", arm2: p ? "open" : null, blink: p ? false : blinkAt(t) }) + (d ? pe(380, 1690, 1.0, t) : "");
  return s + (p ? balloonText(420, 440, 600, 170, ["Para, pé!"], pr(t, wt(42), .25), 96) : t >= wt(37) ? sticker(330, 420, "NAQUELA ÉPOCA", -4, pr(t, wt(37), .3), "#fff", 58) : "");
});
for (let k = 0; k < 11; k++) cue(wt(35) + k * .33, "thud", .3, .4); cue(wt(37), "pop", .4); cue(wt(42), "pop", .7);
// 5 — "eu vou lá pra falar de Jesus"
scene(wt(49), wt(56), (t, lt) => {
  const x = lerp(-150, 540, ease(pr(lt, 0, 1.6)));
  return bloco(t, .5) + eu(t, { x, y: 1720 - Math.abs(Math.sin(t * 7)) * 12, s: 1.05, m: talk(t), brow: .3, frown: .5, look: [0, 0], armPts: POSE.chest, hold: "bible", arm2: "point" }) + pe(x, 1720, 1.05, t) + (t >= wt(55) ? sticker(540, 520, "MISSÃO SÉRIA", -4, pr(t, wt(55) - .1, .25), "#fff", 78) : "");
});
for (let k = 0; k < 8; k++) cue(wt(49) + k * .3, "thud", .45); cue(wt(55) - .1, "pop", .6);
// 6 — "mas daqui a pouco eu vou estar lá pulando também" (vira folião)
scene(wt(56), wt(66), (t, lt) => {
  const g = t >= wt(64) - .1, j = Math.abs(Math.sin(t * 9)) * (g ? 210 : 40), a = g ? Math.sin(t * 9) * 9 : 0, S = 1.05, y = 1720 - j;
  let q = "";
  if (g) for (let i = 0; i < 9; i++) { const an = -160 + i * 17.5; q += G(`translate(0 -930) rotate(${an + 90})`, E(0, -240, 44, 150, ["#ff8ae2", "#F2C766", "#5aa05a", "#2b6bfb", "#d23b2f"][i % 5], 8) + P("M0 -120 L0 -350", "none", 5)); }
  let s = bloco(t, 1) + G(`translate(540 ${y}) rotate(${a}) scale(${S})`, q + eu(t, { x: 0, y: 0, s: 1, m: 0, grin: g, brow: g ? 1.3 : 1, blink: false, look: [0, 0], shirt: g ? "#ff8ae2" : SHIRT, armPts: POSE.up, arm2: "up" }) + (g ? P("M-100 -905 L-14 -905 L-20 -850 L-88 -850 Z M100 -905 L14 -905 L20 -850 L88 -850 Z M-14 -890 L14 -890", "#d23b2f", 8) + [0, 1, 2, 3, 4, 5, 6].map(i => C(-84 + i * 28, -650 + Math.sin(i / 6 * 3.14) * 90, 22, ["#F2C766", "#fff", "#2b6bfb"][i % 3], 5)).join("") + G("translate(-185 -1000)", item("bible", 0, 0)) : ""));
  return s + (g ? out(540, 230, "PULANDO!", 150, GOLD) : "") + confete(t + 3, g ? 50 : 10);
});
for (let k = 0; k < 7; k++) cue(wt(56) + k * .3, "thud", .6); cue(wt(64) - .1, "boing", 1); cue(wt(64) - .1, "poof", .7); [0, .15, .3, .45].forEach((d, i) => cue(wt(64) + d, "chime", .35, 0, [784, 988, 1175, 1568][i]));
// 7 — "Eu tô fraco. Eu sei que não vai dar certo eu ir lá."
scene(wt(66), wt(79), (t, lt) => {
  const x = t >= wt(72), w = Math.sin(t * 3) * 12;
  let s = `<rect width="1080" height="1920" fill="#c9d0d8"/>` + `<rect y="1400" width="1080" height="520" fill="#9aa3ae"/>` + P("M0 1400 L1080 1400", "none", 8) + eu(t, { x: 540, y: 1700, s: 1.0, sad: 1, look: [0, 9], m: 0, sweat: true, armPts: [[-190 + w, -520], [-120 - w, -370]], arm2Pts: [[-190 - w, -520], [-120 + w, -370]] });
  return s + medidor(540, 430, 1.25, .08 + Math.abs(Math.sin(t * 6)) * .03) + (x ? bigX(540, 1150, pr(t, wt(72), .2), 230) : "");
});
cue(wt(66), "scratch", .7); for (let i = 0; i < 4; i++) cue(wt(68) + i * .35, "tick", .9); cue(wt(72), "thud", .8);
// 8 — "frentes de evangelização e de trabalho muito sérias. Se você não está bem, é melhor não ir"
scene(wt(79), wt(103), (t, lt) => {
  const f = t >= wt(92);
  let s = park(t);
  if (!f) { s += [0, 1, 2].map(i => colete(t, 190 + i * 350, 1690, .9, i, { look: [0, 0], brow: .3, armPts: i === 1 ? POSE.chest : POSE.down, hold: i === 1 ? "bible" : i === 0 ? "basket" : null })).join("") + missao(860, 1720, .85); return s + (t >= wt(84) ? G(`translate(540 520) rotate(-2) scale(${back(pr(t, wt(84), .3))})`, R(-450, -90, 900, 180, "#2b2829", 90, 9) + txt(0, 30, "FRENTES DE TRABALHO", "blk", 66, GOLD)) : ""); }
  const n = t >= wt(98), k = ease(pr(t, wt(92), 1));
  s += colete(t, 820, 1690, .95, 0, { look: [-9, 0], brow: .8, arm: "point", armPts: n ? [[-220, -690], [-330, -770]] : POSE.down }) + coberto(t, lerp(-100, 300, k), 1600, .95, { sweat: true, look: [8, 0] });
  return s + (n ? G(`translate(560 640) scale(${back(pr(t, wt(98), .25))})`, P("M-62 -150 L62 -150 L150 -62 L150 62 L62 150 L-62 150 L-150 62 L-150 -62 Z", "#d23b2f", 12) + txt(0, -10, "MELHOR", "blk", 56, "#fff") + txt(0, 52, "NÃO", "blk", 70, "#fff")) : "");
});
cue(wt(84), "pop", .6); cue(wt(92), "cough", .6); cue(wt(92) + .7, "cough", .5); cue(wt(98), "thud", .8);
// 9 — "Porém, não deixa de ter a responsabilidade de fazer isso"
scene(wt(103), wt(115), (t, lt) => {
  const k = pr(t, wt(110), .35), y = lerp(-300, 1480, k * k);
  return BG("#e6dcc8", "#a07a52") + coberto(t, 270, 1600, .95, { look: [8, k < 1 ? -10 : 0], brow: 1.1 }) + missao(740, y, 1.3) + (k >= 1 ? sticker(745, 1150, "CONTINUA AQUI", 3, pr(t, wt(111) + .1, .3), GOLD, 50) : "");
});
cue(wt(110) + .33, "thud", 1.3); cue(wt(111) + .1, "pop", .5);
// 10 — "que você se proteja, se fortaleça" (escudo, Bíblia, a força sobe)
scene(wt(115), wt(122), (t, lt) => {
  const e = ease(pr(t, wt(119) - .1, .3)), k = lerp(.08, .85, ease(pr(t, wt(120), 1.1)));
  let s = `<rect width="1080" height="1920" fill="url(#dawn)"/>` + presence(540, 760, .3 + k * .7, t) + eu(t, { x: 540, y: 1700, s: 1.02, m: 0, look: [0, k > .4 ? 0 : 9], smile: k > .4 ? 1 : 0, sad: k > .4 ? 0 : .5, brow: .6, armPts: POSE.chest, hold: "bible", arm2: "open" });
  if (e) s += G(`translate(810 1180) scale(${back(e)})`, P("M-130 -160 Q0 -210 130 -160 L130 20 Q120 150 0 210 Q-120 150 -130 20 Z", "#2b6bfb", 12) + P("M0 -130 L0 150 M-70 -40 L70 -40", "none", 26, `stroke="${GOLD}"`));
  return s + medidor(540, 430, 1.25, k);
});
cue(wt(119) - .1, "thud", .6); for (let i = 0; i < 7; i++) cue(wt(120) + i * .15, "pop", .4, 0, 420 + i * 90);
// 11 — "a necessidade não deixa de existir porque você não está bem... tem alguém bem que está fazendo"
scene(wt(122), wt(145), (t, lt) => {
  const f = t >= wt(139);
  let s = park(t);
  if (!f) return s + missao(540, 1560, 1.0) + [90, 260, 820, 990].map((x, i) => person({ x, y: 1720, s: .62, shirt: ["#8a7a6a", "#7a6a8a", "#6a7a8a", "#8a6a6a"][i], hair: ["curly", "bun", "none", "slick"][i], glasses: false, skin: ["#8a5a3a", "#d9a57e", "#c98f6a", "#e9b98f"][i], sad: 1, look: [i < 2 ? 8 : -8, 0], armPts: i % 2 ? POSE.chest : POSE.open, blink: blinkAt(t, i) })).join("") + sticker(540, 600, "A NECESSIDADE FICA", -3, pr(t, wt(125), .3), "#fff", 62);
  const w = Math.sin(t * 6) * 10; return s + colete(t, 540, 1690 - Math.abs(w), 1.0, 0, { brow: .8, sweat: true, smile: 1, look: [0, -4], armPts: POSE.up, arm2: "up" }) + G(`translate(540 ${690 - Math.abs(w)}) rotate(${w * .3})`, missao(0, 0, 1.25));
});
cue(wt(125), "pop", .5); cue(wt(139), "flip", .8);
// 12 — "com um esforço grande, porque você não está lá ajudando, esperando você ficar bem"
scene(wt(145), wt(166), (t, lt) => {
  const o = t >= wt(156), w = Math.sin(t * 11) * 9;
  let s = park(t) + colete(t, 330, 1700, .92, 0, { sad: .8, brow: .3, sweat: true, m: .5, look: o ? [9, 0] : [0, -6], armPts: POSE.up, arm2: "up" }) + G(`translate(${330 + w} ${790 + Math.abs(w)}) rotate(${w * .7})`, missao(0, 0, 1.55)) + (o ? sofaC(800, 1640) + coberto(t, 800, 1560, .74, { look: [-9, -4], brow: 1.1, sweat: false }) : "");
  return s + (t >= wt(162) ? balloonText(660, 380, 560, 160, ["Fica bem, vai!"], pr(t, wt(162), .25), 70) : t < wt(156) && t >= wt(154) ? sticker(640, 440, "ESFORÇO GRANDE", 3, pr(t, wt(154), .25), "#fff", 58) : "");
});
const sofaC = (x, y) => R(x - 210, y - 300, 420, 290, "#7a4e6a", 40, 9) + R(x - 250, y - 170, 90, 190, "#8a5a78", 30, 8) + R(x + 160, y - 170, 90, 190, "#8a5a78", 30, 8);
for (let i = 0; i < 6; i++) cue(wt(145) + i * .4, "tick", .4); cue(wt(154), "pop", .5); cue(wt(162), "pop", .7);
// 13 — "Então fica bem logo!" (joga a coberta e corre para ajudar)
scene(wt(166), CTA, (t, lt) => {
  const k = ease(pr(lt, .05, .5)), c = pr(lt, 0, .8), h = Math.abs(Math.sin(t * 9)) * 14;
  let s = park(t) + presence(540, 620, k, t) + colete(t, 290, 1690 - h, .95, 0, { grin: true, brow: 1, look: [8, -4], armPts: POSE.up, arm2: "up" }) + eu(t, { x: lerp(1000, 780, k), y: 1690 - h, s: .98, m: 0, grin: true, brow: 1, look: [0, 0], armPts: POSE.up, arm2: "up", blink: false }) + G(`translate(535 ${740 - h})`, missao(0, 0, 1.55));
  if (c < 1) s += G(`translate(${800 + c * 420} ${1200 - c * 700}) rotate(${c * 220})`, P("M-160 -120 Q0 -170 170 -110 Q140 20 180 130 Q0 90 -170 140 Q-130 10 -160 -120 Z", "#7f9fc9", 10));
  return s + (lt > .45 ? confetti(t, wt(166) + .4) + sticker(540, 330, "FICA BEM LOGO!", -4, pr(lt, .45, .25), GOLD, 80) : "");
});
cue(wt(166), "flip", 1); cue(wt(166) + .45, "chime", .7, 0, 1568); cue(wt(166) + .45, "choir", .5, 0, 1.2);
ctaScene(CTA, FIM, "FORTE", "Você está forte para ir?");
endScene(FIM, DUR);
