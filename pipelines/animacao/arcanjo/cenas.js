// Nº 5 "O arcanjo na minha sala" (Adoração) — voz do culto original, 1,15x. O Manoel é o personagem (a história é dele).
const CTA = 54.9, FIM = 57.9, DUR = 61.2;
CFG = { title: [["O arcanjo", "blk"], ["na minha", "blk"], ["sala.", "em"]], titleEnd: wt(12) - .1, cta: CTA, emph: ["sonho", "ministério.", "ministério,", "pérola", "integral,", "arcanjo", "flamejante,", "tapete.", "valoroso.", "servindo.", "estação"], shakes: [wt(147), wt(151) - .05], capY: 1640, noCap: [] };
const sofa = (x, y, s) => G(`translate(${x} ${y}) scale(${s})`, R(-280, -330, 560, 330, "#7a4e6a", 40, 9) + R(-330, -190, 120, 220, "#8a5a78", 34, 9) + R(210, -190, 120, 220, "#8a5a78", 34, 9) + R(-210, -140, 420, 130, "#8f6280", 20, 7));
const casa = (t, tap = 1) => BG("#e6dcc8", "#a07a52", 1330) + R(70, 520, 250, 190, "#efe5d3", 8, 9) + P("M95 690 L160 600 L210 660 L250 590 L300 690", "none", 7) + R(900, 800, 26, 540, "#3a3d44", 4, 7) + P("M830 820 L870 660 L956 660 L996 820 Z", GOLD, 9) + (tap ? E(540, 1640, 470, 120, "#a5473a", 9) + E(540, 1640, 390, 90, "#d98a5a", 6) : "");
function chama(x, y, s, t) { let c = ""; for (const [k, col] of [[1, "#ff7a2a"], [.68, "#ffb63a"], [.36, "#fff3b0"]]) { const w = i => Math.sin(t * 17 + i * 1.7 + k * 5) * 16 * k; c += P(`M${-52 * k} 0 C${-96 * k + w(0)} -110 ${-60 * k + w(1)} -220 ${-70 * k + w(2)} -330 C${-20 * k} -300 ${-24 * k} -370 ${w(3)} ${-560 * (.55 + k * .45)} C${20 * k} -390 ${50 * k} -330 ${74 * k + w(4)} -350 C${66 * k + w(5)} -210 ${96 * k + w(6)} -110 ${52 * k} 0 Z`, col, k === 1 ? 9 : 0); } return G(`translate(${x} ${y}) scale(${s})`, c); }
const espada = (x, y, s, a, t) => G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, chama(0, -20, 1.05, t) + P("M-20 -30 L-20 -480 L0 -530 L20 -480 L20 -30 Z", "#f4f6f8", 7) + P("M0 -50 L0 -470", "none", 5, `stroke="#b9c2ca"`) + R(-90, -36, 180, 34, GOLD, 10, 7) + R(-17, -4, 34, 100, "#6b3f2a", 8, 7) + C(0, 108, 24, GOLD, 7));
function arcj(x, y, s, t, o = {}) {
  const f = Math.sin(t * 5) * 7, asa = d => G(`scale(${d} 1) rotate(${-10 + f} 80 -640)`, P("M90 -640 Q260 -960 560 -980 Q500 -880 540 -830 Q450 -790 480 -710 Q390 -690 400 -610 Q300 -610 290 -540 Q180 -530 90 -560 Z", "#fff", 9) + P("M150 -640 Q300 -820 470 -900 M160 -600 Q300 -700 420 -750", "none", 6, `stroke="#cfd6dc"`));
  let c = `<circle cx="0" cy="-640" r="620" fill="url(#glow)" opacity=".8"/>` + asa(1) + asa(-1) + person(Object.assign({ robe: "#f6f2e8", hair: "curly", glasses: false, skin: "#e9b98f", blink: blinkAt(t, .8), armPts: POSE.up, m: 0 }, o));
  c += P("M-112 -700 Q-120 -560 -96 -470 L96 -470 Q120 -560 112 -700 Q0 -640 -112 -700 Z", GOLD, 8) + P("M0 -665 L0 -475 M-104 -590 Q0 -550 104 -590", "none", 6) + E(0, -1050, 110, 28, "none", 13, `stroke="${GOLD}"`);
  return G(`translate(${x} ${y}) scale(${s})`, c + (o.semEspada ? "" : espada(-185, -960, .82, o.esp ?? 14, t)));
}
function pagina(t, k, o = {}) {
  let s = `<rect width="1080" height="1920" fill="#6b4a2f"/>` + R(50, 240, 980, 1300, "#fbf5e4", 14, 12) + P("M540 240 L540 760 M540 1230 L540 1540", "none", 8, `stroke="#d9cdb0"`);
  for (let i = 0; i < 10; i++) s += P(`M110 ${320 + i * 44} L${490 - (i % 3) * 30} ${320 + i * 44} M590 ${320 + i * 44} L${970 - (i % 4) * 24} ${320 + i * 44}`, "none", 6, `stroke="#c9bd9f"`); for (let i = 0; i < 6; i++) s += P(`M110 ${1290 + i * 40} L480 ${1290 + i * 40} M590 ${1290 + i * 40} L960 ${1290 + i * 40}`, "none", 6, `stroke="#c9bd9f"`);
  return s + G(`translate(540 990) rotate(-2) scale(${back(k)})`, R(-420, -210, 840, 420, "#fffdf4", 18, 9, `stroke="#a5473a" stroke-dasharray="26 18"`) + txt(0, -110, "ESPAÇO RESERVADO", "blk", 60, "#a5473a") + txt(0, -30, "data do meu maior sonho:", "med", 50, INK) + txt(0, 120, o.data ?? "__ /__ /____", "blk", 100, o.cor || INK));
}
// 0 — capa: ele de pijama na sala, arcanjo gigante atrás
scene(0, wt(12), (t, lt) => cam(540, 960, 1, casa(t) + G("translate(1400 0) scale(-1 1)", arcj(690, 1700, 1.02, t, { look: [6, 4], brow: .5, esp: -12 })) + eu(t, Object.assign({ x: 270, y: 1760, s: 1.0, brow: .6, pants: "#6fa0c9", armPts: POSE.chest, hold: "bible" }, coverFace(t))) + scrim(.55)));
cue(.4, "choir", .4, 0, 2.4);
// 1 — "Esse espaço aqui está reservado para eu colocar a data"
scene(wt(12), wt(26), (t, lt) => pagina(t, pr(t, wt(13), .35)) + G(`translate(${800 + Math.sin(t * 6) * 14} ${1080 + Math.cos(t * 6) * 6}) rotate(30)`, R(-18, -300, 36, 240, GOLD, 4, 7) + P("M-18 -60 L0 -6 L18 -60 Z", "#e9c79a", 6) + R(-18, -330, 36, 36, "#e88aa0", 6, 6)));
cue(wt(13), "flip", .8); cue(wt(16), "pop", .5); for (let i = 0; i < 4; i++) cue(wt(19) + i * .22, "chalk", .4);
// 2 — "de quando for realizado o meu maior sonho: me dedicar integralmente ao ministério"
scene(wt(26), wt(40), (t, lt) => {
  const k = ease(pr(t, wt(27), .7));
  let s = `<rect width="1080" height="1920" fill="url(#night)"/>` + stars(t, 40);
  s += bubble(540, 640, 480 * k + 1, 400 * k + 1, `<rect x="-540" y="-450" width="1080" height="900" fill="#fff3d0"/>` + presence(0, -330, .7, t) + G("translate(0 390) scale(.62)", eu(t, { x: 0, y: 0, s: 1, grin: true, suit: "#33415c", armPts: POSE.up, arm2: "up" })) + P("M-130 150 L130 150 L100 390 L-100 390 Z", "#8a5a3a", 9) + P("M0 200 L0 320 M-42 240 L42 240", "none", 14, `stroke="${GOLD}"`), 1);
  return s + eu(t, { x: 540, y: 1960, s: .78, blink: true, smile: 1, brow: .8, armPts: POSE.chest, arm2: "chest" }) + (t >= wt(37) ? sticker(540, 200, "TEMPO INTEGRAL", -3, pr(t, wt(37), .3)) : "");
});
cue(wt(27), "chime", .5, 0, 1046); cue(wt(37), "pop", .6);
// 3 — "deixei aqui um espacinho: dia, mês e ano"
scene(wt(40), wt(51), (t, lt) => pagina(t, 1, { data: (t >= wt(47) ? "DIA" : "__") + " / " + (t >= wt(48) ? "MÊS" : "__") + " / " + (t >= wt(50) ? "ANO" : "____"), cor: "#2b6bfb" }));
[47, 48, 50].forEach(i => cue(wt(i), "type", 2)); cue(wt(50), "pop", .4);
// 4 — "essa frase foi escrita por um Manuel que estava numa estação" (estação de trem)
scene(wt(51), wt(66), (t, lt) => {
  const k = ease(pr(t, wt(60), 1.1)), tx = lerp(1700, 760, k);
  let s = `<rect width="1080" height="1920" fill="url(#sunset)"/>` + R(-20, 1360, 1120, 600, "#8a7a6a", 0, 9) + R(-20, 1340, 1120, 34, "#f2c14e", 0, 7) + P("M60 1360 L60 420 L1020 420", "none", 22) + P("M20 430 L1100 330 L1100 430 Z", "#6b3f2a", 9);
  s += G(`translate(${tx} 1350)`, R(-330, -520, 900, 470, "#a5473a", 40, 10) + R(-290, -450, 190, 170, "#ffe9a8", 16, 8) + R(-60, -450, 190, 170, "#ffe9a8", 16, 8) + R(170, -450, 190, 170, "#ffe9a8", 16, 8) + R(-330, -220, 900, 40, GOLD, 0, 6) + C(-190, -40, 54, "#2b2829", 9) + C(80, -40, 54, "#2b2829", 9));
  s += eu(t, { x: 300, y: 1660, s: .95, shirt: "#c9785a", look: k ? [8, 0] : [0, 8], brow: .6, armPts: POSE.chest, hold: "bible" }) + R(400, 1530, 170, 130, "#8a5a3a", 12, 8) + P("M450 1530 q35 -46 70 0", "none", 10);
  return s + G("translate(540 560)", R(-330, -75, 660, 150, "#1f4fc0", 16, 10) + txt(0, 34, t >= wt(63) - .1 ? "ESTAÇÃO" : "ANTIGAMENTE", "blk", 92, "#fff"));
});
cue(wt(55), "scratch", .3); cue(wt(60), "rocket", .35); cue(wt(63) - .1, "flip", .8);
// 5 — "eu tinha que achar a pérola e largar todo mundo lá e vir para o ministério"
scene(wt(66), wt(89), (t, lt) => {
  const a = t >= wt(76) - .1, run = t >= wt(79), k = pr(t, wt(79), 3.0), x = run ? lerp(420, 1250, k * k) : 420;
  let s = `<rect width="1080" height="1920" fill="url(#sky)"/>` + water(t, 1150).replace(/height="1500"/, 'height="260"') + `<rect y="1360" width="1080" height="600" fill="#ecd9a4"/>` + P("M0 1360 Q540 1330 1080 1365", "none", 8) + C(900, 420, 90, "#ffe27a", 7);
  if (run) s += [[130, "#c9587a", "bun", "Ué?"], [330, "#5aa05a", "curly", ""], [550, "#e8b04a", "none", ""]].map(([X, c, h], i) => person({ x: X, y: 1690, s: .66, shirt: c, hair: h, glasses: false, skin: ["#d9a57e", "#8a5a3a", "#e9b98f"][i], look: [9, -2], brow: 1.3, sad: .6, armPts: i === 1 ? POSE.up : POSE.shrug, arm2: i === 1 ? "up" : "shrug", m: .5 })).join("");
  const by = 1690 - (run ? Math.abs(Math.sin(t * 13)) * 40 : 0);
  if (!a) s += G("translate(720 1560)", P("M-150 0 Q-150 -130 0 -140 Q150 -130 150 0 Z", "#d98aa0", 9) + P("M-90 -20 L-50 -120 M0 -10 L0 -138 M90 -20 L50 -120", "none", 6) + E(0, 6, 150, 34, "#c9708a", 8));
  s += eu(t, { x, y: by, s: .9, shirt: "#c9785a", grin: a, brow: a ? 1.3 : .5, look: a ? [0, -8] : [8, 9], armPts: a ? POSE.up : POSE.down, arm2: a ? "up" : "open", blink: false });
  if (a) s += G(`translate(${x} ${by - 1010})`, `<circle r="260" fill="url(#glow)"/>` + C(0, 0, 122, "#fdf6ff", 9) + E(-40, -44, 30, 20, "#fff", 0) + `<path d="M-90 50 Q0 120 90 50" fill="none" stroke="#d9c6e6" stroke-width="12"/>`);
  if (run) for (let i = 0; i < 6; i++) s += C(x - 130 - i * 46, 1680 - (i % 2) * 24, 34 - i * 4, "#fff", 5, `opacity="${.9 - i * .13}"`);
  return s + (t >= wt(81) && t < wt(86) ? sticker(400, 560, "TCHAU, GENTE!", -5, pr(t, wt(81), .25)) : "");
});
cue(wt(76) - .1, "chime", .7, 0, 1568); cue(wt(79), "rocket", .4); for (let i = 0; i < 8; i++) cue(wt(79) + i * .24, "tick", .5); cue(wt(81), "pop", .6);
// 6 — "esse Manuel que está aqui, lendo essa frase, eu já estou num ministério integral, gente"
scene(wt(89), wt(114), (t, lt) => {
  const L = pr(t, wt(103), .7), items = [["CASA", 200, 640], ["TRABALHO", 830, 640], ["IGREJA", 190, 1010], ["RUA", 890, 1010]];
  let s = casa(t) + (L ? presence(540, 780, L, t) : "") + eu(t, { x: 540, y: 1710, s: 1.05, look: L ? [0, 0] : [0, 10], brow: L ? 1.2 : .4, grin: t >= wt(108), armPts: L ? POSE.show : POSE.chest, hold: "bible", arm2: L ? "show" : "chest" });
  items.forEach(([n, x, y], i) => { const k = pr(t, wt(107) + i * .3, .3); if (k > 0) s += G(`translate(${x} ${y}) scale(${back(k)})`, C(0, 0, 125, "#fff6d6", 9, `stroke="${INK}"`) + (i === 0 ? P("M-60 10 L0 -55 L60 10 M-42 -4 L-42 55 L42 55 L42 -4", "none", 12) : i === 1 ? R(-58, -38, 116, 76, "#5a7fa8", 8, 8) + R(-76, 40, 152, 16, "#333", 6, 5) : i === 2 ? P("M0 -70 L0 40 M-40 -34 L40 -34", "none", 16, `stroke="#b9842c"`) : G("translate(0 50) scale(.24)", carroMini())) + txt(0, 92, n, "blk", 28, INK)); });
  return s + (t >= wt(112) - .1 ? stamp(540, 330, wt(112) - .1, t, "INTEGRAL") : "");
});
const carroMini = () => P("M-330 -50 L-330 -150 L-200 -190 Q-140 -300 -40 -304 L110 -304 Q190 -296 250 -196 L345 -150 L345 -50 Z", "#d23b2f", 30) + C(-200, -48, 70, "#222", 20) + C(210, -48, 70, "#222", 20);
cue(wt(103), "chime", .5, 0, 1318); [0, 1, 2, 3].forEach(i => cue(wt(107) + i * .3, "pop", .5, 0, 550 + i * 100)); cue(wt(112) - .1, "thud", .9);
// 7 — "Não preciso que o Gui, que ninguém, que um pastor de outra igreja chegue e fale: agora você, Manoel"
scene(wt(114), wt(135), (t, lt) => {
  const p = ease(pr(t, wt(123), .7)), f = t >= wt(132);
  let s = casa(t) + eu(t, { x: 320, y: 1690, s: .98, look: [8, 0], brow: .4, smirk: 1, m: 0, armPts: POSE.down, arm2: p > .5 ? "open" : "down", flip: false });
  if (p) s += person({ x: lerp(1300, 800, p), y: 1690, s: .98, suit: "#1d1a17", hair: "slick", glasses: false, grin: f, m: f ? 0 : .4 * (Math.sin(t * 14) > 0), brow: 1, look: [-8, 0], armPts: f ? POSE.point : POSE.open, arm: f ? "point" : "open" }) + (f ? "" : "");
  if (f) s += balloonText(690, 460, 640, 200, ["AGORA VOCÊ,", "MANOEL!"], pr(t, wt(132), .25), 76);
  else if (t >= wt(119) && !p) s += bigX(760, 1050, pr(t, wt(119), .2), 130) + txt(760, 830, "convite?", "bold", 80, INK);
  return s + (t >= wt(134) + .35 ? bigX(690, 460, pr(t, wt(134) + .35, .2), 150) : "");
});
cue(wt(119), "scratch", .6); cue(wt(123), "flip", .6); cue(wt(132), "pop", .7); cue(wt(134) + .35, "scratch", .7);
// 8 — "o arcanjo vai descer no meio da sua sala com a espada flamejante"
scene(wt(135), wt(147), (t, lt) => {
  const k = ease(pr(t, wt(135) + .3, 2.2)), y = lerp(300, 1560, k), r = Math.sin(t * 38) * 4;
  let s = casa(t) + sofa(230, 1560, .8) + P("M330 0 L380 90 L470 40 L560 120 L650 50 L760 100 L820 0 Z", "#fff3c8", 9) + `<path d="M330 0 L820 0 L1050 1600 L200 1600 Z" fill="url(#beam)" opacity=".85"/>`;
  s += [0, 1, 2, 3, 4].map(i => { const u = (t * 1.3 + i * .2) % 1; return R(380 + i * 95, 120 + u * 1400, 34, 26, "#cdbf9f", 4, 6); }).join("") + arcj(680, y, 1.05, t, { brow: .8, frown: .6, look: [-6, 5], esp: 14 });
  return G(`translate(${r} 0)`, s + eu(t, { x: 230, y: 1690, s: .82, sit: true, brow: 1.4, look: [8, -10], m: .8, blink: false, pants: "#6fa0c9", armPts: POSE.up, arm2: "up" }) + [0, 1, 2, 3, 4, 5].map(i => { const u = clamp((lt - .3) * .9 - i * .04, 0, 1); return u && u < 1 ? C(230 + (i - 2.5) * 120 * u, 1300 - Math.sin(u * 3.14) * 400 + u * 300, 15, "#fff6d6", 5) : ""; }).join(""));
});
cue(wt(135) + .1, "thud", .8); cue(wt(135) + .3, "choir", .8, 0, 3.0); cue(wt(145), "rocket", .5);
// 9 — "vai cravar no seu tapete" (crava, e ele só pensa no tapete)
scene(wt(147), wt(152), (t, lt) => {
  const h = wt(151) - .05, c = t >= h, k = pr(t, wt(148), h - wt(148));
  let s = casa(t) + arcj(760, 1540, .98, t, { semEspada: true, brow: .8, frown: .7, look: [-7, 6], armPts: c ? POSE.point : POSE.up });
  s += G(`translate(500 ${c ? 1222 : lerp(300, 900, k * k)}) rotate(180)`, G("translate(0 0)", espada(0, 0, .85, 0, t)));
  if (c) { const b = pr(t, h, .7); s += E(500, 1665, 130, 30, "#2a1510", 6) + G("translate(500 1660)", chama(-90, 10, .3, t) + chama(100, 10, .36, t + 1)); for (let i = 0; i < 8; i++) { const a = i * .785; if (b < 1) s += C(500 + Math.cos(a) * 320 * b, 1600 + Math.sin(a) * 120 * b, 50 * (1 - b) + 10, "#fff", 6, `opacity="${1 - b}"`); } }
  s += eu(t, { x: 190, y: 1690, s: .84, look: c ? [8, 9] : [8, -9], brow: 1.4, sad: c ? 1 : 0, m: c ? .7 : .3, blink: false, pants: "#6fa0c9", armPts: c ? [[-180, -760], [-90, -900]] : POSE.down, arm2: c ? "scratch" : null });
  return s + (c ? balloonText(300, 520, 480, 170, ["Meu tapete!"], pr(t, h + .15, .2), 74) : "");
});
cue(wt(151) - .05, "thud", 1.4); cue(wt(151) - .03, "poof", .9); cue(wt(151) + .1, "pop", .7);
// 10 — "Eis que te digo, varão valoroso: larga tudo o que você faz e venha me servir"
scene(wt(152), wt(172), (t, lt) => {
  const v = t >= wt(160), l = t >= wt(162);
  let s = casa(t) + arcj(720, 1560, 1.06, t, { brow: .9, frown: .5, look: [-7, 5], m: Math.sin(t * 13) > -.2 ? .8 : .2, esp: 10 }) + eu(t, { x: 210, y: 1700, s: .84, look: [8, -9], brow: 1, smirk: l ? 1 : 0, m: 0, pants: "#6fa0c9", armPts: POSE.down, arm2: l ? "open" : null }) + (l ? "" : "");
  return s + (l ? balloonText(300, 470, 560, 260, ["LARGA TUDO", "E VENHA", "ME SERVIR!"], pr(t, wt(162), .2), 66) : v ? balloonText(300, 470, 560, 220, ["VARÃO", "VALOROSO!"], pr(t, wt(160), .2), 84) : balloonText(300, 470, 560, 150, ["Eis que te digo…"], pr(t, wt(155), .2), 58));
});
cue(wt(155), "pop", .5); cue(wt(160), "thud", .8); cue(wt(160), "choir", .5, 0, 1); cue(wt(162), "thud", .8);
// 11 — "Não preciso, já estou servindo." (de avental, servindo café para o arcanjo)
scene(wt(172), CTA, (t, lt) => {
  const j = t >= wt(174);
  let s = casa(t) + arcj(770, 1560, .98, t, { semEspada: true, brow: 1.3, look: [-8, 6], m: j ? 0 : .5, smile: j ? 1 : 0, blink: false, armPts: j ? POSE.chest : POSE.down });
  s += eu(t, { x: 280, y: 1700, s: 1.0, look: j ? [0, 0] : [8, -6], grin: j, brow: .7, wink: t >= wt(176), armPts: POSE.down, arm2: "show" }) + P("M196 1100 Q280 1130 364 1100 L380 1420 L180 1420 Z", "#fff", 8) + P("M236 1220 L324 1220 L318 1290 L242 1290 Z", "#efe6d6", 6) + E(515, 890, 150, 28, "#cfd6dc", 8) + G("translate(460 872) scale(.62)", R(-60, -110, 120, 110, "#fff", 14, 9) + P("M60 -90 Q110 -80 60 -26", "none", 13) + P(`M-24 -130 q-16 -26 0 -54 M20 -130 q-16 -26 0 -54`, "none", 9, `stroke="#fff"`)) + R(530, 836, 84, 36, "#c98a4a", 12, 6);
  return s + (j ? sticker(540, 420, "JÁ ESTOU SERVINDO", -4, pr(t, wt(174), .3), GOLD, 64) : "");
});
cue(wt(172), "scratch", .6); cue(wt(174), "chime", .6, 0, 1318); cue(wt(174) + .05, "pop", .7);
ctaScene(CTA, FIM, "SIRVO", "Você já está servindo?");
endScene(FIM, DUR);
