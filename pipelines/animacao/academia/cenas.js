// Desenho do curto 05 "Academia só no domingo?" — voz do Manoel (curto 05, 1,15x). Tempos em segundos finais; wt(i) = palavra i.
const CTA = 53.3, FIM = 56.2, DUR = 59.4;
CFG = { title: [["Academia", "blk"], ["só no", "blk"], ["domingo?", "em"]], titleEnd: wt(9) - .1, cta: CTA,
        emph: ["academia,", "comprimido.", "leão,", "domingo,", "Nunca,", "meditando", "igreja,", "embora."], shakes: [wt(60) + .05], capY: 1610, noCap: [] };
const fiel = o => person(Object.assign({ shirt: "#c9785a", hair: "curly", glasses: false, skin: "#c98f6a", pants: "#2f3a4a" }, o));
const stand = t => Math.abs(Math.sin(t * 8)) * 14;   // passo de quem anda

// 0 — capa: na academia, leão no espelho, ele sério olhando para a câmera, título completo
scene(0, wt(8), (t, lt) => {
  const lk = 1 + Math.sin(t * 2) * .02, lift = t > wt(6) ? Math.abs(Math.sin((t - wt(6)) * 3.2)) : 0;
  let w = gymBg(t) + mirror(800, 1090, 360, 600, R(-180, -300, 360, 600, "#e6f0f4", 0, 0) + G(`scale(${lk})`, lion(0, 290, .5, t)));
  w += manoel(t, Object.assign({ x: 370, y: 1720, s: .95, mic: false, shirt: "#a8b4a2", armPts: [[-185, -640], [-200, -720 - lift * 110]], hold: "dumbbell", brow: .35, look: [0, 0] }, coverFace(t)));
  return cam(540, 1110, 1.2, w) + scrim(.5);
});
// 1 — "a galera que gosta de academia, né?": dois marombeiros no meio do povo
scene(wt(8), wt(9), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#2b2829"/>` + R(110, -100, 860, 900, "url(#screen)", 6, 7);
  const f = Math.sin(t * 5) > 0 ? 1 : 0;
  s += person({ x: 330, y: 1660, s: .78, buff: true, shirt: "#2b6bfb", glasses: false, hair: "none", skin: "#c98f6a", arm: "flex", arm2: f ? "flex" : "down", smile: 1, look: [6, 0] });
  s += person({ x: 760, y: 1680, s: .78, buff: true, shirt: "#d23b2f", glasses: false, hair: "slick", arm: f ? "down" : "flex", arm2: "flex", grin: true, look: [-6, 0] });
  s += audienceRow(1700, 5, 1.4, 21, 0);
  return s;
});
cue(wt(8) + .2, "boing", .6); cue(wt(8) + .85, "boing", .5);
// 2 — "se eu pudesse tomar um comprimido"
scene(wt(9), wt(16), (t, lt) => {
  const has = t >= wt(15) - .1, k = pr(t, wt(15) - .1, .3);
  let s = stageShotNoLect(t, [455, 660, 2.2], { armPts: has ? armPose("chest", "show", ease(k)) : POSE.chest, hold: has ? "pill" : null, look: has ? [-7, -6] : [0, -8], brow: .7, smile: has ? 1 : 0 });
  if (has) for (let i = 0; i < 5; i++) { const a = t * 3 + i * 1.3, r = 150 + 20 * Math.sin(t * 6 + i); s += txt(400 + Math.cos(a) * r, 560 + Math.sin(a) * r, "✦", "bold", 50, GOLD, `opacity="${k}"`); }
  return s;
});
cue(wt(15), "pop", .7, 0, 900); cue(wt(15) + .1, "chime", .35, 0, 1760);
// 3 — "e amanhecer do tamanho do leão, eu tomaria esse comprimido"
scene(wt(16), wt(26), (t, lt) => {
  const poof = wt(17) + .45, big = t >= poof, lk = pr(t, wt(21) - .1, .35);
  let s = bedroom(t, ease(pr(lt, 0, 1.2)));
  if (!big) {
    s += G("translate(262 1660) scale(.68)", face({ blink: true, m: 0 })) + R(120, 1120, 820, 200, "#5a7fa8", 20, 8);
    s += txt(400, 960 - lt * 40, "z", "em", 70, INK) + txt(450, 900 - lt * 50, "Z", "em", 90, INK);
  } else {
    const bounce = Math.abs(Math.sin((t - poof) * 4)) * 10;
    s += manoel(t, { x: 360, y: 1560 - bounce, s: .9, mic: false, buff: true, mane: true, shirt: "#d23b2f", arm: "flex", arm2: "flex", smile: 1, brow: .6, look: [8, 0] });
    if (t >= wt(21) - .1) s += G(`translate(0 ${(1 - ease(lk)) * 500})`, lion(790, 1560, .9, t, t < wt(22) ? 1 : 0));
    if (t >= wt(22)) s += sticker(560, 300, "TAMANHO: LEÃO", -4, pr(t, wt(22), .3));
  }
  const pk = pr(t, poof - .1, .5);
  if (pk > 0 && pk < 1) for (let i = 0; i < 9; i++) { const a = i * .7; s += C(360 + Math.cos(a) * 260 * pk, 1100 + Math.sin(a) * 300 * pk, 90 * (1 - pk) + 40, "#fff", 6, `opacity="${1 - pk}"`); }
  return s;
});
cue(wt(17) + .4, "poof", .9); cue(wt(17) + .45, "boing", .5); cue(wt(21), "thud", .7); cue(wt(22), "pop", .5);
// 4 — "mas tem gente que gosta. Me expliquem aí, vocês que gostam"
scene(wt(26), wt(37), (t, lt) => stageShot(t, [540, 760, 1.6], { armPts: t < wt(31) ? armPose("down", "shrug", ease(pr(lt, 0, .4))) : armPose("shrug", "point", ease(pr(t, wt(31), .3))), arm: t < wt(31) ? "shrug" : "point", brow: .5, smirk: 1, look: t < wt(31) ? [0, 0] : [-7, 2] }));
// 5 — "se eu for na academia só domingo, das 10 ao meio-dia"
scene(wt(37), wt(48), (t, lt) => {
  let s = gymBg(t) + `<rect x="-600" y="-400" width="2280" height="2800" fill="#000" opacity=".35"/>`;
  s += calendar(540, 650, 1.05, t >= wt(43) - .1 ? [6] : [], pr(t, wt(43) - .1, .9));
  const ck = ease(pr(t, wt(45), wt(48) - wt(45) - .1));
  s += G(`translate(0 0) scale(1)`, clock(540, 1180, 230, 10 + 2 * ck, (ck * 120) % 60));
  s += txt(540, 1500, ck < .02 ? "10h" : ck > .98 ? "12h" : "…", "blk", 90, "#fff", `stroke="${INK}" stroke-width="10" paint-order="stroke"`);
  return s;
});
cue(wt(43), "pop", .6); for (let k = 0; k < 8; k++) cue(wt(45) + k * .16, "tick", .7);
// 6 — "eu vou ficar do tamanho do leão em quanto tempo?" (pausa longa)
function gymMirror(t, o) {
  let s = gymBg(t);
  const lk = pr(t, wt(54) - .1, .4);
  s += mirror(770, 820, 440, 760, R(-220, -380, 440, 760, "#e6f0f4", 0, 0) + (t >= wt(54) - .1 ? G(`translate(0 0) scale(${back(lk)})`, lion(0, 340, .6, t)) : ""));
  const lift = Math.abs(Math.sin(t * 3.2));
  s += manoel(t, Object.assign({ x: 330, y: 1580, s: .82, mic: false, shirt: "#a8b4a2", armPts: [[-185, -640], [-200, -720 - lift * 120]], hold: "dumbbell", look: [9, -2], sweat: true }, o));
  return s;
}
scene(wt(48), wt(58), (t, lt) => {
  let s = gymMirror(t, { brow: .6 });
  if (t >= wt(57) - .1) for (let i = 0; i < 3; i++) { const k = pr(t, wt(57) - .1 + i * .35, .3); if (k > 0) s += G(`scale(1)`, `<g transform="translate(${[160, 540, 960][i]} ${[760, 640, 720][i]}) scale(${back(k)})">${qmark(0, 0, .8, [-12, 8, -6][i])}</g>`); }
  return s;
});
cue(wt(54), "pop", .5); cue(wt(57), "boing", .4); cue(wt(57) + .35, "boing", .35); cue(wt(57) + .7, "boing", .3);
// 7 — "Quanto tempo?" (ele espera a resposta)
scene(wt(58), wt(60), (t, lt) => stageShotNoLect(t, [540, 650, 2.6], { arm: "ear", armPts: armPose("down", "ear", ease(pr(lt, 0, .35))), brow: 1, look: [-6, 0], smirk: 1 }));
// 8 — "Nunca, nunca vou ficar do tamanho do leão"
scene(wt(60), wt(68), (t, lt) => gymMirror(t, { sad: 1, brow: 0, look: [6, 4], armPts: [[-150, -560], [-180, -460]] }) + stamp(640, 760, wt(60) + .05, t, "NUNCA"));
cue(wt(60), "scratch", .8); cue(wt(60) + .05, "thud", 1.0);
// 9 — "indo na academia só de domingo, meditando na academia. Das 10 à meio-dia."
scene(wt(68), wt(81), (t, lt) => {
  let s = gymBg(t);
  const ck = ease(pr(t, wt(77), wt(80) - wt(77) + .4));
  s += G("translate(0 0)", clock(880, 560, 110, 10 + 2 * ck, (ck * 120) % 60));
  s += calendar(390, 560, .55, [6], 1);
  const med = t >= wt(74) - .15;
  if (!med) s += manoel(t, { x: 540, y: 1560, s: .85, mic: false, armPts: POSE.hold, hold: "dumbbell", look: [-6, -8], brow: .4 });
  else {
    const fl = Math.sin(t * 2.4) * 14;
    s += manoel(t, { x: 540, y: 1600 + fl, s: .85, mic: false, sit: true, armPts: POSE.lap, arm2: "lap", blink: true, smile: 1, brow: .2 });
    const k = pr(t, wt(74) - .15, .5);
    s += txt(540 + Math.sin(t * 2) * 30, 900 - (t * 40 % 120), "ommm…", "em", 100, GOLD, `stroke="${INK}" stroke-width="8" paint-order="stroke" opacity="${k}"`);
    s += G(`translate(220 1450)`, item("dumbbell", 0, 0)) + G(`translate(860 1470)`, item("dumbbell", 0, 0));
  }
  return s;
});
cue(wt(74) - .1, "poof", .5); cue(wt(74), "chime", .4, 0, 880); for (let k = 0; k < 8; k++) cue(wt(77) + k * .17, "tick", .6);
// 10 — "Você está entendendo?"
scene(wt(81), wt(84), (t, lt) => stageShotNoLect(t, [540, 650, 2.5], { wink: t > wt(83), smirk: 1, brow: .5, arm: "point", armPts: armPose("down", "point", ease(pr(lt, 0, .3))) }));
// 11 — "Aí você vem aqui para a igreja," (domingo, 10h)
scene(wt(84), wt(91), (t, lt) => {
  let s = churchOut(t, 10, 0);
  const k = ease(pr(lt, 0, 2.6)), x = lerp(1250, 560, k), sc = lerp(.8, .5, ease(pr(lt, 2.0, 1.6)));
  s += fiel({ x, y: 1600 - (k < 1 ? stand(t) : 0), s: sc, armPts: POSE.hold, hold: "bible", look: [-8, 0], smile: 1, blink: blinkAt(t, .7), flip: false });
  s += sticker(540, 250, "DOMINGO · 10h", 3, pr(t, wt(87), .3));
  return s;
});
cue(wt(87), "pop", .5);
// 12 — "assiste o culto. Presta atenção no que nós estamos falando."
scene(wt(91), wt(101), (t, lt) => {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#d9cdb8"/>` + R(60, 220, 960, 520, "#efe5d3", 10, 7);
  const ck = pr(t, wt(91), wt(101) - wt(91));
  s += clock(880, 360, 90, 10 + 2 * ck, (ck * 120) % 60) + txt(400, 420, "CULTO", "blk", 110, "#a5473a");
  const nod = t >= wt(94) ? Math.sin(t * 6) * 6 : 0, eyes = t >= wt(94);
  s += fiel({ x: 540, y: 1780, s: 1.0, armPts: POSE.chest, hold: "bible", look: [0, nod * .8], brow: eyes ? .9 : .3, smile: eyes ? 0 : 1 });
  s += pew(1440) + audienceRow(1820, 4, 1.5, 61, 0);
  if (t >= wt(94)) s += sticker(540, 690, "PRESTA ATENÇÃO", -3, pr(t, wt(94), .3), "#fff", 64);
  return s;
});
cue(wt(94), "pop", .5);
// 13 — "E vai embora." → a semana inteira sem nada
scene(wt(101), CTA, (t, lt) => {
  let s = churchOut(t, 12, 0);
  const k = ease(pr(lt, 0, 1.5)), x = lerp(560, -150, k);
  s += fiel({ x, y: 1600 - stand(t), s: lerp(.55, .85, k), arm: "wave", armPts: armPose("up", "wave", Math.sin(t * 9) * .5 + .5), hold: null, smile: 1, flip: true, blink: blinkAt(t) });
  if (t >= wt(103)) s += `<rect x="-600" y="-400" width="2280" height="2800" fill="#000" opacity="${.45 * pr(t, wt(103), .3)}"/>` + calendar(540, 900, 1.05, [6], pr(t, wt(103), .8));
  return s;
});
cue(wt(103), "pop", .6);
ctaScene(CTA, FIM, "BÍBLIA", "Quantos dias você abre a Bíblia na semana?");
endScene(FIM, DUR);
