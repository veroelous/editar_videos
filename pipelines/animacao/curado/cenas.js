// Nº 34 "Você quer ser curado?" (Largada, João 5) — voz do Short em 1,15x, sem o trecho em que ele se corrige (30,5–40,3 s da fonte).
// Vem antes do "sistema" (nº 36): mesmo paralítico, mesmo tanque. Jesus = luz.
const CTA = 67.0, FIM = 70.0, DUR = 73.3;
CFG = { title: [["Você quer", "blk"], ["ser", "blk"], ["curado?", "em"]], titleEnd: wt(6) - .1, cta: CTA, emph: ["óbvia,", "óbvia", "enfermas,", "curado?", "curado,", "enxergar.", "cego.", "Cego,", "quer?", "38", "acostumei."], shakes: [wt(186)], capY: 1640, noCap: [] };
const cego = (t, o) => { const s = o.s || .85, d = o.flip ? -1 : 1; let c = person(Object.assign({ robe: "#6b7f8a", hair: "none", beard: true, glasses: false, skin: "#b98260", blink: true }, o)); if (!o.ve) c += R(o.x - 92 * s, o.y - 900 * s, 184 * s, 56 * s, "#efe6d2", 10 * s, 6); return c + (o.ve ? "" : P(`M${o.x - d * 205 * s} ${o.y - 545 * s} L${o.x - d * 290 * s} ${o.y}`, "none", 20) + P(`M${o.x - d * 205 * s} ${o.y - 545 * s} L${o.x - d * 290 * s} ${o.y}`, "none", 9, `stroke="#a8743a"`)); };
const senta = (t, x, o = {}) => mat(x, 1560, .9) + paral(t, Object.assign({ x, y: 1540, s: .9, sit: true, armPts: POSE.lap, arm2: "lap" }, o));
// 0 — capa: ele encara a câmera, a luz ao lado
scene(0, wt(6), (t, lt) => cam(540, 1040, 1.18, betesda(t) + presence(900, 760, .7, t) + senta(t, 460, Object.assign({ brow: .4 }, coverFace(t)))) + scrim(.55));
// 1 — "que parece que é óbvia, mas não é tão óbvia assim"
scene(wt(6), wt(17), (t, lt) => {
  const no = t >= wt(13);
  let s = betesda(t) + presence(960, 700, .75, t) + senta(t, 330, { look: [9, -6], brow: no ? 1.2 : .3, smirk: no ? 0 : 1, armPts: no ? POSE.chin : POSE.lap });
  s += balloonText(560, 470, 640, 210, ["Quer ser", "curado?"], pr(lt, .1, .3), 78);
  if (t >= wt(11)) s += sticker(560, 700, "ÓBVIA", -5, pr(t, wt(11), .3)) + (no ? bigX(560, 690, pr(t, wt(13), .2), 110) : "");
  return s;
});
cue(wt(6) + .1, "pop", .6); cue(wt(11), "pop", .5); cue(wt(13), "scratch", .8);
// 2 — "Jesus gosta de fazer essas perguntas... as pessoas enfermas" (fila de doentes, uma pergunta em cada um)
scene(wt(17), wt(41), (t, lt) => {
  const Q = [[150, "#7a5a3a", "bun", "#d9a57e", "faixa"], [410, "#5a6b4a", "none", "#8a5a3a", "muleta"], [670, "#7b4a7a", "curly", "#e9b98f", "termo"], [930, "#8a6a3a", "slick", "#c98f6a", "braco"]];
  const lx = lerp(-150, 1230, pr(t, wt(17), wt(41) - wt(17) - .4));
  let s = betesda(t) + presence(lx, 600, .55, t);
  Q.forEach(([x, c, h, sk, p], i) => {
    const y = 1640, S = .78, on = lx > x - 40;
    s += person({ x, y, s: S, robe: c, hair: h, skin: sk, glasses: false, brow: on ? 1 : 0, sad: on ? 0 : .8, look: [clamp((lx - x) / 50, -9, 9), -8], blush: p === "termo", blink: blinkAt(t, i), armPts: p === "braco" ? POSE.chest : POSE.down });
    if (p === "faixa") s += R(x - 88, y - 762, 176, 36, "#fff", 8, 6);
    if (p === "muleta") s += P(`M${x - 105} ${y - 330} L${x - 130} ${y} M${x - 130} ${y - 560} L${x - 80} ${y - 560} M${x - 105} ${y - 560} L${x - 105} ${y - 330}`, "none", 20) + P(`M${x - 105} ${y - 330} L${x - 130} ${y} M${x - 130} ${y - 560} L${x - 80} ${y - 560} M${x - 105} ${y - 560} L${x - 105} ${y - 330}`, "none", 9, `stroke="#a8743a"`);
    if (p === "termo") s += P(`M${x + 14} ${y - 612} L${x + 110} ${y - 660}`, "none", 20) + P(`M${x + 14} ${y - 612} L${x + 110} ${y - 660}`, "none", 9, `stroke="#fff"`) + C(x + 110, y - 660, 13, "#d23b2f", 5);
    if (p === "braco") s += P(`M${x - 90} ${y - 545} L${x + 40} ${y - 520} L${x + 20} ${y - 420} L${x - 110} ${y - 440} Z M${x - 90} ${y - 545} L${x + 20} ${y - 600}`, "#fff", 7);
    if (on) s += qmark(x, 800 + Math.sin(t * 3 + i) * 10, .8 * back(clamp((lx - x + 40) / 90, 0, 1)), i % 2 ? 8 : -8);
  });
  return s;
});
[.17, .36, .55, .74].forEach((k, i) => cue(wt(17) + k * 7.1, "pop", .55, 0, 700 + i * 120));
// 3 — "Ele pergunta para o enfermo: você quer ser curado?"
scene(wt(41), wt(50), (t, lt) => cam(540, 1060, 1.12 + lt * .02, betesda(t) + presence(880, 720, .95, t) + senta(t, 400, { look: [9, -7], brow: 1.1, blink: false })) + (t >= wt(46) ? balloonText(540, 380, 860, 240, ["Você quer", "ser curado?"], pr(t, wt(46), .3), 96) : ""));
cue(wt(46), "chime", .5, 0, 1046);
// 4 — "ele já perguntou isso para outros... pro cego. O que você quer?" (o cego responde para o lado errado)
const estrada = t => `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + cloud(260, 420, .9) + R(620, 760, 300, 600, "#e2cfa4", 0, 8) + R(700, 1040, 130, 320, "#6b4a2f", 60, 8) + R(-80, 880, 380, 500, "#d8c08e", 0, 8) + R(40, 980, 90, 120, "#5a4632", 8, 7) + P("M-600 1360 L1680 1360 L1680 2400 L-600 2400 Z", "#d9b983", 8);
scene(wt(50), wt(79), (t, lt) => {
  const q = t >= wt(65), alvo = t >= wt(74);
  let s = estrada(t) + presence(910, 760, ease(pr(t, wt(60), 1)) * .85, t);
  s += cego(t, { x: 430, y: 1660, s: .92, brow: q ? 1 : .2, flip: alvo, m: alvo ? 0 : q ? talk(t) : 0, armPts: [[-190, -580], [-205, -545]], arm2: q && !alvo ? "open" : "down" });
  if (q) s += balloonText(640, 480, 700, 220, alvo ? ["O que você quer,", "cego?"] : ["O que", "você quer?"], pr(t, wt(alvo ? 74 : 65), .25), 74);
  if (t >= wt(68) && !alvo) s += out(150, 820, "?", 170, GOLD);
  return s;
});
for (let k = 0; k < 4; k++) cue(wt(52) + k * .7, "click", .8); cue(wt(65), "chime", .4, 0, 1046); cue(wt(74), "pop", .6);
// 5 — "Parece uma pergunta óbvia... Ah, eu quero enxergar."
scene(wt(79), wt(94), (t, lt) => {
  const r = t >= wt(89), v = t >= wt(92) + .05;
  let s = estrada(t) + presence(930, 760, .95, t) + cego(t, { x: 430, y: 1660, s: .92, flip: true, ve: v, blink: v ? false : true, look: v ? [-9, -4] : [0, 0], grin: v, brow: v ? 1.2 : .8, m: r && !v ? talk(t) : 0, armPts: v ? POSE.up : [[-190, -580], [-205, -545]], arm2: v ? "up" : "open" });
  if (!r && t >= wt(82)) s += sticker(500, 420, "ÓBVIO, NÉ?", -4, pr(t, wt(82), .3), "#fff", 76);
  if (r) s += balloonText(420, 480, 720, 210, ["Eu quero", "enxergar!"], pr(t, wt(89), .25), 84);
  return s + (v ? flash(t, wt(92) + .05) : "");
});
cue(wt(82), "pop", .5); cue(wt(89), "pop", .7); cue(wt(92) + .05, "chime", .7, 0, 1568);
// 6 — "Mas ele pergunta pra nós isso: ô Zé, o que você quer, Zé?" (a luz sai da geladeira)
scene(wt(94), wt(106), (t, lt) => {
  const z = t >= wt(99) - .1, k = ease(pr(t, wt(97), .4));
  let s = BG("#c9d3d8", "#8a7a6a") + R(560, 520, 420, 880, "#7f8a92", 24, 9) + `<g opacity="${k}">` + R(585, 545, 370, 830, "#fffbe8", 14, 6) + presence(770, 900, .8, t) + `</g>` + (k < .5 ? R(590, 545, 360, 830, "#e6ebef", 18, 7) + P("M620 850 L620 1050", "none", 16) : R(975, 545, 90, 830, "#e6ebef", 10, 7));
  s += [660, 880].map(y => k > .5 ? P(`M600 ${y + 120} L940 ${y + 120}`, "none", 6, `opacity=".4"`) : "").join("") + person({ x: 300, y: 1660, s: .92, shirt: "#e8b04a", hair: "slick", glasses: false, skin: "#e9b98f", pants: "#6fa0c9", look: z ? [9, -4] : [7, 4], brow: z ? 1.3 : .2, blink: z ? false : blinkAt(t), armPts: POSE.down, arm2: z ? "up" : "open", sweat: z });
  return s + (z ? balloonText(420, 400, 640, 220, t >= wt(101) ? ["O que você", "quer, Zé?"] : ["Ô, Zé!"], pr(t, wt(t >= wt(101) ? 101 : 99) - .1, .25), 88) : "");
});
cue(wt(97), "click", 1); cue(wt(97) + .05, "choir", .45, 0, 1.4); cue(wt(99) - .1, "pop", .7); cue(wt(101) - .1, "pop", .6);
// 7 — "Pergunta pra Rose... pra mim, pra Esther: Manuel, Rose, Esther, o que você quer?"
scene(wt(106), wt(130), (t, lt) => {
  const on = [t >= wt(119), t >= wt(109), t >= wt(117)], all = t >= wt(122);
  let s = `<rect width="1080" height="1920" fill="#2b2829"/>`;
  const cols = ["#a9c6b4", "#f0c9a0", "#b9c4ea"];
  [0, 1, 2].forEach(i => {
    const x = i * 360, a = on[i] || all; s += `<clipPath id="q${i}"><rect x="${x + 8}" y="0" width="344" height="1920"/></clipPath><g clip-path="url(#q${i})">` + `<rect x="${x}" y="0" width="360" height="1920" fill="${a ? cols[i] : "#4a4648"}"/>` + (a ? presence(x + 180, 330, .4, t) : "");
    const o = { x: x + 180, y: 1700, s: .88, look: a ? [0, -11] : [0, 0], brow: a ? 1 : 0, m: 0 };
    s += (i === 0 ? manoel(t, Object.assign({ mic: false }, o)) : i === 1 ? mulher(t, Object.assign({ shirt: "#d23b2f", skin: "#e9b98f" }, o)) : mulher(t, Object.assign({ shirt: "#7a4fa8", hair: "curly", skin: "#c98f6a" }, o))) + `</g>`;
    if (a) s += qmark(x + 180, 740 + Math.sin(t * 4 + i) * 10, all ? 1.1 : .85, i % 2 ? 8 : -8);
  });
  return s + (all ? out(540, 480, "O que você quer?", 108) : "");
});
cue(wt(109), "pop", .7, 0, 600); cue(wt(117), "pop", .7, 0, 760); cue(wt(119), "pop", .7, 0, 900); cue(wt(122), "chime", .5, 0, 1318);
// 8 — "aproveitar essa chance... eu quero ser curado, eu quero isso, eu quero aquilo" (a lista desenrola)
scene(wt(130), wt(158), (t, lt) => {
  const L = [["ser curado", 148], ["isso", 152], ["aquilo", 155], ["e aquilo outro", 157], ["e mais isso", 157], ["e…", 157]], n = L.filter(([, i], j) => t >= wt(i) + (j > 3 ? (j - 3) * .25 : 0)).length, h = 180 + n * 130;
  let s = BG("#e9dcc6", "#9b7653") + presence(960, 200, .8, t) + cara(t, { x: 220, y: 1680, s: .92, look: n ? [8, -8] : [9, -10], brow: 1, grin: n > 2, m: n && n < 3 ? talk(t) : 0, armPts: POSE.down, arm2: n ? "show" : "chin", blink: blinkAt(t) });
  if (t >= wt(135)) s += G(`translate(690 ${470}) scale(${back(pr(t, wt(135), .35))} 1)`, R(-270, 0, 540, h, "#fffdf4", 6, 8) + E(0, 0, 285, 34, "#efe6d2", 8) + E(0, h, 285, 34, "#efe6d2", 8) + txt(0, 120, "EU QUERO:", "blk", 66, "#d23b2f") + L.slice(0, n).map(([w], i) => `<text x="-225" y="${225 + i * 130}" class="bold" font-size="56" fill="${INK}">☐ ${w}</text>`).join(""));
  return s;
});
cue(wt(135), "flip", .9); [148, 152, 155].forEach(i => cue(wt(i), "pop", .6)); [0, .25, .5].forEach(d => cue(wt(157) + d, "type", 1));
// 9 — "ele pergunta, e a gente não sabe... não sei mais nem o que eu quero" (papel em branco)
scene(wt(158), wt(178), (t, lt) => {
  const b = t >= wt(164);
  let s = BG("#e9dcc6", "#9b7653") + presence(960, 200, .8, t) + balloonText(420, 330, 620, 200, ["O que você quer?"], pr(t, wt(163) - .1, .25), 66) + cara(t, { x: 260, y: 1680, s: .95, look: b ? [0, 0] : [8, -9], brow: b ? 1.3 : .5, sad: b ? .8 : 0, sweat: b, m: t >= wt(169) ? talk(t) * .6 : 0, armPts: b ? POSE.scratch : POSE.down, arm: "scratch", arm2: b ? "shrug" : "down", blink: b ? (t % 1.3) > 1.15 : blinkAt(t) });
  s += G("translate(760 1010) rotate(3)", R(-230, -300, 460, 600, "#fffdf4", 6, 8) + txt(0, -190, "EU QUERO:", "blk", 62, "#d23b2f") + [0, 1, 2, 3].map(i => P(`M-170 ${-70 + i * 95} L170 ${-70 + i * 95}`, "none", 4, `stroke="#c9c2b6"`)).join("") + (b ? out(0, 130, "…", 200, GOLD) : ""));
  return s + (t >= wt(173) ? cricket(740, 1470, t) : "");
});
cue(wt(163) - .1, "pop", .5); cue(wt(164), "boing", .5); cue(wt(173), "cricket", .7);
// 10 — "Eu já tô 38 anos assim, já até acostumei." (o tanque virou a sala dele)
scene(wt(178), CTA, (t, lt) => {
  const a = t >= wt(184), k = i => back(pr(t, wt(183) + i * .13, .3)), it = (i, x, y, g) => t >= wt(183) + i * .13 ? G(`translate(${x} ${y}) scale(${k(i)})`, g) : "";
  let s = betesda(t);
  for (let i = 0; i < 38; i++) { const g = Math.floor(i / 5), j = i % 5, bx = 60 + g * 122, by = 300; if (i / 38 > pr(t, wt(178), 1.1)) break; s += j < 4 ? P(`M${bx + j * 17} ${by} l0 84`, "none", 9) : P(`M${bx - 12} ${by + 66} l78 -50`, "none", 9); }
  s += it(0, 540, 1570, E(0, 0, 520, 70, "#a5473a", 8) + E(0, 0, 430, 50, "#d98a5a", 5));
  s += it(1, 900, 1500, P("M-50 0 L-36 90 L36 90 L50 0 Z", "#c9763a", 7) + leaf(0, 0, 1.5, -60) + leaf(0, 0, 1.4, -110) + leaf(0, 0, 1.3, -20));
  s += it(2, 170, 1330, R(-10, 0, 20, 230, "#3a3d44", 4, 6) + P("M-80 10 L-44 -110 L44 -110 L80 10 Z", GOLD, 8));
  s += it(3, 850, 720, R(-170, -100, 340, 200, "#8a5a3a", 8, 9) + R(-148, -78, 296, 156, "#fdf8ea", 4, 5) + txt(0, -10, "LAR", "blk", 52, INK) + txt(0, 48, "doce tanque", "em", 60, "#b9842c", `style="font-size:62px;fill:#a5473a"`));
  s += senta(t, 520, { look: [0, 0], smile: a ? 1 : 0, brow: a ? .3 : .6, blink: blinkAt(t), armPts: a ? [[-215, -560], [-190, -690]] : POSE.lap, arm2: "lap", sad: a ? 0 : .5 });
  s += it(4, 352, 1130, R(-46, -44, 80, 80, "#fff", 10, 7) + P("M34 -26 Q74 -20 34 20", "none", 9) + P(`M-20 -60 q-14 -24 0 -44 M10 -60 q-14 -24 0 -44`, "none", 6, `stroke="#fff"`));
  s += it(5, 520, 1555, R(-150, -34, 110, 56, "#e88aa0", 26, 7) + R(40, -34, 110, 56, "#e88aa0", 26, 7));
  return s + (t < wt(183) ? sticker(540, 560, "38 ANOS", -4, pr(t, wt(181), .3)) : "");
});
for (let k = 0; k < 9; k++) cue(wt(178) + k * .12, "tick", .6); for (let i = 0; i < 6; i++) cue(wt(183) + i * .13, "pop", .5, 0, 500 + i * 90); cue(wt(186) + .3, "gulp", .6);
ctaScene(CTA, FIM, "QUERO", "O que você quer que Jesus faça?");
endScene(FIM, DUR, "o vídeo", "completo");
