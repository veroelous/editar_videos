// Nº 10 "O galho pega Wi-Fi?" (Videira, João 15) — voz do próprio Short. Protagonista: o Galho. Jesus = luz.
const CTA = 60.2, FIM = 63.2, DUR = 66.5;
CFG = { title: [["O galho", "blk"], ["pega", "blk"], ["Wi-Fi?", "em"]], titleEnd: wt(7) - .1, cta: CTA, emph: ["Wi-Fi?", "Wi-Fi", "Grudado", "abacate?", "árvore,", "terra,", "videira.", "videira?", "galho.", "palavra."], shakes: [wt(29) + .05], capY: 1640, noCap: [] };
const fl = t => Math.sin(t * 2.2) * 26;
// 0 — capa: galho flutuando na praça, de olho na câmera, procurando sinal
scene(0, wt(7), (t, lt) => park(t) + bench(800, 1560, .9) + wifi(560, 850, 1.1, Math.floor(t * 2.5) % 4, "#fff") + galho(190, 1130 + fl(t), 1.65, t, { fruit: 1, brow: .6, arms: "up", look: [0, 0], blink: t > .45 && blinkAt(t) }) + scrim(.5));
// 1 — "Grudado no caule"
scene(wt(7), wt(10), (t, lt) => { const k = ease(pr(lt, 0, .5)); return cam(540, 1000, 1.15, park(t) + tree(230, 1560, 1.25) + galho(lerp(520, 290, k), 1080, 1.35, t, { fruit: 1, smile: 1, look: [-6, 0] })) + sticker(620, 420, "GRUDADO", -5, pr(t, wt(7) + .5, .3)); });
cue(wt(7) + .45, "thud", .8); cue(wt(7) + .5, "pop", .6);
// 2 — "Você já viu um galho por aí flutuando na praça?"
scene(wt(10), wt(21), (t, lt) => {
  const x = lerp(-620, 260, ease(pr(lt, 0, 3.2)));
  return park(t) + bench(800, 1500, 1) + mulher(t, { x: 720, y: 1660, s: .72, look: [-8, -8], brow: 1, m: lt > 1.6 ? .6 : 0, arm: "point", armPts: armPose("down", "point", ease(pr(lt, 1.4, .4))) }) + cara(t, { x: 930, y: 1660, s: .72, look: [-8, -8], brow: 1, arm: "phone", phone: true }) + galho(x, 760 + fl(t), 1.15, t, { fruit: 1, smile: 1, look: [6, 0], rot: Math.sin(t * 2) * 5 });
});
cue(wt(17), "boing", .5);
// 3 — "O galho sozinho, com um abacate pendurado nele? Não."
scene(wt(21), wt(30), (t, lt) => { const no = t >= wt(29) - .05; return `<rect width="1080" height="1920" fill="#9fd0ea"/>` + cloud(250, 420, .8) + cloud(850, 1330, .9) + galho(170, 860 + fl(t), 1.75, t, { fruit: t >= wt(26) - .1 ? 1.1 * back(pr(t, wt(26) - .1, .4)) : 0, look: t >= wt(26) ? [8, 10] : [0, 0], brow: .8, sad: no ? .8 : 0, arms: "down" }) + (no ? bigX(540, 900, pr(t, wt(29) - .05, .2), 300) : ""); });
cue(wt(26), "pop", .7); cue(wt(29), "scratch", .7); cue(wt(29) + .05, "thud", .8);
// 4 — "O galho tem um abacate... na outra ponta do galho? Uma árvore" (a câmera corre do abacate até o tronco)
scene(wt(30), wt(53), (t, lt) => { const k = ease(pr(t, wt(44), 1.9)), z = lerp(1.9, .82, ease(pr(t, wt(49), .9))); return cam(lerp(960, 330, k), lerp(1180, 1010, k), z, park(t) + tree(140, 1560, 1.35) + galho(210, 1040, 1.5, t, { fruit: 1.1, look: k > .2 ? [-8, 0] : [6, 8], smile: k > .8 ? 1 : 0, brow: .5 })) + (t >= wt(49) ? sticker(620, 330, "UMA ÁRVORE", -4, pr(t, wt(49), .3)) : ""); });
cue(wt(44), "boing", .4); cue(wt(49), "chime", .45, 0, 1046);
// 5 — "a seiva vem de onde? Da chuva?"
scene(wt(53), wt(61), (t, lt) => {
  const r = t >= wt(59) - .2, no = pr(t, wt(60) + .55, .2);
  let s = BG(r ? "#8a9bab" : "#cfe3ee", "#8a7a5a") + cloud(560, 420, 1.7);
  if (r) for (let i = 0; i < 46; i++) { const x = rnd(i) * 1080, y = 480 + ((t * 1100 + rnd(i * 3) * 1000) % 950); s += P(`M${x} ${y} l-8 46`, "none", 8, `stroke="#5fb2e0"`); }
  s += galho(190, 1030 + (r ? 0 : fl(t)), 1.6, t, { look: [0, -12], brow: 1, m: r ? .8 : 0, dry: 1, arms: "up" });
  if (!r) s += qmark(860, 800, 1.1, 10);
  return s + (no ? bigX(540, 1000, no, 260) : "");
});
cue(wt(59), "splash", .6); cue(wt(60) + .55, "scratch", .6);
// 6 — "vem do ar?" (ventilador)
scene(wt(61), wt(66), (t, lt) => {
  const no = pr(t, wt(65) + .3, .2), w = Math.sin(t * 22) * 6;
  let s = BG("#e6eef2", "#b8a688") + R(110, 1010, 34, 380, "#555", 6, 7) + C(127, 880, 170, "#dfe6ea", 9);
  for (let i = 0; i < 4; i++) s += G(`translate(127 880) rotate(${t * 900 + i * 90})`, E(0, -80, 36, 74, "#7fb6e6", 6));
  for (let i = 0; i < 7; i++) { const x = 330 + ((t * 900 + i * 180) % 760); s += P(`M${x} ${700 + i * 62} q50 -18 100 0`, "none", 8, `stroke="#fff"`); }
  return s + galho(400, 960, 1.3, t, { dry: 1, rot: -8 + w, look: [-10, 0], sweat: true, brow: 1, m: .6, blink: false }) + (no ? bigX(560, 960, no, 250) : "");
});
for (let k = 0; k < 6; k++) cue(wt(61) + k * .25, "tick", .3); cue(wt(65) + .3, "scratch", .6);
// 7 — "Do Wi-Fi? O galho pega o Wi-Fi para poder fazer um abacate?" (baixando abacate...)
scene(wt(66), wt(81), (t, lt) => {
  const pc = Math.floor(clamp((t - wt(76)) / 1.3, 0, 1) * 3), bars = Math.floor(t * 3) % 4;
  let s = park(t) + G(`translate(540 560)`, R(-430, -190, 860, 380, "#2b2829", 40, 9) + wifi(-300, 60, .95, bars, GOLD) + `<text x="-150" y="-60" class="bold" font-size="46" fill="#fff">Baixando abacate…</text>` + R(-150, -10, 520, 50, "#4a4648", 25, 5) + R(-150, -10, 30 + 14 * pc, 50, GOLD, 25, 5) + `<text x="-150" y="115" class="blk" font-size="62" fill="${GOLD}">${pc}%</text>`);
  s += galho(200 + Math.sin(t * 1.6) * 60, 1130 + fl(t), 1.5, t, { arms: "up", look: [0, -12], brow: 1, m: t > wt(76) ? .3 : 0, sweat: t > wt(76), blink: blinkAt(t) });
  return s + G(`translate(${885 + Math.sin(t * 1.6) * 60} ${1040 + fl(t)}) rotate(14)`, R(-46, -90, 92, 170, "#1f2430", 14, 7) + R(-36, -76, 72, 136, "#7fb6e6", 6, 0) + wifi(0, 20, .35, bars, "#fff"));
});
cue(wt(66), "pop", .5); for (let k = 0; k < 8; k++) cue(wt(70) + k * .4, "tick", .6); cue(wt(80), "boing", .5);
// 8 — "Não. A seiva vem da terra primeiro, o caule puxa da terra e passa para o galho" (corte da terra com a seiva subindo)
scene(wt(81), wt(103), (t, lt) => {
  const k1 = pr(t, wt(86), 1.1), k2 = pr(t, wt(93), 1.5), k3 = pr(t, wt(99), .9), g = pr(t, wt(101), .5);
  let s = BG("#cfe8f4", "#6b4a2f", 1150) + `<rect x="-600" y="1150" width="2280" height="60" fill="#7fb35a"/>`;
  for (let i = 0; i < 22; i++) s += E(rnd(i) * 1080, 1280 + rnd(i * 7) * 600, 16, 10, "#5a3d26", 0);
  const Rz = [[[320, 1150], [300, 1320, 150, 1420]], [[330, 1150], [340, 1340, 330, 1500]], [[345, 1150], [380, 1310, 560, 1420]]];
  for (const r of Rz) { const d = `M${r[0]} Q${r[1]}`; s += P(d, "none", 58) + P(d, "none", 42, `stroke="#8a5a2f"`); }
  s += P("M250 1170 Q280 900 250 420 L430 420 Q400 900 430 1170 Z", "#8a5a2f", 8) + C(240, 380, 170, "#5f9a45", 8) + C(430, 350, 180, "#5f9a45", 8) + C(335, 270, 190, "#5f9a45", 8) + C(335, 360, 170, "#5f9a45", 0);
  s += galho(400, 790, 1.3, t, { dry: k3 > .5 ? 0 : 1, sad: k3 > .5 ? 0 : .6, smile: k3 > .5 ? 1 : 0, look: k3 > .5 ? [0, 0] : [-10, 6], fruit: g > 0 ? 1.2 * back(g) : 0, brow: k3 > .5 ? .8 : 0 });
  const dots = (f, a, n) => { for (let i = 0; i < n; i++) { const u = (t * .7 + i / n) % 1; if (u > a) continue; const [x, y] = f(u); s += drop(x, y, .2, "#c6f05a"); } };
  const q = (p, c, e, u) => [(1 - u) * (1 - u) * p[0] + 2 * u * (1 - u) * c[0] + u * u * e[0], (1 - u) * (1 - u) * p[1] + 2 * u * (1 - u) * c[1] + u * u * e[1]];
  if (k1) for (const r of Rz) dots(u => q([r[1][2], r[1][3]], [r[1][0], r[1][1]], r[0], u), k1, 5);
  if (k2) dots(u => [340 + Math.sin(u * 9) * 22, lerp(1140, 800, u)], k2, 6);
  if (k3) dots(u => [lerp(380, 900, u), 790 + Math.sin(u * 8) * 12], k3, 5);
  if (t >= wt(86) - .1) s += sticker(780, 1330, "TERRA", 4, pr(t, wt(86) - .1, .3));
  if (t >= wt(90)) s += sticker(700, 560, "CAULE", -4, pr(t, wt(90), .3), "#fff");
  return s;
});
cue(wt(81), "thud", .6); cue(wt(86), "pop", .6); cue(wt(90), "pop", .5); for (let k = 0; k < 6; k++) cue(wt(93) + k * .4, "gulp", .35); cue(wt(101), "chime", .5, 0, 1318);
// 9 — "Quem é a videira? Responde pra mim."
scene(wt(103), wt(110), (t, lt) => blackboard(t, chalk(540, 520, "Quem é", 110, pr(lt, 0, .5)) + chalk(540, 680, "a videira?", 130, pr(lt, .4, .7))) + galho(230, 1210, 1.35, t, { look: t >= wt(107) ? [0, 0] : [0, -12], brow: 1, m: t >= wt(107) && t < wt(109) + .3 ? .5 : 0, arms: "up" }));
for (let k = 0; k < 5; k++) cue(wt(103) + .1 + k * .2, "chalk", .5);
// 10 — "Jesus é a videira, você é o galho"
function vine(t, L) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#dawn)"/>` + presence(330, 620, L, t) + P("M-600 1500 Q300 1400 1680 1520 L1680 2400 L-600 2400 Z", "#7a9a52");
  const v = "M330 1560 C240 1350 420 1200 320 1000 C240 840 400 700 340 520";
  s += P(v, "none", 118) + P(v, "none", 100, `stroke="#7a5230"`) + P("M300 1480 C250 1330 390 1200 305 1010", "none", 7, `stroke="#5a3a20"`);
  for (const [a, b, r] of [[300, 540, -150], [390, 560, -20], [250, 860, 170], [380, 1240, -10], [270, 1360, 180]]) s += leaf(a, b, 1.5, r);
  return s + grapes(200, 960, .9) + grapes(470, 1340, .8);
}
scene(wt(110), wt(122), (t, lt) => { const v = t >= wt(118); let s = vine(t, ease(pr(lt, 0, .8))); s += galho(v ? 370 : 1200, 860, 1.4, t, { smile: 1, look: [-8, 0], fruit: v ? 1 : 0, kind: "uva" }); s += out(540, 330, "Jesus é a videira", 100); if (v) s += sticker(740, 640, "VOCÊ", -4, pr(t, wt(118), .3)); return s; });
cue(wt(110), "choir", .5, 0, 2.4); cue(wt(118), "pop", .8);
// 11 — "quer dar fruto, tem que estar conectado com a videira" (encaixa igual tomada)
scene(wt(122), wt(137), (t, lt) => {
  const k = ease(pr(t, wt(129), .75)), on = t >= wt(130), g = pr(t, wt(130) + .4, .6), dx = lerp(560, 400, k);
  let s = vine(t, on ? 1 : .35) + R(350, 800, 60, 120, "#5a3a20", 10, 7);
  s += R(dx - 60, 828, 70, 18, "#cfd6dc", 4, 5) + R(dx - 60, 874, 70, 18, "#cfd6dc", 4, 5) + galho(dx, 860, 1.4, t, { dry: on ? 0 : 1, sad: on ? 0 : .7, smile: on ? 1 : 0, brow: on ? 1 : 0, look: on ? [0, 0] : [-10, 0], fruit: g ? 1.15 * back(g) : 0, kind: "uva", arms: on ? "up" : null });
  if (on) { s += sticker(620, 400, "CONECTADO", -4, pr(t, wt(130), .3)) + wifi(620, 640, .8, 3, "#5aa05a"); const p = pr(t, wt(130), .5); for (let i = 0; i < 8 && p < 1; i++) { const a = i * .785; s += P(`M${390 + Math.cos(a) * 80 * (1 + p)} ${860 + Math.sin(a) * 80 * (1 + p)} l${Math.cos(a) * 50} ${Math.sin(a) * 50}`, "none", 12, `stroke="${GOLD}"`); } }
  return s;
});
cue(wt(130) - .05, "click", 1.6); cue(wt(130), "chime", .5, 0, 1568); cue(wt(130) + .5, "pop", .6);
// 12 — "Seiva é palavra." (as raízes saem da Bíblia)
scene(wt(137), CTA, (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#dawn)"/>` + presence(540, 1230, .9, t);
  s += P("M500 1230 C460 1040 600 940 520 760", "none", 84) + P("M500 1230 C460 1040 600 940 520 760", "none", 66, `stroke="#7a5230"`) + leaf(500, 780, 1.5, -150) + leaf(560, 1000, 1.3, -10);
  for (let i = 0; i < 6; i++) { const u = (t * .6 + i / 6) % 1; s += drop(520 + Math.sin(u * 7) * 24, lerp(1200, 780, u), .24, "#ffe27a"); }
  s += galho(530, 760, 1.1, t, { smile: 1, fruit: 1, kind: "uva", arms: "up", look: [0, 0] });
  s += G("translate(540 1330)", P("M0 60 Q-180 -30 -380 20 L-380 -170 Q-180 -220 0 -130 Q180 -220 380 -170 L380 20 Q180 -30 0 60 Z", "#fdf8ea", 9) + P("M0 -130 L0 60", "none", 7) + [0, 1, 2, 3].map(i => P(`M-330 ${-130 + i * 34} Q-180 ${-170 + i * 34} -50 ${-110 + i * 34} M50 ${-110 + i * 34} Q180 ${-170 + i * 34} 330 ${-130 + i * 34}`, "none", 5, `stroke="#b9ad92"`)).join("") + P("M-380 20 L-380 60 Q-180 10 0 95 Q180 10 380 60 L380 20", "#3a2a2a", 8));
  return s + (t >= wt(139) ? out(540, 400, "palavra.", 190, GOLD, "em") : "");
});
cue(wt(139), "chime", .6, 0, 1318); cue(wt(137), "choir", .4, 0, 2.2);
ctaScene(CTA, FIM, "PALAVRA", "De onde vem a sua seiva?");
endScene(FIM, DUR);
