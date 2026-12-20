// Desenho do curto 06 "Jesus não faz mal a ninguém" — voz do Manoel (curto 06, 1,15x). wt(i) = palavra i.
const CTA = 74.6, FIM = 77.5, DUR = 80.7;
CFG = { title: [["Jesus", "blk"], ["não faz mal", "blk"], ["a ninguém.", "em"]], titleEnd: wt(5) - .1, cta: CTA,
        emph: ["água.", "água,", "água", "ninguém.", "ninguém,", "engorda.", "maionese.", "vida?", "mal.", "certo."], shakes: [wt(44) + .05], capY: 1610, noCap: [] };
const me = (t, o) => manoel(t, Object.assign({ mic: false, shirt: "#a8b4a2" }, o));
const fulano = o => person(Object.assign({ shirt: "#e8b04a", glasses: false, skin: "#e9b98f", pants: "#2f3a4a" }, o));
const room = () => `<rect x="-600" y="-400" width="2280" height="2800" fill="#e9e2d2"/>` + `<rect x="-600" y="1380" width="2280" height="1200" fill="#b98a56"/>` + P("M-600 1380 L1680 1380", "none", 7);

// 0 — capa: ele erguendo um copo d'água, computador da pesquisa atrás, sério olhando para a câmera
scene(0, wt(5), (t, lt) => {
  let w = room() + R(-100, 1180, 1280, 40, "#8a5a3a", 8, 7) + computer(720, 1160, 1.0, (t * 2 % 1) < .5 ? "|" : "");
  w += manoel(t, Object.assign({ x: 400, y: 1740, s: 1.0, mic: false, shirt: "#a8b4a2", armPts: POSE.show, hold: "glass", brow: .35, look: [0, 0] }, coverFace(t)));
  return cam(540, 1050, 1.12, w) + scrim(.5);
});
// 1 — no computador: "alguma doença no planeta que faz mal a pessoa tomar água"
const Q1 = "doença que faz mal tomar água?";
scene(wt(5), wt(16), (t, lt) => {
  const n = Math.floor(Q1.length * clamp((t - wt(5) - .2) / (wt(15) - wt(5)), 0, 1));
  let extra = "";
  if (t >= wt(8) - .1) extra += G(`translate(0 -140) scale(${back(pr(t, wt(8) - .1, .3))})`, C(0, 0, 80, "#4f9fd6", 6) + P("M-50 -30 Q-20 -60 10 -40 Q30 -10 0 10 Q-30 20 -50 -30 Z M20 20 Q50 10 60 30 Q40 60 20 50 Z", "#6fb35a", 4));
  let s = room() + R(-100, 1180, 1280, 40, "#8a5a3a", 8, 7) + computer(600, 1160, 1.05, Q1.slice(0, n) + ((t * 2 % 1) < .5 ? "|" : ""), extra);
  s += me(t, { x: 200, y: 1760, s: .85, arm: "chin", armPts: POSE.chin, look: [9, -6], brow: .6 });
  return s;
});
for (let k = 0; k < 26; k++) cue(wt(5) + .25 + k * (wt(15) - wt(5)) / 26, "type", .8, .3); cue(wt(8), "pop", .5);
// 2 — "Sabe o que eu descobri, Biga?"
scene(wt(16), wt(22), (t, lt) => stageShotNoLect(t, [540, 650, 2.4], { arm: "point", armPts: armPose("down", "point", ease(pr(lt, 0, .3))), smirk: 1, brow: .8, look: [-7, 0] }));
// 3 — "Não existe uma doença que a pessoa faz mal tomar água."
scene(wt(22), wt(33), (t, lt) => {
  const k = pr(t, wt(22), .4);
  let extra = R(-260, -230, 520, 190, "#fff", 12, 0) + txt(0, -150, "0", "blk", 110 * back(k), "#d22d2d") + txt(0, -75, "resultados", "med", 34, "#555");
  let s = room() + R(-100, 1180, 1280, 40, "#8a5a3a", 8, 7) + computer(600, 1160, 1.05, Q1, extra);
  s += me(t, { x: 200, y: 1760, s: .85, arm: "point", armPts: armPose("chin", "point", ease(pr(lt, 0, .3))), look: [9, -6], brow: .9, smile: 1 });
  if (t >= wt(23)) s += sticker(560, 330, "NÃO EXISTE", -4, pr(t, wt(23), .3));
  return s;
});
cue(wt(22), "pop", .7); cue(wt(23), "chime", .4, 0, 1046);
// 4 — "Não, fulano de tal, não pode tomar água, senão ele morre. Não tem."
scene(wt(33), wt(46), (t, lt) => {
  let s = room();
  const fall = pr(t, wt(43) - .05, .35), dead = fall > 0;
  const f = fulano({ x: 0, y: 0, s: .95, arm: "show", armPts: POSE.show, hold: "glass", blink: dead, m: dead ? .6 : 0, sad: t >= wt(37) && !dead ? 1 : 0, look: [6, -6], sweat: t >= wt(37) });
  s += G(`translate(${420 - 300 * ease(fall)} 1700) rotate(${80 * ease(fall)})`, f);
  if (t >= wt(37) - .1 && !dead) s += bigX(197, 880, pr(t, wt(37) - .1, .25), 110);
  if (t >= wt(34)) s += sticker(540, 330, "FULANO DE TAL", 3, pr(t, wt(34), .3), "#fff", 64);
  s += stamp(560, 760, wt(44) + .05, t, "NÃO TEM");
  return s;
});
cue(wt(34), "pop", .5); cue(wt(37), "scratch", .5); cue(wt(43), "thud", .8); cue(wt(44), "scratch", .7); cue(wt(44) + .05, "thud", 1.0);
// 5 — "Água nesse sentido aqui, tá? Isso aqui, ó."
scene(wt(46), wt(54), (t, lt) => stageShot(t, [540, 760, 1.6], { armPts: armPose("down", "show", ease(pr(lt, 0, .4))), hold: "glass", brow: .6, look: [-5, -4] }));
// 6 — "Fazer isso aqui não mata ninguém. Não faz mal para o organismo. Não engorda."
const drinkArm = (t, a, d) => { const k = pr(t, a, .25) * (1 - pr(t, a + d, .25)); return [armPose("show", "drink", ease(k)), k]; };
scene(wt(54), wt(68), (t, lt) => {
  let s = room();
  const [ap, dk] = drinkArm(t, wt(54), .9);
  s += me(t, { x: 300, y: 1780, s: .95, armPts: ap, hold: "glass", holdK: pr(t, wt(54), 1.0) * .6, m: dk > .5 ? 0 : undefined, blink: dk > .5, look: [8, -2], smile: 1 });
  s += R(560, 600, 470, 560, "#fff", 30, 8) + txt(795, 690, "TOMAR ÁGUA", "blk", 44, INK);
  const items = [[58, "não mata"], [62, "não faz mal"], [67, "não engorda"]];
  items.forEach(([i, str], j) => { if (t >= wt(i) - .1) { const y = 820 + j * 120; s += check(620, y - 14, pr(t, wt(i) - .1, .3)) + `<text x="680" y="${y}" class="bold" font-size="44" fill="${INK}">${str}</text>`; } });
  if (t >= wt(67)) s += sticker(795, 1260, "0 kcal", -5, pr(t, wt(67), .3));
  return s;
});
cue(wt(54) + .2, "gulp", .9); cue(wt(54) + .5, "gulp", .8); cue(wt(58), "pop", .5); cue(wt(62), "pop", .5); cue(wt(67), "pop", .5); cue(wt(67) + .1, "chime", .4, 0, 1568);
// 7 — "Sabia?"
scene(wt(68), wt(69), (t, lt) => stageShotNoLect(t, [540, 650, 2.6], { wink: lt > .3, smirk: 1, brow: .6, armPts: POSE.show, hold: "glass" }));
// 8 — contaminada / afogar / lugar errado
scene(wt(69), wt(75), (t, lt) => {
  let s = room();
  const k = pr(t, wt(74) - .1, .3);
  s += fulano({ x: 300, y: 1760, s: .9, arm: "show", armPts: POSE.chest, look: [8, 2], frown: .8, brow: .1, m: .3 });
  let g = `<path d="M-150 -260 L-115 260 L115 260 L150 -260 Z" fill="#dff1fb" opacity=".8"/>` + `<path d="M-140 -140 L-115 260 L115 260 L140 -140 Z" fill="${k > 0 ? "#8fae4a" : "#6fc0ea"}" opacity=".95"/>` + P("M-150 -260 L-115 260 L115 260 L150 -260", "none", 8);
  if (k > 0) for (let i = 0; i < 5; i++) { const y = 200 - ((t * 120 + i * 80) % 330); g += C(-60 + i * 30, y, 14 + i % 3 * 6, "#c8d870", 5); }
  s += G("translate(760 1080)", g);
  if (k > 0) s += sticker(760, 560, "CONTAMINADA", 4, k, "#c8d870", 60);
  return s;
});
scene(wt(75), wt(79), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + water(t, 1150);
  const bob = Math.sin(t * 7) * 18;
  s += `<clipPath id="wclip"><rect x="-600" y="-400" width="2280" height="${1600 + 400}"/></clipPath>`;
  s += `<g clip-path="url(#wclip)">` + fulano({ x: 540, y: 1950 + bob, s: .9, arm: "up", arm2: "up", armPts: armPose("up", "wave", .5 + .5 * Math.sin(t * 12)), m: .8, sad: 1, brow: .2, look: [0, -6] }) + `</g>`;
  s += water(t, 1330).replace('fill="url(#sea)"', 'fill="url(#sea)" opacity=".85"');
  for (let i = 0; i < 3; i++) s += C(380 + i * 160, 1440 - ((t * 200 + i * 90) % 300), 16, "#fff", 5);
  s += sticker(540, 420, "SOCORRO!", -4, pr(lt, .1, .3), "#fff", 70);
  return s;
});
scene(wt(79), wt(96), (t, lt) => {
  let s = room();
  const c = t >= wt(85) ? Math.sin(t * 30) * 10 : 0;
  s += fulano({ x: 540 + c, y: 1760, s: 1.0, arm: t < wt(85) ? "drink" : "chest", armPts: t < wt(85) ? POSE.drink : POSE.chest, hold: t < wt(85) ? "glass" : null, holdK: .4, blink: t >= wt(85), m: t >= wt(85) ? .7 : 0, blush: t >= wt(85), brow: .2 });
  if (t >= wt(85)) for (let i = 0; i < 6; i++) { const a = -1.2 + i * .45, r = 120 + ((t * 300 + i * 40) % 160); s += drop(540 + Math.cos(a) * r, 880 + Math.sin(a) * r, .25); }
  if (t >= wt(81)) s += sticker(540, 380, "LUGAR ERRADO", 3, pr(t, wt(81), .3), "#fff", 64);
  if (t >= wt(92)) s += sticker(540, 520, "PULMÃO", -4, pr(t, wt(95) - .2, .3), "#f2b8c6", 60);
  return s;
});
cue(wt(74), "pop", .5); cue(wt(75), "splash", .9); for (let k = 0; k < 3; k++) cue(wt(85) + .1 + k * .3, "cough", .8, -.2); cue(wt(81), "pop", .4); cue(wt(95) - .2, "pop", .4);
// 9 — "não vão viajar na maionese."
scene(wt(96), wt(101), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#night)"/>` + stars(t) + C(870, 360, 90, "#e7e2d0", 6) + C(840, 340, 16, "#cfc8b0", 0) + C(900, 390, 12, "#cfc8b0", 0);
  const k = pr(lt, 0, wt(101) - wt(96)), x = lerp(120, 860, k), y = lerp(1450, 820, k);
  for (let i = 0; i < 6; i++) s += C(x - 160 - i * 50, y + 150 + i * 30, 50 - i * 6, i % 2 ? "#ffcf55" : "#e8743a", 0, `opacity="${1 - i * .14}"`);
  s += G(`translate(${x} ${y}) rotate(35) scale(1.3)`, mayo(0, 0, .9, 0) + fulano({ x: 0, y: -260, s: .45, arm: "wave", armPts: armPose("up", "wave", .5 + .5 * Math.sin(t * 10)), smile: 1, m: 0, brow: .6 }));
  if (t >= wt(100) - .1) s += sticker(540, 1250, "VIAJANDO NA MAIONESE", -3, pr(t, wt(100) - .1, .3), GOLD, 58);
  return s;
});
cue(wt(96), "rocket", 1.0); cue(wt(100), "boing", .6);
// 10 — "Eu estou falando de tomar água normal, assim."
scene(wt(101), wt(109), (t, lt) => stageShot(t, [540, 760, 1.6], { armPts: POSE.show, hold: "glass", brow: .5, look: [-4, 0], smile: t > wt(107) ? 1 : 0 }));
// 11 — "Fazer isso aqui não faz mal para ninguém." (ele bebe)
scene(wt(109), wt(117), (t, lt) => {
  const [ap, dk] = drinkArm(t, wt(109), 1.0);
  let s = stageShotNoLect(t, [520, 660, 2.3], { armPts: ap, hold: "glass", holdK: .6 + pr(t, wt(109), 1.1) * .4, m: dk > .5 ? 0 : undefined, blink: dk > .5, smile: 1, brow: .5 });
  if (t >= wt(114)) s += sticker(540, 330, "NÃO FAZ MAL", -3, pr(t, wt(114), .3));
  return s;
});
cue(wt(109) + .25, "gulp", .9); cue(wt(109) + .6, "gulp", .8); cue(wt(114), "pop", .5);
// 12 — "Quem que é a água da vida?"
scene(wt(117), wt(124), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#dawn)"/>`;
  for (let i = 0; i < 12; i++) s += G(`translate(540 820) rotate(${t * 8 + i * 30})`, `<path d="M-30 0 L30 0 L70 -1300 L-70 -1300 Z" fill="#fff3c8" opacity=".3"/>`);
  s += C(540, 820, 300, "url(#glow)", 0);
  s += P("M-600 1450 Q200 1300 1680 1420 L1680 2400 L-600 2400 Z", "#7a8a5a") + P("M120 1300 Q160 1050 360 1000 Q520 960 600 1080 Q700 1020 820 1100 Q960 1200 960 1320 Z", "#8a8278");
  const fl = (t * 300) % 80;
  s += P(`M480 1120 Q470 1300 420 1500 L660 1500 Q610 1300 600 1120 Z`, "#8fd0f0", 6);
  for (let i = 0; i < 5; i++) s += P(`M${490 + i * 25} ${1140 + fl + i * 10} l0 50`, "none", 5, `stroke="#fff" opacity=".8"`);
  s += E(540, 1540, 260, 60, "#6fc0ea");
  s += drop(540, 760 + Math.sin(t * 3) * 14, .9 * back(pr(lt, .1, .4)));
  if (t >= wt(121)) s += txt(540, 470, "água da vida", "em", 150, GOLD, `stroke="${INK}" stroke-width="9" paint-order="stroke" transform="translate(540 470) scale(${back(pr(t, wt(121), .35))}) translate(-540 -470)"`);
  return s;
});
cue(wt(117), "splash", .4); cue(wt(121), "chime", .7, 0, 1318); cue(wt(121) + .12, "chime", .4, 0, 1760);
// 13 — "Jesus não faz mal para ninguém, querido."
scene(wt(124), wt(131), (t, lt) => {
  const k = ease(pr(lt, 0, 3.5));
  let s = cam(540, lerp(1050, 960, k), lerp(1.0, 1.12, k), dawn(t, lt));
  s += txt(540, 380, "Jesus", "em", 190, GOLD, `stroke="${INK}" stroke-width="10" paint-order="stroke" opacity="${pr(lt, .05, .3)}"`);
  if (t >= wt(125)) s += txt(540, 520, "não faz mal a ninguém", "blk", 64, "#fff", `stroke="${INK}" stroke-width="10" paint-order="stroke" opacity="${pr(t, wt(125), .3)}"`);
  return s;
});
cue(wt(124), "choir", .8, 0, wt(131) - wt(124));
// 14 — refrigerante / cerveja / álcool
scene(wt(131), wt(155), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#3a2a2e"/>` + R(-100, 1180, 1280, 60, "#8a5a3a", 8, 7) + `<rect x="-600" y="1240" width="2280" height="1200" fill="#2a1d22"/>`;
  for (let i = 0; i < 3; i++) s += R(60 + i * 340, 300, 280, 22, "#5a3a22", 4, 5);
  const ap = (i, d = .35) => back(pr(t, wt(i) - .1, d));
  if (t >= wt(132) - .1) s += G(`translate(200 1180) scale(${ap(132)}) translate(-200 -1180)`, bottle(200, 1180, 1.25));
  if (t >= wt(135) - .1) s += bigX(200, 960, pr(t, wt(135) - .1, .25), 120);
  if (t >= wt(139) - .1) s += G(`translate(540 1180) scale(${ap(139)}) translate(-540 -1180)`, mug(520, 1180, 1.05));
  if (t >= wt(142) - .1) s += bigX(540, 960, pr(t, wt(142) - .1, .25), 120);
  if (t >= wt(146) - .1) s += G(`translate(880 1180) scale(${ap(146)}) translate(-880 -1180)`, R(800, 820, 160, 360, "#4a6a3a", 30, 8) + R(845, 700, 70, 140, "#4a6a3a", 8, 8) + R(810, 930, 140, 130, "#efe5d3", 6, 6) + txt(880, 1010, "%", "blk", 80, INK));
  if (t >= wt(149) - .1) s += bigX(880, 960, pr(t, wt(149) - .1, .25), 120);
  s = cam(540, 1000, 1.12, s);
  if (t >= wt(154) - .1) s += sticker(540, 520, "ÁLCOOL", -4, pr(t, wt(154) - .1, .3), "#d23b2f");
  return s;
});
for (const i of [132, 139, 146]) cue(wt(i), "pop", .5); for (const i of [135, 142, 149]) cue(wt(i), "thud", .6); cue(wt(154), "pop", .6);
// 15 — "Faz mal. Faz ou não faz mal?"
scene(wt(155), wt(162), (t, lt) => stageShot(t, [540, 740, 1.75], { arm: t < wt(157) ? "point" : "ear", armPts: t < wt(157) ? armPose("down", "point", ease(pr(lt, 0, .3))) : armPose("point", "ear", ease(pr(t, wt(157), .3))), brow: .8, look: [-6, 0] }));
// 16 — "Aliás, o certo era ninguém tomar essas coisas, né?"
scene(wt(162), wt(171), (t, lt) => stageShotNoLect(t, [540, 650, 2.5], { arm: "up", armPts: armPose("down", "up", ease(pr(lt, 0, .35))), brow: .7, smirk: t > wt(170) ? 1 : 0, look: [0, -2] }));
// 17 — "É ou não é? Era o certo." (o povo concorda)
scene(wt(171), CTA, (t, lt) => {
  const k = ease(pr(lt, 0, 2.5));
  let s = cam(540, 1100, lerp(.62, .68, k), stage(t) + manoel(t, { x: 540, y: 1480, s: .95, arm: "open", smile: 1 }) + lectern(540, 1480, .95));
  const nod = Math.sin(t * 7) * 6;
  s += G(`translate(0 ${nod})`, audienceRow(1430, 6, .95, 11, 0)) + G(`translate(0 ${-nod})`, audienceRow(1640, 5, 1.25, 31, 0)) + G(`translate(0 ${nod})`, audienceRow(1870, 4, 1.6, 51, 0));
  return s;
});
ctaScene(CTA, FIM, "ÁGUA", "Quem precisa beber dessa água hoje?");
endScene(FIM, DUR);
