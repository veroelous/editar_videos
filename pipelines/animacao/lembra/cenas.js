// Desenho do curto 07 "Você lembra da pregação de domingo?" — voz do Manoel (curto 07, 1,15x). wt(i) = palavra i.
const CTA = 50.1, FIM = 53.0, DUR = 56.3;
CFG = { title: [["Você lembra", "blk"], ["da pregação", "blk"], ["de domingo?", "em"]], titleEnd: wt(7) - .1, cta: CTA,
        emph: ["domingo?", "ontem.", "ruminando,", "matemática,", "lógica.", "lógica,", "dia", "noite,", "que?"], shakes: [], capY: 1610, noCap: [] };
const walk = t => Math.abs(Math.sin(t * 8)) * 12;
const me = (t, o) => manoel(t, Object.assign({ mic: false, shirt: "#a8b4a2" }, o));

// 0 — capa: no mercado, a irmã da igreja chegando com a pergunta; ele sério olhando para a câmera
scene(0, wt(7), (t, lt) => {
  let w = store(t, "OXXO", "#d23b2f", "shelf");
  w += lady({ x: 900, y: 1700, s: .82, armPts: POSE.chest, hold: "bible", m: 0, smile: 0, brow: .7, flip: true, look: [-9, 0], blink: blinkAt(t, 1.1) });
  w += G(`translate(900 760) scale(${1 + Math.sin(t * 4) * .04})`, R(-70, -80, 140, 140, "#fff", 40, 7) + P("M-20 60 L-40 110 L20 60", "#fff", 7) + txt(0, 30, "?", "blk", 110, "#b9842c"));
  w += manoel(t, Object.assign({ x: 460, y: 1700, s: .95, mic: false, shirt: "#a8b4a2", armPts: POSE.hold, hold: "basket", brow: .45, look: t > wt(2) ? [-3, 0] : [0, 0] }, coverFace(t)));
  return cam(540, 1050, 1.2, w) + scrim(.6);
});
// 1 — Oxxo / hortifruti / Chibata: ele fazendo compras
scene(wt(7), wt(11), (t, lt) => store(t, "HORTIFRUTI", "#3f8a3a", "fruit") + me(t, { x: 560, y: 1700, s: .9, armPts: POSE.chest, hold: "melon", look: [-8, -2], smile: 1, brow: .4 }));
scene(wt(11), wt(16), (t, lt) => {
  let s = store(t, "CHIBATA", "#2b6bfb", "fridge");
  const x = lerp(1250, 560, ease(pr(lt, 0, 1.2)));
  s += me(t, { x, y: 1700 - (lt < 1.2 ? walk(t) : 0), s: .9, armPts: POSE.hold, look: [-8, 0] });
  s += G(`translate(${x - 330} 1700)`, R(-150, -330, 300, 220, "none", 10, 8) + P("M-150 -260 L150 -260 M-150 -190 L150 -190 M-75 -330 L-75 -110 M0 -330 L0 -110 M75 -330 L75 -110", "none", 4) + P("M150 -330 L210 -420", "none", 8) + C(-110, -60, 34, "#333") + C(110, -60, 34, "#333"));
  return s;
});
cue(wt(5), "pop", .4); cue(wt(7), "pop", .4); cue(wt(11), "pop", .4);
// 2 — alguém da igreja encontra você. Quinta-feira e pergunta.
scene(wt(16), wt(27), (t, lt) => {
  let s = store(t, "CHIBATA", "#2b6bfb", "fridge");
  const k = ease(pr(lt, 0, 1.4)), lx = lerp(-250, 290, k);
  s += me(t, { x: 720, y: 1700, s: .9, armPts: POSE.hold, look: t > wt(19) ? [-9, 0] : [0, 0], smile: t > wt(19) ? 1 : 0, brow: t > wt(19) ? .7 : .2, flip: false });
  s += lady({ x: lx, y: 1700 - (k < 1 ? walk(t) : 0), s: .88, armPts: t > wt(25) ? armPose("down", "wave", .5 + .5 * Math.sin(t * 9)) : POSE.chest, hold: t > wt(25) ? null : "bible", m: 0, smile: 1, flip: true, look: [-8, 0], blink: blinkAt(t, 1.1) });
  if (t >= wt(24) - .1) s += sticker(540, 470, "QUINTA-FEIRA", 3, pr(t, wt(24) - .1, .3));
  return s;
});
cue(wt(24), "pop", .5);
// 3 — "O que a gente falou mesmo domingo?"
scene(wt(27), wt(34), (t, lt) => {
  let s = store(t, "CHIBATA", "#2b6bfb", "fridge");
  s += me(t, { x: 720, y: 1700, s: .9, armPts: POSE.hold, look: [-9, 0], brow: .9, m: 0, frown: lt > 1 ? .3 : 0 });
  s += lady({ x: 290, y: 1700, s: .88, armPts: POSE.chest, hold: "bible", m: mouthAt(t), smile: 1, flip: true, look: [-8, 0], brow: .6, blink: blinkAt(t, 1.1) });
  const k = pr(lt, .05, .3);
  s += G(`translate(330 620) scale(${back(k)})`, R(-260, -120, 520, 200, "#fff", 40, 8) + P("M-40 80 L-80 170 L40 80", "#fff", 8) + txt(0, -10, "O que a gente falou", "bold", 40, INK) + txt(0, 50, "domingo?", "em", 64, "#b9842c"));
  return s;
});
cue(wt(27), "pop", .6);
// 4 — "Aí você vai ficar," — branco total, grilo
scene(wt(34), wt(38), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#f3efe6"/>` + C(540, 820, 470, "#e8e0d0", 0);
  s += cam(540, 640, 2.1, me(t, { x: 540, y: 1480, s: .95, arm: "down", m: 0, blink: false, look: [0, 0], brow: 1, sweat: true }));
  s += G("translate(880 520) scale(1.5) translate(-880 -520)", cricket(880, 520, t));
  return s;
});
cue(wt(34) + .3, "cricket", .9); cue(wt(34) + 1.6, "cricket", .7);
// 5 — "caramba, eu não lembro nem o que eu comi ontem."
scene(wt(38), wt(48), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#f3efe6"/>`;
  s += me(t, { x: 360, y: 1760, s: 1.0, arm: "scratch", armPts: POSE.scratch, look: [8, -8], brow: .3, frown: .4, sweat: true });
  const k = pr(t, wt(43) - .1, .35);
  if (k > 0) {
    let plate = E(0, 40, 240, 70, "#fff", 8) + E(0, 30, 170, 45, "#f3efe6", 4);
    plate += t < wt(46) ? E(-60, 10, 70, 30, "#f6f1e3", 5) + E(50, 15, 70, 30, "#5a3a22", 5) + C(10, -10, 26, "#d23b2f", 5) : "";
    plate += t >= wt(46) ? qmark(0, 40, 1.2) : "";
    s += G(`translate(720 760) scale(${back(k)})`, plate);
    s += C(560, 1000, 22, "#fff", 7) + C(510, 1070, 14, "#fff", 7);
    if (t >= wt(46)) s += sticker(720, 470, "ONTEM?", -4, pr(t, wt(46), .3));
  }
  return s;
});
cue(wt(43), "pop", .6); cue(wt(46), "poof", .5); cue(wt(46) + .05, "boing", .5);
// 6 — "Como é que eu vou lembrar o que o Manu pregou domingo?"
scene(wt(48), wt(60), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#f3efe6"/>`;
  s += me(t, { x: 360, y: 1760, s: 1.0, arm: "chin", armPts: POSE.chin, look: [8, -8], brow: .8 });
  const k = pr(lt, .1, .35), fz = Math.floor(t * 15) % 2;
  let inner = cam(540, 900, .62, stage(t) + manoel(t, { x: 540, y: 1480, s: .95, arm: "open", m: (t * 7) % 1 > .5 ? .8 : .2 }));
  inner = G("translate(-540 -900)", inner) + `<g opacity=".55">` + Array.from({ length: 14 }, (_, i) => `<rect x="-360" y="${-280 + i * 42 + fz * 14}" width="720" height="14" fill="${i % 2 ? "#aaa" : "#fff"}"/>`).join("") + `</g>`;
  s += bubble(700, 640, 330, 250, inner, k);
  if (t >= wt(59)) s += qmark(930, 340, .9, 10);
  return s;
});
cue(wt(48) + .1, "pop", .5);
// 7 — "E por que a gente não lembra?" (pausa)
scene(wt(60), wt(67), (t, lt) => stageShot(t, camLerp([540, 760, 1.6], [540, 650, 2.4], ease(pr(lt, 1.6, 2.5))), { arm: "up", armPts: armPose("down", "up", ease(pr(lt, 0, .4))), brow: 1, look: [0, -4], smirk: lt > 1.4 ? 1 : 0 }));
// 8 — "Porque não está ruminando, gente." — a vaca rumina
scene(wt(67), wt(72), (t, lt) => {
  let s = cam(540, 980, lerp(1, 1.06, ease(pr(lt, 0, 2.6))), field(t) + cow(400, 1560, 1.1, t));
  if (t >= wt(70) - .1) s += sticker(540, 470, "RUMINAR", -3, pr(t, wt(70) - .1, .3));
  if (t >= wt(70) + .4) s += txt(540, 610, "mastigar de novo e de novo", "med", 44, INK, `opacity="${pr(t, wt(70) + .4, .3)}"`);
  return s;
});
cue(wt(67) + .2, "moo", .8); cue(wt(70), "pop", .6);
// 9 — "Aí o que que acontece?"
scene(wt(72), wt(77), (t, lt) => stageShot(t, [540, 760, 1.6], { arm: "shrug", armPts: armPose("down", "shrug", ease(pr(lt, 0, .4))), brow: .8, look: [-4, 0] }));
// 10 — quadro-negro: matemática / escola / lógica
const teacher = (t, o) => me(t, Object.assign({ x: 860, y: 1700, s: .82, look: [-8, -3] }, o));
scene(wt(77), wt(88), (t, lt) => {
  let inner = chalk(540, 420, "MATEMÁTICA", 96, pr(t, wt(79) - .1, .5));
  if (t >= wt(82)) inner += chalk(540, 560, "escola", 70, pr(t, wt(82), .5));
  if (t >= wt(86)) inner += chalk(540, 700, "lógica", 70, pr(t, wt(86), .5)) + P("M380 720 L700 720", "none", 6, `stroke="#f3efe6" opacity="${pr(t, wt(87), .3)}"`);
  return blackboard(t, inner) + teacher(t, { armPts: armPose("down", "point", ease(pr(lt, 0, .4))), hold: "pointer" });
});
cue(wt(79), "chalk", .8); cue(wt(82), "chalk", .7); cue(wt(86), "chalk", .7);
// 11 — "Não é bíblico. É bíblico, mas a Bíblia é muito lógica, às vezes."
scene(wt(88), wt(102), (t, lt) => {
  let inner = chalk(540, 420, "MATEMÁTICA", 96, 1) + chalk(540, 560, "escola", 70, 1) + chalk(540, 700, "lógica", 70, 1);
  if (t >= wt(88) && t < wt(91)) inner += bigX(540, 560, pr(t, wt(88), .25), 120);
  let s = blackboard(t, inner);
  const b = pr(t, wt(91), .4);
  s += teacher(t, { armPts: t < wt(91) ? armPose("point", "shrug", ease(pr(lt, 0, .3))) : POSE.show, hold: t >= wt(91) ? "bible" : null, brow: t < wt(91) ? .1 : .8, frown: t < wt(91) ? .6 : 0, smile: t >= wt(91) ? 1 : 0 });
  if (t >= wt(91)) s += C(860 - 235 * .82, 1700 - 800 * .82, 140 * b, "url(#glow)", 0);
  if (t >= wt(96)) s += sticker(330, 1010, "BÍBLIA = LÓGICA", -5, pr(t, wt(96), .3), "#fff", 60);
  return s;
});
cue(wt(88), "scratch", .5); cue(wt(91), "chime", .5, 0, 1046); cue(wt(96), "pop", .5);
// 12 — "2 mais 2 é 4 aqui."
scene(wt(102), wt(108), (t, lt) => {
  let eq = "";
  [["2", 102, 200], ["+", 103, 360], ["2", 104, 520], ["=", 105, 680], ["4", 106, 840]].forEach(([c, i, x]) => { if (t >= wt(i)) eq += txt(x, 640, c, "blk", 190, "#f3efe6", `opacity=".95"`); });
  let s = blackboard(t, eq);
  if (t >= wt(106)) s += C(840, 575, 115 * back(pr(t, wt(106), .3)), "none", 10, `stroke="${GOLD}"`);
  s += teacher(t, { armPts: armPose("down", "point", 1), arm: "point", hold: "pointer", smile: 1, brow: .5 });
  return s;
});
for (const i of [102, 103, 104, 105, 106]) cue(wt(i), "chalk", .5); cue(wt(106) + .1, "chime", .5, 0, 1318);
// 13 — "Quem medita na lei, na palavra, dia e noite, vai acontecer o quê?"
scene(wt(108), CTA, (t, lt) => {
  const day = t >= wt(114) ? (t >= wt(116) ? 0 : 1) : 1, cyc = t >= wt(114) ? Math.sin((t - wt(114)) * 3) * .5 + .5 : 1;
  let inner = chalk(540, 400, "medita na Palavra", 70, pr(t, wt(109), .6));
  if (t >= wt(114)) inner += txt(380, 640, "☀", "bold", 150, "#ffd76a", `opacity="${.4 + .6 * cyc}"`) + chalk(540, 630, "+", 90, 1) + txt(700, 640, "☾", "bold", 150, "#cfe0ff", `opacity="${1.4 - cyc}"`);
  if (t >= wt(117)) inner += chalk(540, 790, "= ?", 100, pr(t, wt(117), .4));
  let s = blackboard(t, inner);
  s += teacher(t, { armPts: t < wt(117) ? POSE.show : POSE.up, hold: "bible", brow: t >= wt(117) ? 1 : .5, smirk: t >= wt(119) ? 1 : 0 });
  if (t >= wt(120)) s += qmark(540, 1180, 1.4 * back(pr(t, wt(120), .3)));
  return s;
});
cue(wt(109), "chalk", .6); cue(wt(114), "pop", .5); cue(wt(117), "chalk", .6); cue(wt(120), "boing", .6);
ctaScene(CTA, FIM, "RUMINAR", "O que você lembra do último culto?");
endScene(FIM, DUR);
