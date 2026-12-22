// Nº 8 "E os boletos?" (Adoração) — voz do culto original de 19/01/2025, 1,15x. Os boletos têm perna e perseguem o rapaz.
const CTA = 40.3, FIM = 43.3, DUR = 46.6;
CFG = { title: [["E os", "blk"], ["boletos,", "blk"], ["mano?", "em"]], titleEnd: wt(9) - .1, cta: CTA, emph: ["tesouro", "céu?", "céu,", "céu.", "IPVA", "IPTU", "carnê", "arcanjo,", "dinheiro?", "dinheiro.", "pessoa.", "coração?", "boleto"], shakes: [wt(21), wt(55)], capY: 1640, noCap: [] };
const ceu = t => `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + presence(540, 120, .8, t) + [[120, 1500, 2], [540, 1580, 2.3], [980, 1500, 2]].map(([x, y, s]) => cloud(x, y, s)).join("") + `<rect y="1590" width="1080" height="400" fill="#fff"/>`;
const sala2 = () => BG("#dfe6d8", "#a8845a") + R(640, 560, 330, 830, "#8a5a3a", 10, 9) + R(670, 590, 270, 770, "#a8703c", 6, 6) + C(905, 990, 18, GOLD, 6) + R(740, 1060, 130, 30, "#2b2829", 6, 5) + R(90, 560, 330, 250, "url(#sky)", 8, 9) + P("M255 560 L255 810", "none", 7);
// 0 — capa: cercado de boletos, olhando para a câmera
scene(0, wt(9), (t, lt) => sala2() + boleto(180, 1390, 1.05, t, "IPVA", { anda: 1, braco: 1, cor: "#d23b2f", lx: 5 }) + boleto(910, 1390, 1.05, t + .4, "IPTU", { anda: 1, braco: 1, cor: "#e88a3a", lx: -5 }) + cara(t, Object.assign({ x: 540, y: 1740, s: 1.05, sad: .7, brow: .5, sweat: true, armPts: POSE.chest, arm2: "chest" }, coverFace(t))) + boleto(280, 1690, .8, t + .8, "LUZ", { anda: 1, lx: 5 }) + boleto(810, 1690, .8, t + 1.2, "ÁGUA", { anda: 1, lx: -5 }) + scrim(.55));
cue(wt(1), "boing", .4);
// 1 — "querendo juntar tesouro lá no céu"
scene(wt(9), wt(16), (t, lt) => {
  const k = ease(pr(lt, 0, 1.6)), y = lerp(1700, 1290, k);
  let s = `<rect width="1080" height="1920" fill="url(#sky)"/>` + presence(700, 260, .8, t) + P("M-600 1700 L1680 1700 L1680 2400 L-600 2400 Z", "#9cc873", 7) + P("M250 1760 L250 500 M400 1760 L400 500", "none", 20, `stroke="#a8703c"`) + [0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => P(`M250 ${1700 - i * 120} L400 ${1700 - i * 120}`, "none", 16, `stroke="#a8703c"`)).join("");
  s += bau(720, 640, 1.2, 1) + cloud(720, 800, 1.9) + bau(520 + 60 * k, y - 640 - 60 * k, .55, 0) + cara(t, { x: 325, y, s: .8, smile: 1, grin: k > .9, look: [8, -9], brow: 1, armPts: POSE.chest, arm2: "up" });
  return s;
});
cue(wt(12), "chime", .5, 0, 1318); cue(wt(15), "choir", .35, 0, 1);
// 2 — "sendo que o IPVA já venceu, o IPTU já chegou, o carnê, na sua casa"
scene(wt(16), wt(31), (t, lt) => {
  const a = ease(pr(t, wt(19) - .1, .6)), b = ease(pr(t, wt(23) - .1, .6)), c = ease(pr(t, wt(27) - .1, .5));
  let s = sala2() + (a > 0 ? R(640, 560, 330, 830, "#cfe8f4", 10, 9) + P("M640 560 L560 620 L560 1450 L640 1390 Z", "#a8703c", 8) : "");
  s += cara(t, { x: 230, y: 1670, s: .88, look: [9, 0], brow: a ? 1.2 : .2, sad: a ? .8 : 0, sweat: a > 0, m: 0, armPts: a ? POSE.up : POSE.down, arm2: b ? "up" : "down", blink: a ? false : blinkAt(t) });
  if (a) s += boleto(lerp(1200, 780, a), 1330, 1.15, t, "IPVA", { anda: a < 1, braco: 1, cor: "#d23b2f", lx: -6, boca: 1 });
  if (b) s += boleto(lerp(1250, 930, b), 1560, 1.0, t, "IPTU", { anda: b < 1, braco: 1, cor: "#e88a3a", lx: -6 });
  if (c) for (let i = 0; i < 8; i++) { const k = pr(c, i * .08, .4); s += G(`translate(${470 + i * 38} ${1530 - i * 9}) rotate(${(i % 2 ? 9 : -9)}) scale(1 ${k})`, R(-22, -190, 44, 190, i % 2 ? "#fffdf4" : "#e9f0ff", 3, 6) + P("M-10 -150 L10 -150 M-10 -120 L10 -120", "none", 4)); }
  return s + (t >= wt(21) && t < wt(26) ? stamp(560, 470, wt(21), t, "VENCIDO") : "") + (c ? sticker(560, 440, "CARNÊ", -4, pr(t, wt(27), .3)) : "");
});
cue(wt(19) - .1, "thud", .8); cue(wt(21), "thud", 1); cue(wt(23) - .1, "boing", .6); for (let i = 0; i < 6; i++) cue(wt(27) + i * .06, "flip", .5);
// 3 — "vou levar lá para o céu pra pagar?" (guichê do céu)
scene(wt(31), wt(44), (t, lt) => {
  const k = ease(pr(lt, 0, 1.4)), no = t >= wt(43) - .05;
  let s = ceu(t) + G("translate(800 1500) scale(.85)", G("rotate(-16)", E(-190, -700, 170, 70, "#fff", 7)) + G("rotate(16)", E(190, -700, 170, 70, "#fff", 7)) + person({ robe: "#f6f2e8", hair: "bun", glasses: false, skin: "#f1c9a5", look: [-8, 0], brow: no ? 1 : .4, smile: no ? 0 : 1, armPts: no ? POSE.show : POSE.down, blink: blinkAt(t, .9) }) + E(0, -1050, 90, 24, "none", 10, `stroke="${GOLD}"`));
  s += R(560, 1220, 560, 360, "#efe5d3", 10, 9) + R(540, 1190, 600, 50, "#c9a04a", 8, 8) + txt(830, 1420, "CAIXA DO CÉU", "blk", 58, INK);
  const x = lerp(-160, 260, k); s += cara(t, { x, y: 1650 - (k < 1 ? Math.abs(Math.sin(t * 8)) * 16 : 0), s: .85, look: [8, -3], smile: no ? 0 : 1, sad: no ? .8 : 0, brow: .8, armPts: POSE.chest, arm2: "chest" });
  for (let i = 0; i < 6; i++) s += R(x - 85 + (i % 2) * 10, 1130 - i * 30, 190, 34, ["#fffdf4", "#ffe3dc", "#e9f0ff"][i % 3], 4, 6);
  return s + (no ? G(`translate(540 400) rotate(-3) scale(${back(pr(t, wt(43) - .05, .25))})`, R(-430, -140, 860, 260, "#d23b2f", 26, 10) + txt(0, -30, "NÃO ACEITAMOS", "blk", 92, "#fff") + txt(0, 76, "BOLETO", "blk", 104, GOLD)) : "");
});
cue(wt(36), "choir", .4, 0, 1.4); cue(wt(43) - .05, "thud", .8); cue(wt(43), "coin", .5);
// 4 — "Vou pedir para o anjo, o arcanjo, vir me mandar dinheiro?"
scene(wt(44), wt(55), (t, lt) => {
  const d = t >= wt(51);
  let s = sala2() + presence(560, 140, .8, t) + (d ? money(t, 24, 7) : "") + cara(t, { x: 540, y: 1690, s: .98, look: [0, -12], grin: d, brow: 1.2, armPts: d ? POSE.up : POSE.chest, arm2: d ? "up" : "chest", blink: false });
  return s + (d ? "" : balloonText(540, 470, 720, 200, ["Manda um Pix,", "arcanjo!"], pr(t, wt(47), .25), 74));
});
cue(wt(47), "pop", .6); for (let i = 0; i < 7; i++) cue(wt(51) + i * .13, "coin", .6);
// 5 — "Não, é você mesmo que vai ter que ter dinheiro"
scene(wt(55), wt(65), (t, lt) => {
  const f = ease(pr(lt, .1, .35));
  let s = sala2() + G(`translate(0 ${(1 - f) * -700}) rotate(-5 540 760)`, R(300, 520, 480, 560, "#fffdf4", 10, 10) + R(300, 520, 480, 110, "#d23b2f", 10, 8) + txt(540, 600, "BOLETO", "blk", 78, "#fff") + `<text x="340" y="720" class="med" font-size="44" fill="#555">Pagador:</text>` + txt(540, 850, "VOCÊ", "blk", 150, INK) + Array.from({ length: 30 }, (_, i) => R(345 + i * 13, 930, i % 3 ? 4 : 8, 100, INK, 0, 0)).join(""));
  return s + cara(t, { x: 540, y: 2040, s: .95, look: [0, -12], sad: 1, brow: .3, sweat: true, blink: false });
});
cue(wt(55), "scratch", 1); cue(wt(55) + .4, "thud", .9);
// 6 — "É a mesma pessoa: o pai, o marido, o profissional, o ministro aqui na igreja"
scene(wt(65), wt(85), (t, lt) => {
  const T0 = [70, 72, 74, 76].map(wt), N = ["PAI", "MARIDO", "PROFISSIONAL", "MINISTRO"], F = ["#f3e3cf", "#ffd9df", "#d6e4f2", "#e4d9f0"], all = t >= wt(81);
  let s = `<rect width="1080" height="1920" fill="#2b2829"/>`;
  [0, 1, 2, 3].forEach(i => {
    const x = (i % 2) * 540, y = 180 + Math.floor(i / 2) * 690, on = t >= T0[i] - .05, k = back(pr(t, T0[i] - .05, .3)), cx = x + 270, by = y + 640;
    s += `<clipPath id="k${i}"><rect x="${x + 14}" y="${y + 14}" width="512" height="662" rx="26"/></clipPath>` + R(x + 14, y + 14, 512, 662, on ? F[i] : "#3f3b3d", 26, 8);
    if (!on) { s += txt(cx, y + 400, "?", "blk", 200, "#6a6567"); return; }
    let g = cara(t, { x: cx - (i === 3 ? 0 : 60), y: by + 200, s: .7 * k, grin: all, smile: 1, brow: .5, shirt: "#2b6bfb", suit: i === 2 ? "#33415c" : null, armPts: i === 1 ? POSE.show : i === 3 ? POSE.chest : POSE.down, arm2: i === 0 ? "open" : i === 3 ? "chest" : null });
    if (i === 0) g += person({ x: cx + 150, y: by + 60, s: .4, shirt: "#e8b04a", hair: "curly", glasses: false, grin: true, armPts: POSE.up, arm2: "up", skin: "#e9b98f" });
    if (i === 1) g += [0, 1, 2].map(j => P(`M${cx - 225} ${y + 330} L${cx - 250 + j * 26} ${y + 230}`, "none", 7, `stroke="#5aa05a"`) + C(cx - 252 + j * 28, y + 220 - (j % 2) * 16, 24, "#d23b2f", 6)).join("");
    if (i === 2) g += R(cx + 60, by - 200, 170, 120, "#8a5a3a", 10, 8) + P(`M${cx + 115} ${by - 200} q30 -44 60 0`, "none", 10);
    if (i === 3) g += violao(cx + 10, by - 170, .95, 62);
    s += `<g clip-path="url(#k${i})">${g}</g>` + R(x + 40, y + 40, 460, 78, "#fff", 39, 7) + txt(cx, y + 97, N[i], "blk", 48, INK);
  });
  return s + (t < wt(70) ? sticker(540, 110, "A MESMA PESSOA", -4, pr(t, wt(67), .3)) : all ? sticker(540, 110, "A MESMA PESSOA", -4, pr(t, wt(81), .3)) : "");
});
cue(wt(67), "pop", .6); [70, 72, 74, 76].forEach((i, k) => cue(wt(i), "pop", .7, 0, 500 + k * 130)); cue(wt(81), "chime", .5, 0, 1318);
// 7 — "o que vai pro céu, o que recebe boleto pra pagar, é a mesma pessoa" (metade céu, metade boleto)
scene(wt(85), wt(100), (t, lt) => {
  const b = pr(t, wt(92) - .1, .35), m = t >= wt(98);
  let s = `<rect width="540" height="1920" fill="url(#sky)"/><rect x="540" width="540" height="1920" fill="#c9bfae"/>` + `<clipPath id="ce"><rect width="540" height="1920"/></clipPath><g clip-path="url(#ce)">` + presence(200, 420, .8, t) + cloud(200, 1500, 1.6) + cloud(430, 1600, 1.6) + `</g>`;
  s += cara(t, { x: 540, y: 1690, s: 1.05, smile: m ? 1 : 0, brow: .5, look: m ? [0, 0] : b ? [9, 0] : [-9, -8], armPts: POSE.show, arm2: b ? "open" : "down" }) + `<g clip-path="url(#ce)">` + E(540, 640, 120, 30, "none", 14, `stroke="${GOLD}"`) + G("rotate(-14 440 1000)", E(330, 960, 170, 66, "#fff", 7)) + `</g>`;
  if (b) s += boleto(890, 1010, 1.15 * back(b), t, "CONTAS", { braco: 1, cor: "#d23b2f", lx: -6, boca: 1 }) + boleto(910, 1490, .8 * back(b), t, "LUZ", { anda: 1, lx: -6 });
  return s + P("M540 0 L540 480 M540 1720 L540 1920", "none", 10) + txt(270, 330, "CÉU", "blk", 110, INK) + (b ? txt(810, 330, "BOLETO", "blk", 100, INK) : "") + (m ? out(540, 480, "=", 200, GOLD) : "");
});
cue(wt(87), "chime", .4, 0, 1046); cue(wt(92) - .1, "boing", .6); cue(wt(98), "pop", .7);
// 8 — "Só que onde está a motivação do seu coração?" (bússola no peito)
scene(wt(100), wt(109), (t, lt) => {
  let s = `<rect width="1080" height="1920" fill="#23283a"/>` + cara(t, { x: 540, y: 2060, s: 1.5, brow: .8, look: [0, 10], blink: false }) + G(`translate(540 1200) scale(${1.9 + Math.sin(t * 6) * .06})`, P("M0 90 C-170 -30 -110 -160 0 -75 C110 -160 170 -30 0 90 Z", "#e0564a", 6));
  s += C(540, 1180, 120, "#fff", 9) + G(`translate(540 1180) rotate(${Math.sin(lt * 3.4) * 130 + lt * 150})`, P("M0 -95 L26 0 L-26 0 Z", "#d23b2f", 6) + P("M0 95 L26 0 L-26 0 Z", "#cfd6dc", 6)) + C(540, 1180, 12, INK, 0);
  return s;
});
for (let i = 0; i < 8; i++) cue(wt(100) + i * .36, "tick", .6);
// 9 — "Em juntar tesouros aqui ou juntar tesouros no céu?"
scene(wt(109), CTA, (t, lt) => {
  const u = ease(pr(t, wt(115), .8)), T = pr(t, wt(111), .5);
  let s = `<rect width="1080" height="960" fill="url(#sky)"/><rect y="960" width="1080" height="960" fill="#7a6248"/>` + (u ? presence(540, 460, u * .95, t) : "") + cloud(540, 760, 2.3) + bau(540, 620, 1.25, Math.max(.01, u), { luz: u }) + P("M0 960 L1080 960", "none", 9);
  s += bau(780, 1430, 1.05, 1, { luz: .15 }) + [0, 1, 2].map(i => { const a = t * (4 + i) + i * 2; return G(`translate(${780 + Math.cos(a) * 170} ${1250 + Math.sin(a * 1.4) * 70})`, E(-13, 0, 15, 20 * Math.abs(Math.sin(t * 20)) + 4, "#d8cfc0", 5) + E(13, 0, 15, 20 * Math.abs(Math.sin(t * 20)) + 4, "#d8cfc0", 5)); }).join("");
  s += G(`translate(300 1230) rotate(${lerp(60, -90, u) + (u < 1 ? 0 : Math.sin(t * 5) * 4)})`, setaR(0, 0, 1.5, 0)) + C(300, 1230, 64, "#fff", 8) + G("translate(300 1236) scale(.55)", P("M0 60 C-110 -20 -70 -110 0 -50 C70 -110 110 -20 0 60 Z", "#e0564a", 8));
  return s + sticker(780, 1090, "AQUI", 4, T, "#fff", 70) + (u ? sticker(540, 330, "NO CÉU", -4, u) : "");
});
cue(wt(111), "pop", .5); cue(wt(115), "choir", .6, 0, 1.8); cue(wt(117), "chime", .6, 0, 1568);
ctaScene(CTA, FIM, "TESOURO", "Onde está o seu tesouro?");
endScene(FIM, DUR);
