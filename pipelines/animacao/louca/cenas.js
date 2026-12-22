// Nº 9 "Pede pra Deus, filha" (Videira) — voz do próprio Short. Ela fala com Deus o dia todo; o marido (personagem do Manoel) devolve o pedido.
const CTA = 47.6, FIM = 50.6, DUR = 53.9;
CFG = { title: [["Pede", "blk"], ["pra Deus,", "blk"], ["filha.", "em"]], titleEnd: wt(5) - .1, cta: CTA, emph: ["Deus,", "sozinho?", "sozinho.", "Senhor,", "lava-louça.", "errado.", "Duzentas.", "dado.", "horas,"], shakes: [wt(112) + .05], capY: 1640, noCap: [] };
const marido = (t, o) => manoel(t, Object.assign({ mic: false, m: 0 }, o));
const kitchen = () => { let s = BG("#e9e2d2", "#b98a56"); for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) s += R(-30 + i * 130, 560 + j * 130, 130, 130, (i + j) % 2 ? "#dfe9ea" : "#f2f6f4", 0, 3); return s + R(620, 600, 340, 300, "url(#sky)", 8, 9) + P("M790 600 L790 900 M620 750 L960 750", "none", 8); };
function dishes(x, y, n, wob = 0) { let s = ""; for (let i = 0; i < n; i++) s += G(`translate(${x + Math.sin(i * 1.7) * 14 + wob * i * .8} ${y - i * 25})`, i % 5 === 4 ? P("M-46 -26 L-36 16 L36 16 L46 -26 Z", ["#d23b2f", "#2b6bfb"][i % 2], 6) : E(0, 0, 92 - (i % 3) * 10, 17, ["#fff", "#f7e3c4", "#dfe9ff"][i % 3], 6)); return s; }
const sink = (n, t, wob = 0) => R(-60, 1240, 1200, 60, "#d9d9d9", 6, 8) + R(-60, 1300, 1200, 700, "#a8703c", 0, 8) + P("M300 1340 L300 2000 M700 1340 L700 2000", "none", 6) + P("M520 1240 L520 1120 Q520 1070 570 1070 L600 1070", "none", 34) + P("M520 1240 L520 1120 Q520 1070 570 1070 L600 1070", "none", 20, `stroke="#cfd6dc"`) + dishes(860, 1225, n, wob) + dishes(170, 1225, Math.round(n * .7), -wob) + [0, 1, 2, 3, 4, 5].map(i => C(470 + i * 34, 1238 - Math.abs(Math.sin(t * 2 + i)) * 26, 24, "#eaf6fb", 5)).join("");
const lavaL = (x, y, s, t) => G(`translate(${x} ${y}) scale(${s})`, R(-150, -190, 300, 380, "#e6ebef", 18, 9) + R(-150, -190, 300, 70, "#cfd6dc", 18, 8) + C(-105, -155, 12, "#5aa05a", 5) + C(-65, -155, 12, GOLD, 5) + R(-110, -95, 220, 240, "#bfe0ee", 14, 7) + E(-40, 20, 20, 70, "#fff", 6) + E(10, 20, 20, 70, "#fff", 6) + E(60, 20, 20, 70, "#fff", 6));
// 0 — capa: ela na pia, montanha de louça, olhando para a câmera
scene(0, wt(5), (t, lt) => kitchen() + mulher(t, Object.assign({ x: 520, y: 1770, s: 1.02, brow: .2, sad: .3, armPts: POSE.chest, arm2: "chest" }, coverFace(t))) + sink(17, t) + scrim(.55));
// 1 — "24 horas, em tudo na sua vida"
scene(wt(5), wt(12), (t, lt) => {
  const h = lt * 7, nt = Math.sin(lt * 1.8) < 0 ? .5 : 0;
  let s = park(t) + `<rect width="1080" height="1920" fill="#0c1430" opacity="${nt}"/>` + clock(540, 470, 190, h, (h * 60) % 60);
  s += mulher(t, { x: 440, y: 1600 - Math.abs(Math.sin(t * 7)) * 14, s: .85, look: [6, -8], smile: 1, m: talk(t), armPts: armPose("down", "open", (Math.sin(t * 4) + 1) / 2) });
  return s + presence(860, 900, .55, t) + (t >= wt(8) ? sticker(540, 760, "EM TUDO", -4, pr(t, wt(8), .3)) : "");
});
for (let k = 0; k < 10; k++) cue(wt(5) + k * .35, "tick", .5); cue(wt(8), "pop", .5);
// 2 — "Vão falar: você está ficando louco? Você fala sozinho? ... eu falo, mas não é sozinho"
scene(wt(12), wt(33), (t, lt) => {
  const L = ease(pr(t, wt(27), .9));
  let s = park(t) + presence(300, 780, L * .7, t);
  s += mulher(t, { x: 480, y: 1640, s: .84, m: talk(t), look: L > .3 ? [-8, -6] : [0, -4], smile: 1, armPts: armPose("open", "show", (Math.sin(t * 4) + 1) / 2) });
  [[790, "#5aa05a", "curly", "#8a5a3a"], [960, "#e8b04a", "none", "#e9b98f"]].forEach(([x, c, h, sk], i) => s += person({ x, y: 1600 + i * 30, s: .68, shirt: c, hair: h, skin: sk, glasses: false, look: [-9, 0], brow: 1, arm: "point", armPts: i ? POSE.ear : armPose("down", "scratch", ease(pr(lt, .4, .3))), blink: blinkAt(t, i) }));
  if (t >= wt(18) - .1 && L < .5) s += balloonText(780, 690, 460, 150, ["Tá louca?"], pr(t, wt(18) - .1, .3), 70);
  if (t >= wt(30)) s += sticker(500, 480, "SOZINHA? NÃO", -4, pr(t, wt(30), .3));
  return s;
});
cue(wt(18), "pop", .6); cue(wt(27), "choir", .35, 0, 1.6); cue(wt(30), "pop", .6);
// 3 — restaurante, "aparentemente sozinho"
scene(wt(33), wt(51), (t, lt) => {
  const L = ease(pr(t, wt(46), .9));
  let s = BG("#5a2f35", "#3a2226", 1300) + R(-20, 380, 1120, 24, "#c9a04a", 0, 6);
  for (const x of [180, 540, 900]) s += P(`M${x} 0 L${x} 200`, "none", 6) + P(`M${x - 80} 280 Q${x} 140 ${x + 80} 280 Z`, GOLD, 7);
  s += person({ x: 130, y: 1420, s: .62, suit: "#1d1a17", hair: "slick", glasses: false, brow: 1, look: [9, 0], blink: blinkAt(t, 2) }) + person({ x: 960, y: 1420, s: .62, shirt: "#5aa05a", hair: "curly", glasses: false, skin: "#8a5a3a", brow: 1, look: [-9, 0], blink: blinkAt(t, 1) });
  s += R(690, 1000, 200, 300, "#7a4e2e", 20, 8) + presence(790, 1040, L * .62, t);
  s += mulher(t, { x: 360, y: 1610, s: .82, m: talk(t), look: [8, 0], smile: 1, arm2: "open" });
  s += E(570, 1370, 400, 80, "#f7f0e4", 8) + P("M170 1370 L220 1800 L920 1800 L970 1370 Q570 1530 170 1370 Z", "#efe6d6", 8) + E(400, 1360, 80, 22, "#fff", 6) + E(760, 1360, 80, 22, "#fff", 6) + G("translate(580 1370)", item("glass", -10, 0));
  return s + (t >= wt(46) ? sticker(540, 600, "APARENTEMENTE", -3, pr(t, wt(46), .3), "#fff", 66) : "");
});
cue(wt(46), "pop", .6); cue(wt(46) + .1, "chime", .35, 0, 1046);
// 4 — "às vezes é só ali dentro de você mesmo"
scene(wt(51), wt(66), (t, lt) => {
  const ins = ease(pr(t, wt(60), .8));
  let s = `<rect width="1080" height="1920" fill="${mix("#e9b98f", "#2b2440", ins)}"/>` + mulher(t, { x: 540, y: 2010, s: 1.45, m: ins > .3 ? 0 : talk(t), blink: ins > .3 || blinkAt(t), smile: 1 });
  if (ins) s += presence(540, 1160, .42 * ins + Math.sin(t * 5) * .02, t) + G(`translate(540 1180) scale(${1.3 * ins + Math.sin(t * 5) * .05})`, P("M0 60 C-110 -20 -70 -110 0 -50 C70 -110 110 -20 0 60 Z", "#e0564a", 8));
  return s;
});
cue(wt(60), "chime", .4, 0, 880);
// 5 — "Senhor, eu tô lavando essa louça aqui, mas eu queria mesmo era uma lava-louça"
scene(wt(66), wt(88), (t, lt) => {
  const L = t >= wt(86) - .2;
  let s = kitchen() + mulher(t, { x: 520, y: 1770, s: 1.02, look: t >= wt(74) ? [0, -12] : [0, 10], sad: .4, brow: .6, sweat: true, m: t >= wt(74) ? talk(t) : 0, armPts: [[-150, -590], [-60 + Math.sin(t * 9) * 24, -520]], arm2: "chest" }) + sink(17, t);
  if (L) s += bubble(560, 440, 330, 270, `<rect x="-400" y="-300" width="800" height="600" fill="#fff6d6"/>` + lavaL(0, 10, 1, t) + [0, 1, 2, 3].map(i => out([-220, 210, -190, 230][i], [-90, -110, 130, 110][i], "✦", 60 + Math.sin(t * 6 + i) * 14, GOLD)).join(""), pr(t, wt(86) - .2, .35));
  return s;
});
for (let k = 0; k < 6; k++) cue(wt(66) + .3 + k * .55, "splash", .15); cue(wt(86) - .2, "chime", .6, 0, 1568);
// 6 — "Não tem como o Senhor me dar?" → o marido no sofá
const sala = () => BG("#d8e0d2", "#a8845a") + R(560, 1020, 560, 330, "#7a4e6a", 40, 9) + R(520, 1180, 130, 230, "#8a5a78", 34, 9) + R(1010, 1180, 130, 230, "#8a5a78", 34, 9) + R(660, 480, 300, 220, "#efe5d3", 8, 9) + P("M700 660 L780 560 L840 620 L900 540 L940 660", "none", 7);
scene(wt(88), wt(102), (t, lt) => {
  const ask = t >= wt(95);
  let s = sala() + marido(t, { x: 820, y: 1500, s: .82, sit: true, armPts: POSE.chest, arm2: "chest", look: ask ? [-9, 0] : [0, 10], brow: ask ? 1 : .2, blink: ask ? false : blinkAt(t) });
  s += G("translate(820 1250)", R(-150, -90, 300, 190, "#f7f3e6", 4, 7) + txt(0, -45, "NOTÍCIAS", "blk", 40, INK) + P("M-120 -20 L120 -20 M-120 10 L120 10 M-120 40 L60 40", "none", 5));
  s += mulher(t, { x: 290, y: 1650, s: .88, flip: true, m: talk(t), look: [-8, 0], brow: .8, sad: .3, arm: ask ? "open" : "down", armPts: armPose("down", "open", ease(pr(t, wt(95), .3))) }) + dishes(80, 1500, 9, Math.sin(t * 5));
  return s + (ask ? balloonText(360, 520, 580, 200, ["Me dá uma", "lava-louça?"], pr(t, wt(95), .3), 66) : "");
});
cue(wt(95), "pop", .6);
// 7 — "Pede para Deus, filha. Você tá pedindo pra mim. Pedindo errado." (carta devolvida)
scene(wt(102), wt(113), (t, lt) => {
  const e = t >= wt(111);
  let s = sala() + presence(560, 110, .75, t) + marido(t, { x: 800, y: 1660, s: .92, m: talk(t), arm: "up", armPts: armPose("down", "up", ease(pr(lt, 0, .35))), look: e ? [-9, 0] : [-4, -12], brow: .8, smirk: 1 });
  s += mulher(t, { x: 280, y: 1660, s: .86, look: t >= wt(107) && !e ? [9, 0] : [4, -12], brow: 1, m: 0 });
  s += G(`translate(540 1130) rotate(-6)`, R(-190, -115, 380, 230, "#fff", 10, 8) + P("M-190 -115 L0 30 L190 -115", "none", 7) + txt(0, 84, e ? "Para: marido" : "pedido", "bold", 40, INK));
  if (!e) s += P(`M540 960 L540 ${560 + Math.sin(t * 8) * 20} M480 640 L540 560 L600 640`, "none", 34) + P(`M540 960 L540 ${560 + Math.sin(t * 8) * 20} M480 640 L540 560 L600 640`, "none", 20, `stroke="${GOLD}"`);
  return s + stamp(540, 1130, wt(111), t, "ERRADO");
});
cue(wt(102), "flip", .8); cue(wt(111), "thud", 1);
// 8 — "Quantas vezes você já pediu pra mim? Duzentas."
scene(wt(113), wt(121), (t, lt) => {
  const n = Math.min(200, Math.floor(200 * Math.pow(pr(t, wt(113), wt(120) - wt(113)), 1.6))), f = t >= wt(120);
  let s = `<rect width="1080" height="1920" fill="#2b2829"/>`;
  for (let i = 0; i < n / 5; i++) s += G(`translate(${70 + (i % 8) * 134} ${980 + Math.floor(i / 8) * 105}) rotate(${(rnd(i) - .5) * 24}) scale(.3)`, R(-190, -115, 380, 230, "#fff", 10, 12) + P("M-190 -115 L0 30 L190 -115", "none", 12));
  s += txt(540, 330, "PEDIDOS AO MARIDO", "blk", 70, "#fff") + G(`translate(540 640) scale(${f ? 1 + .15 * (1 - pr(t, wt(120), .3)) : 1})`, R(-330, -190, 660, 330, "#111", 30, 10, `stroke="${GOLD}"`) + txt(0, 70, String(n), "blk", 260, f ? "#ff6a5a" : GOLD));
  return s;
});
for (let k = 0; k < 14; k++) cue(wt(113) + k * .165, "tick", .7); cue(wt(120), "coin", 1); cue(wt(120) + .05, "thud", .7);
// 9 — "Se tivesse pedido uma vez pra Deus, Ele já tinha dado." (desce a lava-louça)
scene(wt(121), CTA, (t, lt) => {
  const k = ease(pr(t, wt(126), 1.0)), y = lerp(-300, 1080, k), up = k > .9;
  let s = kitchen() + presence(540, 60, 1, t) + `<path d="M380 0 L700 0 L860 1500 L220 1500 Z" fill="url(#beam)" opacity=".7"/>`;
  s += marido(t, { x: 920, y: 1680, s: .8, m: up ? .9 : 0, brow: up ? 1.2 : .4, look: [-8, up ? 0 : -10], blink: false }) + mulher(t, { x: 180, y: 1680, s: .84, grin: up, look: [8, up ? 0 : -12], brow: 1, armPts: up ? POSE.up : POSE.chest, arm2: up ? "up" : "chest", m: 0 });
  s += lavaL(540, y + 180, 1.25, t) + P(`M540 ${y - 60} L540 ${y + 415}`, "none", 34, `stroke="#d23b2f"`) + P(`M540 ${y - 60} q-110 -100 -130 -10 q60 40 130 10 q110 -100 130 -10 q-60 40 -130 10`, "#d23b2f", 8);
  return s + (up ? confetti(t, wt(126) + .9) : "") + (t < wt(126) ? sticker(540, 420, "1 VEZ", -4, pr(t, wt(124), .3)) : "");
});
cue(wt(124), "pop", .6); cue(wt(126), "choir", .7, 0, 2.2); cue(wt(126) + .95, "thud", 1); cue(wt(126) + 1, "chime", .6, 0, 1568);
ctaScene(CTA, FIM, "PEDE", "O que você pede pra todo mundo, menos pra Deus?");
endScene(FIM, DUR);
