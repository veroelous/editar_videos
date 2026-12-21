// Desenho do LARGADA_CORTE_09 "Deus pode estar te tirando do sistema" (reunião online, Betesda / João 5) — voz do Manoel, 1,15x,
// sem os 8 s de silêncio do meio (ele pensando). wt(i) = palavra i (ver palavras.txt).
// Personagens: o paralítico de Betesda, o anjo, a multidão do tanque e "a gente" (um rapaz de hoje numa fila de senha).
// Jesus/Deus = luz dourada (regra: nunca desenhar Jesus como figura). Manoel não aparece: a voz dele é o narrador.
const CTA = 63.45, FIM = 66.45, DUR = 69.7;
CFG = { title: [["Deus pode estar", "blk"], ["te tirando do", "blk"], ["sistema.", "em"]], titleEnd: wt(5) - .1, cta: CTA,
        emph: ["sistema.", "sistema,", "sistema", "dependência", "curado.", "curado?", "anjo", "primeiro", "sensibilidade", "filho,", "poder", "assim", "milagre?"],
        shakes: [56.5], capY: 1640, noCap: [] };

// ------------------------------------------------------------ personagens
const PAR = { robe: "#b9925e", pants: "#9a7448", hair: "curly", beard: true, glasses: false, skin: "#c98f6a" };
const paral = (t, o) => person(Object.assign({ blink: blinkAt(t, .4) }, PAR, o));
const cara = (t, o) => person(Object.assign({ shirt: "#2b6bfb", hair: "slick", glasses: false, skin: "#e9b98f", pants: "#2f3a4a", blink: blinkAt(t, 1.1) }, o));
const talk = t => (Math.sin(t * 15) > .2 ? .45 : 0);   // boca mexendo (sem a voz dele)
const pray = { armPts: POSE.chest, arm2: "chest" };
function mat(x, y, s = 1) { return G(`translate(${x} ${y}) scale(${s})`, R(-270, -30, 540, 56, "#d9c08a", 14, 6) + P("M-200 -30 L-200 26 M-120 -30 L-120 26 M120 -30 L120 26 M200 -30 L200 26", "none", 4, `stroke="#a8763a"`)); }

