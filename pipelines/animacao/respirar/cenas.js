// Nº 11 "Quanto tempo você fica sem orar?" (Videira) — voz do próprio Short. Três corajosos prendem o fôlego.
const CTA = 69.1, FIM = 72.1, DUR = 75.4;
CFG = { title: [["Quanto tempo", "blk"], ["você fica", "blk"], ["sem orar?", "em"]], titleEnd: wt(7) - .1, cta: CTA, emph: ["respirar", "orar", "36.", "respiração.", "respira.", "dormindo.", "pum.", "horrível.", "gostoso.", "boa,", "ruim,", "ruim."], shakes: [wt(135) + .1], capY: 1640, noCap: [[wt(56) - .06, wt(61) - .06]] };
const TR = [["#2b6bfb", "curly", "#c98f6a"], ["#d23b2f", "none", "#e9b98f"], ["#e8b04a", "bun", "#e9b98f"]];
const auditorio = () => BG("#d9cdb8", "#8a6a4a");
const trio = (t, roxo, ch, o = {}) => TR.map(([c, h, sk], i) => person(Object.assign({ x: 210 + i * 330, y: 1640 + (i === 1 ? 50 : 0), s: .82, shirt: c, hair: h, skin: mix(sk, "#7a4fa8", roxo * (1 - i * .08)), glasses: false, puff: ch, blink: blinkAt(t, i), brow: roxo, sweat: roxo > .45, look: [0, 0] }, o, o.each ? o.each(i) : {}))).join("");
// 0 — capa: o do meio com a bochecha cheia, roxo, olhando para a câmera
scene(0, wt(7), (t, lt) => auditorio() + trio(t, .55, 0, { blink: t > .45 && blinkAt(t), each: i => ({ x: [150, 540, 930][i], s: i === 1 ? 1.08 : .74, y: i === 1 ? 1790 : 1600, puff: i === 1 ? 1 : .6, sweat: i === 1 }) }) + scrim(.5));
cue(wt(5), "boing", .4);
// 1 — "Pensa aí. Vamos fazer um teste aqui. Vamos lá!"
scene(wt(7), wt(16), (t, lt) => auditorio() + trio(t, 0, 0, { smile: 1, each: i => ({ armPts: i === 0 ? POSE.chin : POSE.down, look: t < wt(9) ? [0, -10] : [0, 0] }) }) + clock(540, 430, 150, 0, 0) + R(515, 245, 50, 40, "#d23b2f", 8, 7) + (t >= wt(12) ? sticker(540, 710, "TESTE", -4, pr(t, wt(12), .3)) : ""));
cue(wt(12), "pop", .7);
// 2 — "Um, dois, três... Está aguentando ainda? 36. Tá bem?" (vão ficando roxos)
scene(wt(16), wt(28), (t, lt) => {
  const n = t < wt(17) ? "1" : t < wt(18) ? "2" : t < wt(19) ? "3" : t < wt(20) ? "1" : t < wt(21) ? "2" : t < wt(25) ? "3" : "36", big = n === "36", k = clamp(lt / 10, 0, 1), tr = k > .5 ? Math.sin(t * 40) * 5 * k : 0;
  let s = auditorio() + trio(t, k, .3 + k * .7, { each: i => ({ x: 210 + i * 330 + tr * (i % 2 ? -1 : 1), blink: k > .75 && i === 0, armPts: k > .6 ? POSE.up : POSE.down, arm2: k > .6 && i !== 2 ? "chest" : null }) });
  return s + out(540, big ? 700 : 660, n, big ? 330 : 280, big ? "#ff6a5a" : "#fff");
});
[16, 17, 18, 19, 20, 21].forEach(i => cue(wt(i), "tick", 1)); cue(wt(25), "coin", .8); cue(wt(25), "boing", .5);
// 3 — "Que número que eu parei mesmo? Vou ter que começar tudo de novo."
scene(wt(28), wt(45), (t, lt) => {
  const z = t >= wt(39), n = z ? (t < wt(42) ? "0" : t < wt(43) ? "1" : "2") : "?", tr = Math.sin(t * 45) * 9;
  return auditorio() + trio(t, 1, 1, { each: i => ({ x: 210 + i * 330 + tr * (i % 2 ? -1 : 1), look: z ? [0, -8] : [0, 0], sad: z ? 1 : 0, armPts: z ? POSE.up : POSE.chest, arm2: z ? "up" : "chest", blink: false }) }) + out(540, 640, n, 320, z ? "#ff6a5a" : GOLD) + (z && t < wt(42) ? sticker(540, 790, "DE NOVO", -5, pr(t, wt(39), .25)) : "");
});
cue(wt(29), "boing", .5); cue(wt(39), "scratch", 1); cue(wt(42), "tick", 1); cue(wt(43), "tick", 1);
// 4 — "Tá bom, tá bom. Uma salva de palmas" (um sai voando igual bexiga)
scene(wt(45), wt(63), (t, lt) => {
  const a = lt * 5, fx = 540 + Math.sin(a) * 340, fy = 850 + Math.cos(a * 1.3) * 330, done = t >= wt(61);
  let s = auditorio();
  if (!done && lt < 4.4) { for (let i = 0; i < 6; i++) s += C(540 + Math.sin(a - i * .16 - .2) * 340, 850 + Math.cos((a - i * .16 - .2) * 1.3) * 330, 34 - i * 4, "#fff", 5, `opacity="${.9 - i * .13}"`); }
  s += [0, 2].map(i => person({ x: 210 + i * 330, y: 1640, s: .82, shirt: TR[i][0], hair: TR[i][1], skin: mix(TR[i][2], "#7a4fa8", clamp(.9 - lt * .5, 0, 1)), glasses: false, m: lt < 2.4 ? .9 : 0, smile: 1, look: done ? [0, 0] : [clamp((fx - 210 - i * 330) / 40, -9, 9), -8], armPts: POSE.chest, arm2: "chest", blink: blinkAt(t, i) })).join("");
  if (!done) s += G(`translate(${fx} ${fy}) rotate(${lt * 260}) translate(0 280)`, person({ x: 0, y: 0, s: .56, shirt: TR[1][0], hair: TR[1][1], skin: mix(TR[1][2], "#7a4fa8", .5), glasses: false, m: .9, brow: 1, blink: false, armPts: POSE.up, arm2: "up" }));
  else s += person({ x: 540, y: 1690, s: .82, shirt: TR[1][0], hair: TR[1][1], skin: TR[1][2], glasses: false, grin: true, armPts: POSE.up, arm2: "up", blink: blinkAt(t) }) + confetti(t, wt(61));
  return s + (done ? sticker(540, 430, "PARABÉNS!", -4, pr(t, wt(61), .3)) : "");
});
cue(wt(45), "poof", .9); cue(wt(45) + .1, "rocket", .5); cue(wt(61) - .1, "thud", .9); for (let k = 0; k < 12; k++) cue(wt(50) + k * .13, "flip", .45); cue(wt(61), "chime", .5, 0, 1318);
// 5 — "vocês aguentam ficar sem orar mais tempo"
scene(wt(63), wt(81), (t, lt) => {
  const d = Math.floor(clamp((t - wt(70)) / 3.6, 0, 1) * 97), k = ease(pr(t, wt(70) - .2, .5));
  let s = `<rect width="1080" height="1920" fill="#e6eef2"/>` + `<rect x="0" y="${960}" width="1080" height="960" fill="#2f2b3a"/>` + P("M0 960 L1080 960", "none", 12);
  s += txt(330, 270, "SEM RESPIRAR", "blk", 72, INK) + txt(330, 520, "36 s", "blk", 210, "#d23b2f") + person({ x: 860, y: 1110, s: .82, shirt: TR[1][0], hair: "none", skin: "#9a6fb8", glasses: false, puff: 1, sweat: true, brow: 1, blink: false }) + `<rect x="0" y="960" width="1080" height="960" fill="#2f2b3a"/>` + P("M0 960 L1080 960", "none", 12);
  s += `<g opacity="${k}">` + txt(330, 1100, "SEM ORAR", "blk", 72, "#fff") + txt(330, 1350, d + (d === 1 ? " dia" : " dias"), "blk", 170, GOLD) + G("translate(810 1330) scale(2.1)", item("bible", 0, 0));
  for (let i = 0; i < 6; i++) s += P(`M${640 + i * 14} 1010 Q${760 + i * 10} ${1070 + i * 50} ${1080} ${1040 + i * 70}`, "none", 3, `stroke="#cfc9dc" opacity=".8"`);
  s += P(`M900 960 L900 ${1110 + Math.sin(t * 2) * 30}`, "none", 3, `stroke="#cfc9dc"`) + G(`translate(900 ${1130 + Math.sin(t * 2) * 30})`, C(0, 0, 24, "#111", 4, `stroke="#cfc9dc"`) + P("M-20 0 l-26 -14 M-20 8 l-26 14 M20 0 l26 -14 M20 8 l26 14", "none", 5, `stroke="#cfc9dc"`)) + `</g>`;
  return s;
});
cue(wt(64), "pop", .5); for (let k = 0; k < 14; k++) cue(wt(70) + k * .25, "tick", .5); cue(wt(80), "cricket", .6);
// 6 — "Oração é igual à respiração" (inspira/expira luz)
scene(wt(81), wt(86), (t, lt) => {
  const br = (Math.sin(lt * 2.4 - 1.2) + 1) / 2;
  let s = BG("#23283a", "#1a1e2c", 1500) + presence(540, 1060, .55 + br * .4, t) + mulher(t, { x: 540, y: 1700, s: 1.0 + br * .02, blink: true, smile: 1, armPts: POSE.chest, arm2: "chest" });
  for (let i = 0; i < 8; i++) { const a = i * .785, r = lerp(480, 230, br); s += C(540 + Math.cos(a) * r, 900 + Math.sin(a) * r * .9, 12, GOLD, 0, `opacity="${.4 + br * .5}"`); }
  return s + out(300, 360, "ORAR", 100) + out(540, 360, "=", 110, GOLD) + out(800, 360, "RESPIRAR", 84);
});
cue(wt(81), "chime", .45, 0, 880); cue(wt(83), "pop", .5);
// 7 — "no automático, ninguém precisa mandar você respirar" (o fiscal do fôlego)
scene(wt(86), wt(101), (t, lt) => {
  const f = t >= wt(94) - .1, x = lerp(150, 520, pr(lt, 0, 5.4));
  let s = park(t) + person({ x, y: 1620 - Math.abs(Math.sin(t * 7)) * 14, s: .86, shirt: TR[1][0], hair: TR[1][1], skin: TR[1][2], glasses: false, smile: 1, look: f ? [8, 0] : [4, 0], brow: f ? 1 : .2, blink: blinkAt(t) });
  const p = (t * .8) % 1; s += C(x + 90 + p * 110, 890 - p * 40, 16 + p * 26, "#fff", 4, `opacity="${.8 * (1 - p)}"`);
  if (f) { const k = ease(pr(t, wt(94) - .1, .35)); s += G(`translate(${(1 - k) * 500} 0)`, person({ x: 900, y: 1660, s: .86, suit: "#1d1a17", hair: "slick", glasses: false, m: talk(t), frown: 1, look: [-9, 0], armPts: [[-150, -660], [-120, -770]], blink: false }) + P("M790 990 L690 930 L690 1090 L790 1040 Z", "#d23b2f", 8)) + balloonText(560, 640, 520, 180, ["RESPIRA!"], pr(t, wt(94), .25), 92); if (t >= wt(98)) s += bigX(560, 640, pr(t, wt(98), .2), 130); }
  return s;
});
cue(wt(94), "pop", .7); cue(wt(98), "scratch", .8);
// 8 — "você respira dormindo"
scene(wt(101), wt(105), (t, lt) => { const b = Math.sin(t * 3.2) * 16; let s = bedroom(t, 0) + `<rect x="-600" y="-400" width="2280" height="2800" fill="#0c1430" opacity=".45"/>`; s += G("translate(262 1660) scale(.68)", face({ blink: true, m: .3, hair: "none", skin: TR[1][2], glasses: false })) + P(`M120 1330 L120 1170 Q540 ${1080 - b * 2} 940 1170 L940 1330 Z`, "#5a7fa8", 8); for (let i = 0; i < 3; i++) { const p = (t * .5 + i / 3) % 1; s += txt(400 + p * 160, 960 - p * 360, i % 2 ? "z" : "Z", "em", 80 + p * 90, "#fff", `opacity="${1 - p}"`); } return s; });
cue(wt(104), "boing", .25);
// 9 — "qualquer contexto: coisa boa, coisa ruim"
function meio(t, a, b, p) {
  const one = (x, rain) => { let q = `<rect x="${x}" y="0" width="540" height="1920" fill="${rain ? "#77879a" : "#9fd4f2"}"/><rect x="${x}" y="1420" width="540" height="500" fill="${rain ? "#5f6a5a" : "#9cc873"}"/>`; if (rain) { q += cloud(x + 270, 520, 1.1); for (let i = 0; i < 18; i++) q += P(`M${x + 20 + rnd(i) * 500} ${600 + ((t * 900 + rnd(i * 3) * 900) % 820)} l-6 40`, "none", 7, `stroke="#a9d6f0"`); } else q += C(x + 270, 500, 110, "#ffe27a", 7) + [0, 1, 2, 3, 4, 5, 6, 7].map(i => P(`M${x + 270 + Math.cos(i * .785 + t) * 140} ${500 + Math.sin(i * .785 + t) * 140} l${Math.cos(i * .785 + t) * 44} ${Math.sin(i * .785 + t) * 44}`, "none", 12, `stroke="#f2b63a"`)).join(""); return q; };
  const pr1 = (x, rain, on) => person(Object.assign({ x, y: 1650, s: .84, shirt: TR[1][0], hair: "none", skin: TR[1][2], glasses: false, smile: rain ? 0 : 1, sad: rain ? .9 : 0, sweat: rain, blink: p || blinkAt(t) }, p ? pray : {}));
  const puff = x => { const u = (t * .8) % 1; return C(x + 90 + u * 90, 920 - u * 30, 14 + u * 24, "#fff", 4, `opacity="${.8 * (1 - u)}"`); };
  return one(0, false) + one(540, true) + (p ? presence(270, 960, .5 * a, t) + presence(810, 960, .5 * b, t) : "") + pr1(270, false) + pr1(810, true) + (p ? "" : puff(270) + puff(810)) + P("M540 0 L540 1920", "none", 12) + (a ? sticker(270, 300, "BOA", -4, a, GOLD, 80) : "") + (b ? sticker(810, 300, "RUIM", 4, b, "#fff", 80) : "");
}
scene(wt(105), wt(122), (t, lt) => meio(t, pr(t, wt(114), .3), pr(t, wt(119), .3), false));
cue(wt(114), "pop", .6); cue(wt(119), "pop", .6);
// 10 — "o cheiro é gostoso" (bolo) → 11 — "alguém solta um pum" (elevador)
scene(wt(122), wt(129), (t, lt) => {
  let s = BG("#f3e3cf", "#b98a56") + R(480, 1300, 700, 50, "#8a5a3a", 8, 7) + R(520, 1350, 40, 600, "#6b4a2f", 4, 6) + R(620, 1130, 340, 170, "#c98a4a", 20, 8) + P("M610 1140 Q640 1090 790 1090 Q940 1090 970 1140 Q960 1200 920 1170 Q880 1220 840 1170 Q790 1220 750 1170 Q700 1220 670 1170 Q620 1200 610 1140 Z", "#6b3a22", 7);
  for (let i = 0; i < 3; i++) s += P(`M${900 - i * 60} 1060 C${780 - i * 60} ${960 + Math.sin(t * 3 + i) * 30} ${620 - i * 40} ${1060 + Math.sin(t * 3 + i) * 30} ${430} ${900 + i * 30}`, "none", 14, `stroke="#fff" opacity=".85"`);
  return s + mulher(t, { x: 280, y: 1690 - Math.abs(Math.sin(lt * 2)) * 30, s: .95, blink: true, smile: 1, brow: 1, armPts: POSE.chest, arm2: "open" });
});
cue(wt(124), "chime", .4, 0, 1175);
scene(wt(129), wt(141), (t, lt) => {
  const p = t >= wt(135), k = ease(pr(t, wt(135), 1.8)), ew = t >= wt(138);
  let s = `<rect width="1080" height="1920" fill="#8a9099"/>` + R(60, 210, 960, 1500, "#cdd3da", 10, 9) + P("M540 210 L540 1710", "none", 6) + R(390, 80, 300, 100, "#1d1a17", 14, 7) + txt(540, 155, "▲ " + (3 + Math.floor(lt * 1.2)), "blk", 70, "#ff6a5a") + `<rect y="1700" width="1080" height="300" fill="#5a5f68"/>`;
  const Q = [[210, "#5aa05a", "curly", "#8a5a3a"], [430, "#c9587a", "bun", "#d9a57e"], [660, "#e8b04a", "none", "#e9b98f"], [880, "#2b6bfb", "slick", "#e9b98f"]];
  Q.forEach(([x, c, h, sk], i) => { const culp = i === 2; s += person({ x, y: 1690, s: .8, shirt: c, hair: h, glasses: false, skin: mix(sk, "#7fae4a", ew && !culp ? k * .55 : 0), look: p ? culp ? [0, -12] : [x < 660 ? 9 : -9, 0] : [0, 0], brow: p ? (culp ? .2 : 1) : 0, blush: culp && p, smile: culp && p ? 1 : 0, sad: ew && !culp ? .8 : 0, puff: 0, armPts: ew && !culp ? [[-165, -600], [-20, -800]] : POSE.down, blink: !p && blinkAt(t, i) }); });
  if (p) for (let i = 0; i < 9; i++) { const a = i * 1.1 + t * .5; s += C(660 + Math.cos(a) * 380 * k, 1330 + Math.sin(a * 1.3) * 250 * k, 60 + 60 * k + Math.sin(t * 3 + i) * 10, "#a9cf5a", 0, `opacity=".42"`); }
  return s + (p && t < wt(138) ? sticker(660, 600, "…", 0, pr(t, wt(135) + .3, .3), "#fff", 90) : "");
});
cue(wt(135) + .05, "moo", .35); cue(wt(135) + .12, "poof", .6); cue(wt(138), "cough", .6); cue(wt(138) + .7, "cough", .6); cue(wt(140), "cough", .5);
// 12 — "é quando a coisa está boa e quando a coisa está ruim" (orando nos dois)
scene(wt(141), CTA, (t, lt) => meio(t, pr(t, wt(147), .4), pr(t, wt(151), .4), true));
cue(wt(147), "chime", .45, 0, 1046); cue(wt(151), "chime", .45, 0, 1318);
ctaScene(CTA, FIM, "ORAÇÃO", "E você, quanto tempo fica sem orar?");
endScene(FIM, DUR);