// ------------------------------------------------------------ cenários
function colonnade(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="1500" fill="url(#dawn)"/>` + cloud(820, 120, .6);
  s += R(-120, 150, 1320, 100, "#d8c39a", 0, 7);
  for (let i = 0; i < 6; i++) { const x = 40 + i * 200; s += R(x - 34, 270, 68, 650, "#efe3c8", 4, 6) + R(x - 52, 240, 104, 34, "#e2d2ad", 6, 6) + R(x - 52, 905, 104, 30, "#e2d2ad", 6, 6); }
  return s;
}
function pool(t, stir = 0) {
  let s = `<rect x="-600" y="935" width="2280" height="70" fill="#cdb48a"/>` + P("M-600 935 L1680 935", "none", 6);
  s += `<rect x="-600" y="1005" width="2280" height="290" fill="url(#sea)"/>` + P("M-600 1005 L1680 1005", "none", 7);
  for (let i = 0; i < 6; i++) { const y = 1040 + i * 42, x = ((i * 237 + t * 40) % 1300) - 150; s += P(`M${x} ${y} q30 -14 60 0 q30 -14 60 0`, "none", 5, `stroke="#cfe8f2"`); }
  if (stir > 0) for (let i = 0; i < 4; i++) { const r = 60 + i * 70, a = t * 420 * (i % 2 ? -1 : 1); s += G(`translate(540 1150) rotate(${a}) scale(1 .32)`, P(`M${-r} 0 A${r} ${r} 0 1 1 ${r * .7} ${r * .7}`, "none", 9, `stroke="#e8f6fb" opacity="${stir}"`)); }
  s += `<rect x="-600" y="1295" width="2280" height="1200" fill="#d9c49c"/>` + P("M-600 1295 L1680 1295", "none", 7);
  for (let i = 0; i < 7; i++) s += P(`M${-40 + i * 190} 1295 L${-160 + i * 230} 2400`, "none", 3, `opacity=".35"`);
  return s;
}
const betesda = (t, stir = 0) => colonnade(t) + pool(t, stir);
function presence(x, y, k, t) {   // a luz de Jesus (sem figura)
  if (k <= 0) return "";
  let s = "";
  for (let i = 0; i < 12; i++) s += G(`translate(${x} ${y}) rotate(${t * 8 + i * 30})`, `<path d="M-26 0 L26 0 L70 -1100 L-70 -1100 Z" fill="#fff3c8" opacity="${.22 * k}"/>`);
  return s + `<circle cx="${x}" cy="${y}" r="${520 * k}" fill="url(#glow)"/>` + C(x, y, 120 * k, "#fffaf0", 0, `opacity="${k}"`);
}
function poster(x, y, s, k, xs = []) {   // a "regra" do tanque: 3 passos (k = quantos já apareceram)
  let c = R(-400, -330, 800, 660, "#fbf6e8", 24, 8) + R(-400, -330, 800, 130, "#2b2829", 24, 8) + txt(0, -245, "SISTEMA DE CURA", "blk", 60, GOLD);
  ["Ficar perto do poço", "Esperar o anjo agitar", "Pular primeiro na água"].forEach((l, i) => {
    const kk = clamp(k - i, 0, 1), yy = -110 + i * 160; if (kk <= 0) return;
    c += G(`translate(-310 ${yy}) scale(${back(kk)})`, C(0, 0, 50, GOLD, 7) + txt(0, 22, String(i + 1), "blk", 62, INK));
    c += `<text x="-230" y="${yy + 17}" class="bold" font-size="47" fill="${INK}" opacity="${clamp(kk * 2, 0, 1)}">${l}</text>`;
    if (xs[i] > 0) c += P(`M-380 ${yy} L${-380 + 760 * ease(xs[i])} ${yy + 8}`, "none", 30) + P(`M-380 ${yy} L${-380 + 760 * ease(xs[i])} ${yy + 8}`, "none", 16, `stroke="#d22d2d"`);
  });
  return G(`translate(${x} ${y}) scale(${s})`, c);
}
function stepTag(n, str, k) { return G(`translate(540 330) scale(${back(k)})`, R(-470, -80, 940, 160, "#2b2829", 80, 8) + C(-385, 0, 58, GOLD, 7) + txt(-385, 24, String(n), "blk", 70, INK) + txt(50, 26, str, "blk", 64, "#fff")); }
function office(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#e4e7ec"/>` + `<rect x="-600" y="1380" width="2280" height="1200" fill="#aab3bf"/>` + P("M-600 1380 L1680 1380", "none", 7);
  for (let i = 0; i < 8; i++) s += P(`M${-100 + i * 180} 1380 L${-300 + i * 240} 2400`, "none", 3, `opacity=".3"`);
  s += R(560, 230, 440, 230, "#1d1a17", 18, 8) + txt(780, 315, "SENHA", "bold", 44, "#ff6a5a") + txt(780, 420, "001", "blk", 110, "#ff6a5a");
  s += R(700, 900, 420, 480, "#2b6bfb", 10, 8) + R(700, 860, 420, 60, "#1f4fc0", 6, 8) + txt(910, 1080, "SISTEMA", "blk", 62, "#fff");
  return s;
}
function chain(x0, y0, x1, y1, n = 12) {
  let s = ""; const a = Math.atan2(y1 - y0, x1 - x0) * 180 / Math.PI;
  for (let i = 0; i <= n; i++) { const k = i / n; s += G(`translate(${lerp(x0, x1, k)} ${lerp(y0, y1, k)}) rotate(${a + (i % 2) * 90})`, E(0, 0, 26, 14, "none", 9, `stroke="#8a8f96"`)); }
  return s;
}
function angel(x, y, s, t, stir) {
  const fl = Math.sin(t * 9) * 12;
  let w = G(`rotate(${-20 + fl})`, E(-200, -700, 170, 70, "#fff", 7)) + G(`rotate(${20 - fl})`, E(200, -700, 170, 70, "#fff", 7));
  w += person({ robe: "#f6f2e8", hair: "bun", glasses: false, skin: "#f1c9a5", smile: 1, brow: .4, blink: blinkAt(t, .9), armPts: [[-150, -560], [-120, -430]], look: [0, 6] });
  // batedeira de bolo na mão (agitar a água)
  const sp = stir ? Math.sin(t * 30) * 40 : 0;
  w += P(`M-120 -430 L${-120 + sp * .2} -120`, "none", 26) + P(`M-120 -430 L${-120 + sp * .2} -120`, "none", 12, `stroke="#d23b2f"`);
  w += G(`translate(${-120 + sp * .2} -10)`, E(0, 0, 80 + sp * .4, 120, "none", 9, `stroke="#9aa0a6"`) + E(0, 0, 34, 120, "none", 9, `stroke="#9aa0a6"`) + E(0, 0, 80 + sp * .4, 120, "none", 3) );
  w += E(0, -1000, 90, 24, "none", 10, `stroke="${GOLD}"`);
  return G(`translate(${x} ${y}) scale(${s})`, w);
}
function slingshot(x, y, s, pull, inner) {
  const arm = (dx) => P(`M0 -260 Q${dx * .4} -420 ${dx} -640`, "none", 58) + P(`M0 -260 Q${dx * .4} -420 ${dx} -640`, "none", 40, `stroke="#a8743a"`);
  let c = P("M-28 0 L-28 -280 L28 -280 L28 0 Z", "#8a5a2a", 7) + arm(-260) + arm(260);
  const py = -470 + pull * 170;
  c += G(`translate(0 ${py})`, inner);
  c += P(`M-260 -640 L-120 ${py + 10} M260 -640 L120 ${py + 10}`, "none", 22) + P(`M-260 -640 L-120 ${py + 10} M260 -640 L120 ${py + 10}`, "none", 12, `stroke="#d23b2f"`);
  c += P(`M-140 ${py - 10} Q0 ${py + 70} 140 ${py - 10} L140 ${py + 20} Q0 ${py + 100} -140 ${py + 20} Z`, "#6b4a2f", 6);
  return G(`translate(${x} ${y}) scale(${s})`, c);
}
function exitSign(x, y, k) {
  return G(`translate(${x} ${y}) scale(${back(k)})`, R(-250, -80, 500, 160, "#1f9a4a", 16, 8) + txt(-15, 28, "SAÍDA", "blk", 80, "#fff") + P("M150 0 L220 0 M190 -30 L222 0 L190 30", "none", 14, `stroke="#fff"`) +
    C(-185, -36, 14, "#fff", 0) + P("M-185 -18 L-195 20 M-195 0 L-165 -6 M-190 -10 L-215 8 M-195 20 L-175 44 M-195 20 L-215 46", "none", 9, `stroke="#fff"`));
}
function flash(t, t0) { const k = pr(t, t0, .6); return k > 0 && k < 1 ? `<rect x="-600" y="-400" width="2280" height="2800" fill="#fffbe8" opacity="${1 - k}"/>` : ""; }
function confetti(t, t0) {
  if (t < t0) return ""; let s = "";
  for (let i = 0; i < 26; i++) { const lt = t - t0, x = rnd(i) * 1080, y = -50 + lt * (300 + rnd(i * 3) * 300) + rnd(i * 5) * 200, a = lt * 300 + i * 40;
    s += G(`translate(${x} ${y}) rotate(${a})`, R(-14, -8, 28, 16, ["#F2C766", "#2b6bfb", "#d23b2f", "#5aa05a"][i % 4], 3, 3)); }
  return s;
}

// ------------------------------------------------------------ cenas
// 0 — capa: o paralítico no tanque de Betesda, sério olhando para a câmera, a "regra" pendurada na coluna, título completo
scene(0, wt(5), (t, lt) => {
  let w = betesda(t) + mat(470, 1560, .95);
  w += paral(t, Object.assign({ x: 470, y: 1540, s: .95, sit: true, brow: .3, look: [0, 0], armPts: POSE.lap, arm2: "lap" }, coverFace(t)));
  for (let i = 0; i < 6; i++) w += P(`M${215 + i * 14} 790 l0 70`, "none", 6, `opacity=".7"`);   // risquinhos de tempo na coluna
  return cam(540, 1040, 1.18, w) + scrim(.55);
});
// 1 — "para participar de um sistema": a gente, hoje, rezando por um lugar melhor na fila da senha
scene(wt(5), wt(10), (t, lt) => {
  let s = office(t);
  [[640, "#c9785a", "curly"], [500, "#55605a", "bun"], [360, "#7a6a5a", "none"]].forEach(([x, c, h], i) => s += person({ x, y: 1600, s: .62, shirt: c, hair: h, glasses: false, skin: ["#c98f6a", "#e9b98f", "#8a5a3a"][i], look: [8, 0], blink: blinkAt(t, i), m: 0, arm: "phone", phone: i === 1 }));
  s += cara(t, Object.assign({ x: 170, y: 1640, s: .62, sit: true, look: [3, -8], brow: .8, sad: .4 }, pray));
  s += G(`translate(170 1120)`, R(-34, -20, 68, 90, "#fff", 6, 5) + txt(0, 40, "38", "blk", 34, "#d23b2f"));
  if (t >= wt(6)) s += bubble(330, 560, 260, 150, txt(0, -20, "Senhor,", "med", 44, INK) + txt(0, 40, "me põe na frente!", "bold", 40, INK), pr(t, wt(6), .3));
  return s;
});
cue(wt(6), "pop", .6);
// 2 — "enquanto Ele está nos tirando da dependência daquele sistema": a luz puxa ele para cima, ele se agarra à corrente
scene(wt(10), wt(19), (t, lt) => {
  const up = ease(pr(t, wt(13), 1.6)), gx = 300, gy = lerp(1640, 1150, up);
  let s = office(t) + presence(300, -120, pr(t, wt(10), .8), t);
  s += `<path d="M150 -200 L450 -200 L${gx + 230} ${gy} L${gx - 230} ${gy} Z" fill="url(#beam)" opacity="${.7 * pr(t, wt(10), .6)}"/>`;
  s += chain(gx + 30, gy - 330 * .62, 700, 1180, 14);
  s += cara(t, { x: gx, y: gy + Math.sin(t * 3) * 10 * up, s: .62, armPts: [[-170, -560], [-60, -400]], arm2: "open", look: [9, 6], brow: up > .1 ? 1 : .6, sad: up > .1 ? .5 : 0, sweat: up > .2 });
  if (t >= wt(16)) s += sticker(820, 1500, "DEPENDÊNCIA", 6, pr(t, wt(16), .3), "#fff", 62);
  return s;
});
cue(wt(10), "choir", .5, 0, 1.6); cue(wt(16), "pop", .6);
// 3 — "Deixa eu explicar isso aqui." → quadro: João 5, o tanque de Betesda
scene(wt(19), wt(24), (t, lt) => blackboard(t, chalk(540, 500, "JOÃO 5", 150, pr(lt, .1, .5)) + chalk(540, 680, "o tanque de Betesda", 72, pr(lt, .6, .9))));
for (let k = 0; k < 6; k++) cue(wt(19) + .12 + k * .22, "chalk", .5);
// 4 — "O aleijado ... tentou argumentar com Jesus Cristo sobre o sistema"
scene(wt(24), wt(41), (t, lt) => {
  const L = pr(t, wt(35) - .3, 1.0);
  let s = betesda(t) + presence(1000, 520, L, t) + mat(330, 1560, .85);
  const argue = t >= wt(33);
  s += paral(t, { x: 330, y: 1540, s: .85, sit: true, m: argue ? talk(t) : 0, brow: argue ? .9 : .3, look: argue ? [9, -6] : [0, 0],
    armPts: argue ? armPose("open", "point", (Math.sin(t * 5) + 1) / 2) : POSE.lap, arm: argue ? "point" : "lap", arm2: "lap", flip: false });
  if (argue) s += bubble(640, 640, 280, 210, poster(0, 0, .55, 3), pr(t, wt(33), .35));
  return s;
});
cue(wt(33), "pop", .6); cue(wt(36), "chime", .35, 0, 1046);
// 5 — "Qual era o sistema, o processo para ser curado?" → cai a placa
scene(wt(41), wt(50), (t, lt) => {
  const d = back(pr(lt, .1, .5));
  let s = betesda(t) + `<rect x="-600" y="-400" width="2280" height="2800" fill="#000" opacity=".3"/>`;
  s += G(`translate(0 ${(1 - d) * -900})`, P("M300 0 L330 430 M780 0 L750 430", "none", 8) + poster(540, 760, 1.0, 0));
  if (t >= wt(49)) s += qmark(540, 1010, 1.2, 8);
  return s;
});
cue(wt(41) + .35, "thud", .9); cue(wt(49), "boing", .5);
// 6 — "Eu fico aqui perto do poço. Número um, tem que ficar perto do poço." (ele se arrasta até a beira)
scene(wt(50), wt(64), (t, lt) => {
  const k = ease(pr(t, wt(50), 2.2)), x = lerp(120, 560, k), dr = k < 1 ? Math.sin(t * 10) * 8 : 0;
  let s = betesda(t) + mat(lerp(120, 560, k) - 60, 1560, .85);
  s += paral(t, { x: x + dr, y: 1540, s: .85, sit: true, armPts: k < 1 ? armPose("point", "open", (Math.sin(t * 8) + 1) / 2) : POSE.lap, arm2: "lap", look: [8, -10], brow: .7, sweat: k < 1 });
  if (t >= wt(56)) s += stepTag(1, "PERTO DO POÇO", pr(t, wt(56), .3));
  return s;
});
cue(wt(56), "pop", .7); for (let k = 0; k < 5; k++) cue(wt(50) + .2 + k * .4, "scratch", .25);
// 7 — "Número dois, tem que esperar o anjo vir e agitar a água." (anjo com batedeira)
scene(wt(64), wt(76), (t, lt) => {
  const st = t >= wt(73), dn = ease(pr(t, wt(70) - .3, .9));
  let s = betesda(t, st ? pr(t, wt(73), .4) : 0);
  s += angel(560, lerp(-200, 1170, dn), .74, t, st);
  if (st) for (let i = 0; i < 8; i++) { const a = t * 6 + i; s += C(540 + Math.cos(a) * (160 + i * 18), 1120 + Math.sin(a) * 40, 14, "#e8f6fb", 4); }
  s += mat(160, 1560, .75) + paral(t, { x: 160, y: 1540, s: .75, sit: true, armPts: POSE.lap, arm2: "lap", look: [8, -10], brow: .9 });
  s += stepTag(2, "O ANJO AGITA A ÁGUA", 1);
  return s;
});
cue(wt(64), "pop", .7); cue(wt(70), "chime", .45, 0, 1568); cue(wt(73), "splash", .6); cue(wt(73) + .4, "splash", .4);
// 8 — "Número três, o primeiro que pular na água vai ser curado." (corrida: muleta, gesso, todo mundo pula; ele fica)
const RUN = [["#d23b2f", "none", "#e9b98f", "crutch"], ["#2b6bfb", "curly", "#8a5a3a", "cast"], ["#e8b04a", "bun", "#c98f6a", ""], ["#5aa05a", "slick", "#f1c9a5", "band"]];
scene(wt(76), wt(87), (t, lt) => {
  let s = betesda(t, .4) + P("M-100 1700 L1180 1700", "none", 16, `stroke="#fff" stroke-dasharray="40 30"`);
  const go = wt(79), jp = wt(81);
  RUN.forEach(([c, h, sk, prop], i) => {
    const x0 = 400 + i * 185, run = t >= go;
    const k = pr(t, jp + i * .12, .8), jy = k > 0 ? lerp(1640, 1150, k) - Math.sin(Math.PI * k) * 380 : 1640 - (run ? Math.abs(Math.sin(t * 12 + i)) * 26 : 0);
    if (k >= 1) { s += C(x0, 1150, 40 + 40 * pr(t, jp + i * .12 + .8, .4), "#e8f6fb", 6, `opacity="${1 - pr(t, jp + i * .12 + .8, .6)}"`); return; }
    let p = person({ x: x0, y: jy, s: lerp(.5, .32, k), shirt: c, hair: h, skin: sk, glasses: false, grin: run, brow: 1, arm: "up", armPts: run ? armPose("up", "open", (Math.sin(t * 14 + i) + 1) / 2) : POSE.down, arm2: run ? "up" : null, blink: false });
    if (prop === "crutch") p += P(`M${x0 + 70} ${jy - 280} L${x0 + 100} ${jy}`, "none", 12, `stroke="#8a5a2a"`);
    if (prop === "cast") p += R(x0 - 40, jy - 160 * lerp(.5, .32, k), 60, 130 * lerp(.5, .32, k), "#fff", 10, 5);
    if (prop === "band") p += R(x0 - 50, jy - 470 * lerp(.5, .32, k) * 1.0, 100, 18, "#fff", 6, 4);
    s += p;
  });
  if (t >= go && t < jp + .3) s += txt(540, 820, "JÁ!", "blk", 140, "#fff", `stroke="${INK}" stroke-width="12" paint-order="stroke"`);
  s += mat(170, 1800, .6) + paral(t, { x: 170, y: 1785, s: .6, sit: true, armPts: POSE.point, arm: "point", arm2: "lap", look: [9, -10], sad: .8, brow: 0, sweat: true });
  if (t >= wt(86)) s += G(`translate(600 1080) scale(${back(pr(t, wt(86), .3))})`, C(0, 0, 70, GOLD, 8) + txt(0, 26, "1º", "blk", 70, INK));
  s += stepTag(3, "O PRIMEIRO A PULAR", 1);
  return s;
});
cue(wt(76), "pop", .7); cue(wt(79), "boing", .6); for (let i = 0; i < 4; i++) cue(wt(81) + i * .12 + .8, "splash", .5); cue(wt(86), "coin", .8);
// 9 — "Então, esse é o processo, esse é o sistema para ser curado." (a regra inteira; ele parado, risquinhos de anos)
scene(wt(87), wt(99), (t, lt) => {
  let s = betesda(t) + `<rect x="-600" y="-400" width="2280" height="2800" fill="#000" opacity=".25"/>` + poster(540, 560, .9, 3);
  const n = Math.min(38, Math.floor(lt * 14));
  for (let i = 0; i < n; i++) { const g = Math.floor(i / 5), j = i % 5, bx = 60 + (g % 4) * 70, by = 1340 + Math.floor(g / 4) * 90; s += j < 4 ? P(`M${bx + j * 12} ${by} l0 64`, "none", 6) : P(`M${bx - 8} ${by + 50} l56 -40`, "none", 6); }
  s += mat(700, 1560, .85) + paral(t, { x: 700, y: 1540, s: .85, sit: true, armPts: POSE.chin, arm: "chin", arm2: "lap", look: [-8, -8], brow: .2, sad: .5 });
  return s;
});
for (let k = 0; k < 10; k++) cue(wt(87) + .2 + k * .35, "tick", .5);
// 10 — "E aí a gente fica pedindo para Deus colocar a gente na hora certa ali, no processo, no sistema." (estilingue + cronômetro)
scene(wt(99), wt(118), (t, lt) => {
  const pull = ease(pr(t, wt(104), 1.4));
  let s = betesda(t, .3);
  const inner = G("scale(.55)", paral(t, Object.assign({ x: 0, y: 80, s: 1, sit: true, look: [8, -10], brow: .8 }, pray)));
  s += slingshot(380, 1760, 1.0, pull, inner);
  s += clock(780, 520, 120, 0, (t * 60) % 60) + R(760, 380, 40, 30, "#d23b2f", 6, 5);
  if (t >= wt(111)) s += sticker(700, 760, "NA HORA CERTA", -5, pr(t, wt(111), .3));
  s += P(`M480 1120 Q620 ${980 - pull * 40} 760 1120`, "none", 8, `stroke-dasharray="20 20" opacity="${pull}"`);
  return s;
});
for (let k = 0; k < 18; k++) cue(wt(99) + .3 + k * .3, "tick", .5); cue(wt(111), "pop", .6);
// 11 — "Sendo que às vezes a gente tem que ter sensibilidade para perceber que Deus quer tirar a gente desse sistema."
scene(wt(118), wt(138), (t, lt) => {
  const L = ease(pr(t, wt(127), 1.4)), turn = t >= wt(129);
  let s = betesda(t) + presence(1010, 760, L, t) + poster(240, 600, .4, 3);
  s += mat(400, 1560, .9) + paral(t, { x: 400, y: 1540, s: .9, sit: true, armPts: turn ? POSE.ear : POSE.lap, arm: turn ? "ear" : "lap", arm2: "lap", look: turn ? [9, -4] : [-8, -6], brow: turn ? 1 : .3 });
  if (t >= wt(133)) s += exitSign(700, 360, pr(t, wt(133), .35));
  return s;
});
cue(wt(127), "choir", .5, 0, 2.0); cue(wt(133), "pop", .7);
// 12 — "Fala: filho, não precisa passar por tudo isso, não." (a luz risca os três passos)
scene(wt(138), wt(147), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#2b2829"/>` + presence(980, 180, 1, t);
  s += poster(540, 900, 1.08, 3, [pr(t, wt(140), .25), pr(t, wt(142), .25), pr(t, wt(144), .25)]);
  if (t >= wt(146)) s += txt(540, 1440, "não precisa.", "em", 140, GOLD, `stroke="${INK}" stroke-width="10" paint-order="stroke" opacity="${pr(t, wt(146), .25)}"`);
  return s;
});
cue(wt(140), "scratch", .7); cue(wt(142), "scratch", .7); cue(wt(144), "scratch", .7);
// 13 — "Eu tenho poder para fazer assim [estalo] e a gente já resolve tudo na sua vida." (ele levanta, a placa cai)
const SNAP = 56.5;
scene(wt(147), wt(162), (t, lt) => {
  const up = t >= SNAP, fall = ease(pr(t, wt(157), .7));
  let s = betesda(t) + presence(1010, 700, 1, t);
  s += `<g opacity="${1 - fall}">` + G(`translate(0 ${fall * 700}) rotate(${fall * 35} 240 600)`, poster(240, 600, .4, 3)) + `</g>`;
  if (!up) s += mat(420, 1560, .9) + paral(t, { x: 420, y: 1540, s: .9, sit: true, armPts: POSE.lap, arm2: "lap", look: [9, -6], brow: .7 });
  else {
    const j = Math.abs(Math.sin((t - SNAP) * 6)) * 40;
    s += paral(t, { x: 420, y: 1660 - j, s: .9, grin: true, brow: 1, arm: "up", armPts: armPose("up", "wave", (Math.sin(t * 8) + 1) / 2), arm2: "up", blink: false });
    s += G(`translate(640 ${1500 - j}) rotate(-20)`, R(-50, -150, 100, 300, "#d9c08a", 50, 6) + E(0, -150, 50, 20, "#c9a86a", 6));
    s += confetti(t, SNAP);
  }
  return s + flash(t, SNAP);
});
cue(SNAP - .05, "click", 2.0); cue(SNAP, "poof", .8); cue(SNAP + .05, "chime", .6, 0, 1568); cue(SNAP + .1, "choir", .6, 0, 2.2); cue(wt(157) + .6, "thud", .7);
// 14 — "Você quer explicar como que eu vou fazer um milagre? É isso?" (a gente apresentando o "plano do milagre" para Deus)
scene(wt(162), CTA, (t, lt) => {
  const frz = t >= wt(172);
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#e4e7ec"/>` + `<rect x="-600" y="1380" width="2280" height="1200" fill="#aab3bf"/>` + P("M-600 1380 L1680 1380", "none", 7);
  s += presence(960, 160, 1, t);
  let b = R(-380, -260, 760, 520, "#fff", 14, 8) + txt(0, -185, "PLANO DO MILAGRE", "blk", 50, INK);
  [["poço", -250, -60], ["anjo", 0, -60], ["pular", 250, -60]].forEach(([w, x, y], i) => { b += R(x - 100, y - 45, 200, 90, ["#fde6a6", "#d8e6ff", "#ffd7cf"][i], 12, 5) + txt(x, y + 14, w, "bold", 40, INK); if (i < 2) b += P(`M${x + 105} ${y} L${x + 145} ${y} M${x + 132} ${y - 12} L${x + 145} ${y} L${x + 132} ${y + 12}`, "none", 6); });
  b += P("M0 20 L0 90", "none", 6) + R(-130, 95, 260, 90, "#c9f0c9", 12, 5) + txt(0, 155, "milagre", "bold", 42, INK);
  s += G("translate(560 760)", b);
  s += cara(t, { x: 200, y: 1700, s: .7, arm: "point", armPts: frz ? POSE.point : armPose("point", "show", (Math.sin(t * 4) + 1) / 2), hold: "pointer", m: frz ? 0 : talk(t), look: frz ? [-9, -6] : [-9, 0], brow: frz ? 1 : .6, blush: frz, sweat: frz, flip: true });
  if (frz) s += cricket(820, 1560, t);
  return s;
});
cue(wt(172), "cricket", .7);
ctaScene(CTA, FIM, "LIVRE", "Deus já te tirou de algum sistema?");
endScene(FIM, DUR, "o vídeo", "completo");
