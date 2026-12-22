const D = window.DATA || {words:[],mouth:[],dur:84};
const W = D.words;
const INK = "#1d1a17", SKIN = "#f1c9a5", HAIR = "#2b2420", SHIRT = "#a8b4a2", PANTS = "#3b3d44", GOLD = "#F2C766";
const FPS = 15;
let T = 0;
// ------------------------------------------------------------ util
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const lerp = (a, b, k) => a + (b - a) * k;
const ease = k => { k = clamp(k, 0, 1); return k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; };
const back = k => { k = clamp(k, 0, 1); const c = 1.7; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); };
const pr = (t, a, d) => clamp((t - a) / d, 0, 1);
function wt(i) { return W[i] ? W[i].t : 0; }
function mouthAt(t) { const i = Math.floor(t * FPS); return D.mouth[i] || 0; }
function rnd(i) { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
// contorno preto padrão, só quando o "extra" não traz a própria cor (atributo repetido no SVG: vale o primeiro, e a cor se perdia)
const SK = ex => /(^|\s)stroke=/.test(ex) ? "" : `stroke="${INK}"`;
function P(d, fill = "none", sw = 7, extra = "") { return `<path d="${d}" fill="${fill}" ${SK(extra)} stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`; }
function C(x, y, r, fill, sw = 7, extra = "") { return `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${SK(extra)} stroke-width="${sw}" ${extra}/>`; }
function E(x, y, rx, ry, fill, sw = 7, extra = "") { return `<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" ${SK(extra)} stroke-width="${sw}" ${extra}/>`; }
function R(x, y, w, h, fill, rx = 0, sw = 7, extra = "") { return `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" ${SK(extra)} stroke-width="${sw}" ${extra}/>`; }
function G(tr, inner) { return `<g transform="${tr}">${inner}</g>`; }
function cam(x, y, s, inner) { return G(`translate(540 900) scale(${s}) translate(${-x} ${-y})`, inner); }
function txt(x, y, s, cls, size, fill, extra = "") { return `<text x="${x}" y="${y}" class="${cls}" font-size="${size}" fill="${fill}" text-anchor="middle" ${extra}>${s}</text>`; }
function limb(pts, w, fill) { const d = "M" + pts.map(p => p.join(" ")).join(" L"); return `<path d="${d}" fill="none" stroke="${INK}" stroke-width="${w + 14}" stroke-linecap="round" stroke-linejoin="round"/><path d="${d}" fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`; }

// ------------------------------------------------------------ personagem genérico (pés em 0,0; ~1000 de altura)
const POSE = {
  down: [[-132, -545], [-122, -425]], open: [[-195, -600], [-285, -655]], point: [[-205, -665], [-320, -700]],
  up: [[-170, -820], [-185, -975]], wave: [[-180, -800], [-215, -950]], chest: [[-150, -560], [-45, -620]],
  shrug: [[-180, -560], [-265, -585]], phone: [[-170, -580], [-120, -720]], pat: [[-190, -560], [-300, -470]],
  drink: [[-170, -590], [-30, -700]], show: [[-200, -640], [-235, -800]], flex: [[-265, -700], [-215, -880]],
  chin: [[-150, -600], [-40, -760]], ear: [[-185, -700], [-118, -860]], scratch: [[-200, -760], [-90, -990]],
  hold: [[-170, -560], [-200, -560]], lap: [[-120, -560], [-60, -470]], type: [[-150, -560], [-160, -620]],
};
function armPose(a, b, k) { const A = POSE[a], B = POSE[b]; return [[lerp(A[0][0], B[0][0], k), lerp(A[0][1], B[0][1], k)], [lerp(A[1][0], B[1][0], k), lerp(A[1][1], B[1][1], k)]]; }
function face(o) {
  let s = "";
  const hx = 0, hy = -860, m = o.m || 0, br = o.brow || 0, sad = o.sad || 0, look = o.look || [0, 0];
  if (o.mane) { let d = ""; for (let i = 0; i < 18; i++) { const a = i / 18 * Math.PI * 2, r = i % 2 ? 175 : 225; d += (i ? "L" : "M") + (hx + Math.cos(a) * r) + " " + (hy + 20 + Math.sin(a) * r * 1.05); } s += P(d + "Z", "#c7782e") + C(hx, hy + 20, 150, "#e09a45", 0); }
  if (o.hair === "bun") s += C(hx, hy - 150, 52, "#3b2a22");
  s += C(hx - 106, hy + 6, 22, o.skin || SKIN) + C(hx + 106, hy + 6, 22, o.skin || SKIN);
  s += E(hx, hy, 108, 122, o.skin || SKIN);
  // cabelo
  if (o.hair === "slick") {
    s += P(`M${hx - 112} ${hy - 10} Q${hx - 125} ${hy - 135} ${hx} ${hy - 138} Q${hx + 120} ${hy - 135} ${hx + 114} ${hy - 20} Q${hx + 90} ${hy - 95} ${hx - 20} ${hy - 92} Q${hx - 90} ${hy - 90} ${hx - 112} ${hy - 10} Z`, "#141214");
    s += P(`M${hx - 40} ${hy - 120} Q${hx + 20} ${hy - 130} ${hx + 70} ${hy - 105}`, "none", 6, `stroke="#fff" opacity=".7"`);
  } else if (o.hair === "bun") {
    s += P(`M${hx - 112} ${hy + 10} Q${hx - 125} ${hy - 135} ${hx} ${hy - 140} Q${hx + 125} ${hy - 135} ${hx + 112} ${hy + 10} Q${hx + 95} ${hy - 80} ${hx} ${hy - 88} Q${hx - 95} ${hy - 80} ${hx - 112} ${hy + 10} Z`, "#3b2a22");
  } else if (o.hair === "none") {
  } else if (o.hair === "curly") {
    for (let i = 0; i < 9; i++) { const a = Math.PI * (0.95 + i * 0.14); s += C(hx + Math.cos(a) * 105, hy - 30 + Math.sin(a) * 105, 42, "#5b3f2a"); }
    s += E(hx, hy - 96, 100, 46, "#5b3f2a", 0);   // franja acima dos olhos
  } else {
    s += P(`M${hx - 112} ${hy - 20} Q${hx - 122} ${hy - 130} ${hx - 10} ${hy - 136} Q${hx + 104} ${hy - 140} ${hx + 116} ${hy - 40} Q${hx + 118} ${hy - 12} ${hx + 108} ${hy + 8} Q${hx + 100} ${hy - 70} ${hx + 30} ${hy - 76} Q${hx - 40} ${hy - 86} ${hx - 62} ${hy - 56} Q${hx - 96} ${hy - 46} ${hx - 104} ${hy + 14} Z`, HAIR);
    s += P(`M${hx - 70} ${hy - 118} l-14 -22 M${hx - 20} ${hy - 132} l-6 -24 M${hx + 34} ${hy - 130} l8 -22`, "none", 9);
  }
  if (o.beard) s += P(`M${hx - 104} ${hy + 10} Q${hx - 100} ${hy + 150} ${hx} ${hy + 160} Q${hx + 100} ${hy + 150} ${hx + 104} ${hy + 10} Q${hx + 70} ${hy + 60} ${hx + 40} ${hy + 50} Q${hx} ${hy + 40} ${hx - 40} ${hy + 50} Q${hx - 70} ${hy + 60} ${hx - 104} ${hy + 10} Z`, "#4a3322");
  // sobrancelhas
  const by = hy - 48 - br * 14;
  s += P(`M${hx - 86} ${by + 4 + sad * 10} Q${hx - 56} ${by - 10 - sad * 4} ${hx - 22} ${by + 2 - sad * 12 + (o.frown || 0) * 14}`, "none", 15);
  s += P(`M${hx + 22} ${by + 2 - sad * 12 + (o.frown || 0) * 14} Q${hx + 56} ${by - 10 - sad * 4} ${hx + 86} ${by + 4 + sad * 10 - (o.wink ? 8 : 0)}`, "none", 15);
  // olhos
  const ey = hy - 6;
  const eye = (x, closed) => closed ? P(`M${x - 12} ${ey} Q${x} ${ey + 8} ${x + 12} ${ey}`, "none", 7) : E(x + look[0], ey + look[1], 8, 11, INK, 0);
  s += eye(hx - 50, o.blink) + eye(hx + 50, o.blink || o.wink);
  if (o.glasses !== false) {
    s += R(hx - 90, hy - 36, 80, 58, "rgba(255,255,255,.18)", 16, 7) + R(hx + 10, hy - 36, 80, 58, "rgba(255,255,255,.18)", 16, 7);
    s += P(`M${hx - 10} ${hy - 12} L${hx + 10} ${hy - 12} M${hx - 90} ${hy - 14} L${hx - 104} ${hy - 4} M${hx + 90} ${hy - 14} L${hx + 104} ${hy - 4}`, "none", 7);
  }
  s += P(`M${hx - 2} ${hy + 14} Q${hx + 14} ${hy + 42} ${hx - 8} ${hy + 48}`, "none", 6);
  if (o.sweat) s += P(`M${hx + 120} ${hy - 70} Q${hx + 100} ${hy - 30} ${hx + 120} ${hy - 20} Q${hx + 140} ${hy - 30} ${hx + 120} ${hy - 70} Z`, "#9fd6f2", 5);
  if (o.blush) s += E(hx - 70, hy + 40, 22, 12, "#e88a8a", 0, `opacity=".6"`) + E(hx + 70, hy + 40, 22, 12, "#e88a8a", 0, `opacity=".6"`);
  if (o.cheeks) s += E(hx, hy + 80, 70 * o.cheeks + 30, 40 * o.cheeks + 10, o.skin || SKIN, 6);
  if (o.puff) for (const d of [-1, 1]) s += C(hx + d * 74, hy + 58, 26 + 22 * o.puff, o.skin || SKIN, 6) + E(hx + d * 80, hy + 60, 20, 12, "#e88a8a", 0, `opacity=".55"`);   // bochechas cheias de ar
  // boca
  const my = hy + 74, sm = o.smile || 0;
  if (o.grin) {
    s += P(`M${hx - 52} ${my - 8} Q${hx} ${my + 60} ${hx + 52} ${my - 8} Z`, "#fff", 6);
    s += P(`M${hx - 46} ${my + 6} L${hx + 46} ${my + 6}`, "none", 4) + C(hx + 26, my + 14, 7, GOLD, 3);
  } else if (m < .16) s += P(`M${hx - 30} ${my} Q${hx} ${my + sm * 16} ${hx + 30} ${my - (o.smirk || 0) * 10}`, "none", 7);
  else {
    const rx = 18 + 12 * m, ry = 6 + 24 * m;
    s += E(hx, my + ry * .3, rx, ry, "#5b1d1d", 6) + E(hx, my + ry * .9, rx * .55, ry * .35, "#d9737a", 0);
  }
  return s;
}
function item(kind, x, y, k = 0) {
  // objeto na mão (centro da mão em x,y); k = animação (ex.: nível da água, gole)
  if (kind === "pill") return G(`translate(${x} ${y - 40}) rotate(-30)`, R(-24, -55, 48, 110, "#fff", 24, 6) + `<path d="M-21 0 L21 0 L21 30 Q21 52 0 52 Q-21 52 -21 30 Z" fill="#d23b2f"/>` + R(-24, -55, 48, 110, "none", 24, 6));
  if (kind === "glass") { const lv = clamp(1 - k, 0, 1); return G(`translate(${x + 10} ${y - 70})`, `<path d="M-34 -60 L-26 60 L26 60 L34 -60 Z" fill="#dff1fb" opacity=".85"/>` + (lv > 0 ? `<path d="M${-26 - 8 * lv} ${60 - 115 * lv} L-26 60 L26 60 L${26 + 8 * lv} ${60 - 115 * lv} Z" fill="#6fc0ea" opacity=".9"/>` : "") + P("M-34 -60 L-26 60 L26 60 L34 -60", "none", 6) + P("M-20 -40 L-16 30", "none", 5, `stroke="#fff" opacity=".8"`)); }
  if (kind === "bible") return G(`translate(${x} ${y - 20}) rotate(-8)`, R(-48, -66, 96, 132, "#3a2a2a", 8, 6) + R(-40, -58, 80, 116, "none", 6, 3, `stroke="${GOLD}"`) + P("M0 -36 L0 20 M-18 -18 L18 -18", "none", 6, `stroke="${GOLD}"`));
  if (kind === "basket") return G(`translate(${x} ${y + 60})`, P("M-70 -40 Q-70 -110 0 -110 Q70 -110 70 -40", "none", 8) + P("M-90 -40 L90 -40 L70 60 L-70 60 Z", "#d23b2f") + P("M-60 -10 L60 -10 M-55 25 L55 25", "none", 4) + C(-30, -55, 22, "#f2c14e", 5) + R(5, -80, 40, 40, "#7fbf6a", 6, 5));
  if (kind === "pointer") return P(`M${x} ${y} L${x - 230} ${y - 150}`, "none", 12, `stroke="#8a5a2a"`) + P(`M${x} ${y} L${x - 230} ${y - 150}`, "none", 3);
  if (kind === "dumbbell") return G(`translate(${x} ${y}) rotate(-10)`, R(-55, -8, 110, 16, "#555", 6, 4) + R(-75, -30, 26, 60, "#333", 6, 5) + R(49, -30, 26, 60, "#333", 6, 5));
  if (kind === "melon") return G(`translate(${x + 40} ${y - 40})`, E(0, 0, 95, 75, "#3f8a3a") + P("M-60 -40 Q0 -70 60 -40 M-80 0 Q0 -30 80 0 M-60 40 Q0 10 60 40", "none", 6, `stroke="#2a5a26"`));
  if (kind === "mouse") return R(x - 20, y - 10, 40, 60, "#ddd", 18, 5);
  return "";
}
function person(o) {
  // o: x,y,s, arm, arm2, armPts, m, mic, shirt, suit, robe, flip, hold, hold2, holdK, buff, sit
  let s = "";
  const shirt = o.shirt || SHIRT, sk = o.skin || SKIN, bf = o.buff ? 1 : 0;
  const AW = bf ? 74 : 44, SW = bf ? 74 : 58, SX = bf ? 168 : 102;
  const [el, ha] = o.armPts || POSE[o.arm || "down"];
  const sl = o.buff ? null : (o.suit || o.robe || shirt);   // manga (regata não tem)
  let legs = "";
  if (o.sit) {
    legs = P(`M-230 -30 Q-240 -150 -90 -140 L90 -140 Q240 -150 230 -30 Q120 10 0 -10 Q-120 10 -230 -30 Z`, o.pants || PANTS) + E(-150, -30, 50, 22, "#222") + E(150, -30, 50, 22, "#222");
  } else if (o.robe) {
    s += P(`M-120 -700 Q-150 -350 -170 -10 L170 -10 Q150 -350 120 -700 Q0 -745 -120 -700 Z`, o.robe);
    s += E(-50, -8, 42, 18, "#3b2a20") + E(50, -8, 42, 18, "#3b2a20");
  } else {
    s += R(-64, -430, 54, 400, o.pants || PANTS, 10) + R(10, -430, 54, 400, o.pants || PANTS, 10);
    s += E(-44, -20, 52, 24, "#222") + E(44, -20, 52, 24, "#222");
  }
  const torso = bf ? `M-190 -705 Q-205 -560 -112 -405 L112 -405 Q205 -560 190 -705 Q0 -770 -190 -705 Z` : `M-120 -700 Q-130 -560 -106 -405 L106 -405 Q130 -560 120 -700 Q0 -748 -120 -700 Z`;
  if (!o.robe || o.sit) s += P(torso, o.suit || shirt);
  if (bf) s += P("M-80 -640 Q-40 -600 0 -640 Q40 -600 80 -640 M-60 -540 L60 -540 M0 -700 L0 -480", "none", 5, `opacity=".45"`);
  if (o.suit) s += P(`M-30 -730 L0 -560 L30 -730`, "#fff", 6) + P(`M-8 -690 L8 -690 L14 -580 L0 -560 L-14 -580 Z`, "#b02a2a", 5);
  s += R(-26 - bf * 20, -770, 52 + bf * 40, 52, sk, 8, 6);
  s += face(o);
  const bic = (e, sh) => bf ? C(lerp(sh[0], e[0], .55), lerp(sh[1], e[1], .55) - 18, 46, sk, 6) : "";
  if (o.mic) {
    s += limb([[SX, -690], [160, -560], [122, -712]], AW, sk) + (sl ? limb([[SX, -690], [122, -640]], SW, sl) : "");
    s += P(`M122 -712 L96 -768`, "none", 26) + P(`M122 -712 L96 -768`, "none", 14, `stroke="#2a2a2e"`) + C(92, -776, 18, "#3a3a40", 6);
    s += C(122, -710, 25, sk, 6);
  } else if (o.arm2 || o.arm2Pts) {
    const [e2, h2] = o.arm2Pts || POSE[o.arm2]; const e = [-e2[0] + (bf ? 60 : 0), e2[1]], h = [-h2[0] + (bf ? 60 : 0), h2[1]];
    s += limb([[SX, -690], e, h], AW, sk) + bic(e, [SX, -690]) + (sl ? limb([[SX, -690], [lerp(SX, e[0], .35), lerp(-690, e[1], .35)]], SW, sl) : "") + C(h[0], h[1], 26 + bf * 10, sk, 6);
    if (o.hold2) s += item(o.hold2, h[0], h[1], o.holdK || 0);
  } else {
    s += limb([[SX, -690], [SX + 24, -545], [SX + 14, -425]], AW, sk) + (sl ? limb([[SX, -690], [SX + 10, -630]], SW, sl) : "") + C(SX + 14, -425, 26 + bf * 10, sk, 6);
  }
  const e1 = bf ? [el[0] - 60, el[1]] : el, h1 = bf ? [ha[0] - 60, ha[1]] : ha;
  s += limb([[-SX, -690], e1, h1], AW, sk) + bic(e1, [-SX, -690]) + (sl ? limb([[-SX, -690], [lerp(-SX, e1[0], .35), lerp(-690, e1[1], .35)]], SW, sl) : "");
  s += C(h1[0], h1[1], 26 + bf * 10, sk, 6);
  if ((o.arm || "") === "point") s += P(`M${h1[0] - 18} ${h1[1] - 4} l-48 -10`, "none", 16) + P(`M${h1[0] - 18} ${h1[1] - 4} l-48 -10`, "none", 6, `stroke="${sk}"`);
  if (o.phone) s += R(h1[0] - 30, h1[1] - 95, 60, 110, "#1f2430", 12, 6) + R(h1[0] - 22, h1[1] - 86, 44, 84, "#7fb6e6", 6, 0);
  if (o.hold) s += item(o.hold, h1[0], h1[1], o.holdK || 0);
  if (o.sit) s = G("translate(0 270)", s) + legs;
  return G(`translate(${o.x || 0} ${o.y || 0}) scale(${(o.flip ? -1 : 1) * (o.s || 1)} ${o.s || 1})`, s);
}
function blinkAt(t, off = 0) { const p = (t + off) % 3.3; return p > 3.15; }
function bob(t) { return Math.sin(t * 7) * 4 * mouthAt(t); }
function manoel(t, o) {
  const m = mouthAt(t);
  return person(Object.assign({ m, mic: true, blink: blinkAt(t), y: (o.y || 0) + bob(t) }, o, { y: (o.y || 0) + bob(t) }));
}
// ------------------------------------------------------------ cenários
function lectern(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, P(`M0 -540 L0 -30`, "none", 16) + P(`M0 -30 L-70 0 M0 -30 L70 0 M0 -30 L0 0`, "none", 10) + P(`M-130 -600 L130 -618 L118 -538 L-118 -522 Z`, "#2a2a2e")); }
function guitar(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, P("M-6 -330 L6 -330 L6 -150 L-6 -150 Z", "#5a3a22") + P("M0 -160 C-60 -160 -70 -110 -45 -85 C-85 -55 -75 0 0 0 C75 0 85 -55 45 -85 C70 -110 60 -160 0 -160 Z", "#d9a45a") + C(0, -80, 18, "#3a2618") + R(-14, -360, 28, 34, "#3a2618", 4)); }
function stage(t, o = {}) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#2b2829"/>`;
  s += R(110, -300, 860, 1570, "url(#screen)", 6, 7);
  s += `<rect x="-600" y="1240" width="2280" height="380" fill="#c4b6a5"/>` + P("M-600 1240 L1680 1240", "none", 7);
  s += P("M80 1420 Q300 1395 520 1430 T980 1410", "none", 4, `opacity=".5"`);
  s += `<rect x="-600" y="1610" width="2280" height="70" fill="#6b3f2a" stroke="${INK}" stroke-width="7"/>` + `<rect x="-600" y="1680" width="2280" height="900" fill="#1e1b1c"/>`;
  s += guitar(240, 1320, 1.0) + P("M760 1330 L760 1050 M720 1060 L800 1060", "none", 8) + P("M740 1330 L720 1350 M780 1330 L800 1350", "none", 6);
  s += P("M-40 1560 L80 1470 L210 1520 L200 1600 Z", "#232224") + P("M900 1590 L1020 1500 L1120 1540 L1110 1620 Z", "#232224");
  return s;
}
function audienceRow(y, n, s, seed, dark) {
  let r = "";
  for (let i = 0; i < n; i++) {
    const x = (i + .5) * 1080 / n + (rnd(seed + i) - .5) * 30;
    const hc = ["#2b2420", "#4a3526", "#151313", "#6b5a4a", "#8a7a6a"][Math.floor(rnd(seed + i * 3) * 5)];
    const sc = ["#3e4a5c", "#6b4a4a", "#55605a", "#2e2e34", "#7a6a5a"][Math.floor(rnd(seed + i * 7) * 5)];
    r += P(`M${x - 85 * s} ${y + 140 * s} Q${x - 80 * s} ${y + 40 * s} ${x} ${y + 30 * s} Q${x + 80 * s} ${y + 40 * s} ${x + 85 * s} ${y + 140 * s} Z`, sc, 6);
    r += C(x, y - 20 * s, 52 * s, hc, 6);
  }
  return r + (dark ? `<rect x="0" y="${y - 90 * s}" width="1080" height="${400 * s}" fill="#000" opacity="${dark}"/>` : "");
}
function money(t, n, seed) {
  let s = "";
  for (let i = 0; i < n; i++) {
    const x = rnd(seed + i) * 1080, sp = 180 + rnd(seed + i * 2) * 160, y = ((t * sp + rnd(seed + i * 5) * 1900) % 2100) - 120, a = Math.sin(t * 3 + i) * 35;
    s += G(`translate(${x} ${y}) rotate(${a})`, R(-46, -24, 92, 48, "#7fbf6a", 6, 5) + C(0, 0, 13, "#5a9a4a", 4) + `<text x="0" y="9" font-size="24" text-anchor="middle" class="bold" fill="#2d5a22">$</text>`);
  }
  return s;
}
function prosperityChurch(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#prosp)"/>`;
  for (let i = 0; i < 5; i++) { const a = -30 + i * 15 + Math.sin(t * 1.5 + i) * 8; s += G(`translate(${140 + i * 200} -80) rotate(${a})`, `<path d="M-40 0 L40 0 L200 1500 L-200 1500 Z" fill="#ffe9a8" opacity=".13"/>`); }
  s += R(120, 260, 840, 190, "#1b0b28", 30, 8) + txt(540, 395, "PROSPERIDADE", "blk", 120, GOLD, `stroke="#7a4a00" stroke-width="3" style="filter:drop-shadow(0 0 18px #ffcc55)"`);
  s += `<rect x="-600" y="1260" width="2280" height="400" fill="#c9a04a"/>` + P("M-600 1260 L1680 1260", "none", 7) + `<rect x="-600" y="1650" width="2280" height="900" fill="#1a0d22"/>`;
  s += P("M-600 1650 L1680 1650", "none", 7);
  for (let i = 0; i < 6; i++) s += G(`translate(${120 + i * 170} 1300)`, P("M-30 0 L30 0 L22 70 L-22 70 Z", GOLD, 6) + C(0, -10, 26, "#ffd76a", 6));
  const k = Math.sin(t * 6) * .5 + .5;
  s += person({ x: 540, y: 1480, s: .95, suit: "#e0b23c", hair: "slick", glasses: false, grin: true, arm: "up", arm2: "up", armPts: armPose("up", "wave", k), skin: "#e9b98f", blink: blinkAt(t, 1.2) });
  s += money(t, 22, 5);
  return s;
}
function palio(x, y, s, t, shake) {
  const j = shake ? Math.sin(t * 40) * 3 : 0;
  let c = P("M-330 -40 L-330 -150 Q-325 -175 -290 -180 L-180 -185 Q-120 -290 -20 -295 L120 -295 Q190 -290 250 -190 L320 -170 Q345 -160 345 -120 L345 -40 Z", "#ece7dc");
  c += P("M-160 -190 Q-110 -272 -30 -275 L-30 -190 Z", "#a9cbe0", 6) + P("M-10 -275 L110 -275 Q170 -270 220 -192 L-10 -190 Z", "#a9cbe0", 6);
  c += P("M-20 -190 L-20 -60", "none", 6) + C(-250, -130, 14, "#b9863a", 0, `opacity=".8"`) + C(180, -90, 20, "#a8743a", 0, `opacity=".7"`) + C(60, -150, 10, "#a8743a", 0, `opacity=".7"`);
  c += P("M290 -120 l40 22 M290 -98 l40 -22", "none", 10, `stroke="#9aa0a6"`) + P("M290 -120 l40 22 M290 -98 l40 -22", "none", 3);
  c += R(-345, -70, 80, 26, "#9aa0a6", 6, 5) + R(-80, -110, 120, 44, "#fff", 6, 5) + txt(-20, -78, "2005", "blk", 30, INK);
  c += C(-200, -40, 62, "#222") + C(-200, -40, 26, "#9aa0a6", 6) + C(210, -40, 62, "#222") + C(210, -40, 26, "#9aa0a6", 6);
  return G(`translate(${x + j} ${y}) scale(${s})`, c);
}
function smoke(x, y, t, n) { let s = ""; for (let i = 0; i < n; i++) { const p = ((t * .9 + i / n) % 1); s += C(x - p * 160, y - p * 90 - Math.sin(p * 9) * 10, 20 + p * 46, "#9a9a9a", 5, `opacity="${(1 - p) * .9}"`); } return s; }
function crosses(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sunset)"/>` + C(540, 1080, 170, "#ffd38a", 0, `opacity=".9"`);
  for (let i = 0; i < 6; i++) s += P(`M${200 + i * 120 + Math.sin(t + i) * 20} ${360 + (i % 3) * 50} q14 -12 28 0 q14 -12 28 0`, "none", 5);
  s += P("M-600 1500 Q100 1080 540 1040 Q980 1080 1680 1500 L1680 2400 L-600 2400 Z", "#2a1d22");
  const cr = (x, y, h) => R(x - 14, y - h, 28, h, "#1a1214", 3, 4) + R(x - h * .32, y - h * .78, h * .64, 26, "#1a1214", 3, 4);
  s += cr(540, 1060, 420) + cr(330, 1130, 300) + cr(750, 1130, 300);
  return s;
}
function cloud(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, P("M-150 40 Q-190 40 -185 0 Q-180 -45 -120 -40 Q-110 -100 -40 -95 Q0 -140 60 -100 Q130 -110 135 -45 Q190 -40 185 5 Q180 40 140 40 Z", "#fff", 7)); }
function landRover(x, y, s, a) {
  let c = P("M-330 -50 L-330 -270 Q-330 -300 -300 -300 L230 -300 Q270 -300 280 -260 L300 -170 L340 -160 Q360 -155 360 -120 L360 -50 Z", "#2f4a3a");
  c += P("M-310 -290 L-310 -330 L250 -330 L250 -300", "none", 9) + P("M-250 -330 L-250 -300 M-100 -330 L-100 -300 M50 -330 L50 -300 M200 -330 L200 -300", "none", 6);
  c += R(-300, -275, 160, 90, "#a9cbe0", 6, 6) + R(-120, -275, 160, 90, "#a9cbe0", 6, 6) + P("M60 -275 L220 -275 L255 -185 L60 -185 Z", "#a9cbe0", 6);
  c += R(330, -150, 40, 26, "#f6e28a", 6, 5) + P("M-330 -110 L360 -110", "none", 6, `stroke="#d8d8d8"`) + P("M-330 -110 L360 -110", "none", 2);
  c += C(-200, -50, 70, "#1c1c1c") + C(-200, -50, 30, "#cfcfcf", 6) + C(220, -50, 70, "#1c1c1c") + C(220, -50, 30, "#cfcfcf", 6);
  c += txt(-20, -140, "LAND ROVER", "blk", 34, "#e8e3d6");
  return G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, c);
}
function stamp(x, y, t0, t, word = "NÃO") {
  if (t < t0) return "";
  const k = pr(t, t0, .18), sc = lerp(2.4, 1, back(k)), op = clamp(k * 3, 0, 1);
  const hw = Math.max(230, word.length * 52 + 70);
  return G(`translate(${x} ${y}) rotate(-12) scale(${sc})`, `<g opacity="${op}">` + R(-hw, -95, hw * 2, 190, "none", 22, 16, `stroke="#d22d2d"`) + `<text x="0" y="52" text-anchor="middle" class="blk" font-size="150" fill="#d22d2d">${word}</text></g>`);
}
function disciple(x, y, s, t, i) {
  const b = Math.abs(Math.sin(t * 4 + i)) * 10;
  return G(`translate(${x} ${y - b}) scale(${s})`, P("M-60 0 Q-70 -200 -40 -300 L40 -300 Q70 -200 60 0 Z", "#2a1d22", 5) + C(0, -340, 46, "#2a1d22", 5) + P(`M70 10 L95 -360`, "none", 9));
}
function sea(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="1500" fill="url(#sky)"/><rect x="-600" y="1100" width="2280" height="1400" fill="url(#sea)"/>` + P("M-600 1100 L1680 1100", "none", 6);
  for (let i = 0; i < 9; i++) { const y = 1180 + i * 90, x = ((i * 237 + t * 60) % 1300) - 150; s += P(`M${x} ${y} q30 -20 60 0 q30 -20 60 0`, "none", 6, `stroke="#cfe8f2"`); }
  return s;
}
function island(x, y) { return G(`translate(${x} ${y})`, P("M-360 0 Q-300 -180 -160 -220 Q-40 -330 80 -250 Q220 -240 330 -80 Q360 -20 380 0 Z", "#9a8566") + P("M-360 0 L380 0", "none", 6) + P("M120 -250 L120 -330", "none", 10) + R(30, -400, 190, 80, "#e8dcc2", 8, 6) + txt(125, -347, "PATMOS", "blk", 40, INK)); }
function heli(x, y, t, s) {
  const r = Math.sin(t * 40) * 160;
  return G(`translate(${x} ${y}) scale(${s})`, P("M-150 -30 Q-150 -120 -40 -120 L60 -120 Q140 -110 150 -40 Q150 20 60 30 L-90 30 Q-150 25 -150 -30 Z", "#e7b93a") + P("M140 -60 L360 -80 L360 -50 L150 -20 Z", "#e7b93a") + R(340, -120, 26, 80, "#e7b93a", 8, 6) + P("M-100 -70 Q-100 -105 -50 -105 L20 -105 L20 -40 L-100 -40 Z", "#a9cbe0", 6) + P("M0 -120 L0 -150", "none", 10) + P(`M${-r} -155 L${r} -155`, "none", 10) + P("M-110 30 L-110 60 M70 30 L70 60 M-150 62 L120 62", "none", 8));
}
function john(o) { return person(Object.assign({ robe: "#7a5a3a", hair: "curly", beard: true, glasses: false, skin: "#d9a57e" }, o)); }
function lampScene(t, lt) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#141110"/>`;
  s += C(380, 1150, 520, "url(#lamp)", 0);
  const look = lt > .35 ? [6, 4] : [-5, 8], shake = lt > .55 ? Math.sin(lt * 18) * 18 : 0;
  s += G(`translate(${shake} 0)`, john({ x: 600, y: 1640, s: .9, arm: "chest", arm2: "down", look, brow: lt > .4 ? .3 : 0, frown: lt > .4 ? .6 : 0, blink: blinkAt(lt, .4) }));
  s += P("M120 1320 L1000 1300 L1020 1420 L100 1440 Z", "#4a3322") + P("M330 1300 L690 1290 L700 1340 L320 1350 Z", "#efe3c4", 5);
  s += P("M380 1316 q30 -10 60 0 q30 10 60 0 M380 1330 q40 -8 90 0", "none", 3);
  s += E(250, 1300, 60, 20, "#8a5a2a") + P(`M300 1290 Q320 ${1240 + Math.sin(lt * 20) * 6} 312 1222 Q302 1260 300 1290 Z`, "#ffcf55", 4);
  s += `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#vig)"/>`;
  return s;
}
function dawn(t, lt) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#dawn)"/>`;
  const rot = t * 6;
  for (let i = 0; i < 14; i++) s += G(`translate(540 1000) rotate(${rot + i * 360 / 14})`, `<path d="M-30 0 L30 0 L80 -1400 L-80 -1400 Z" fill="#fff3c8" opacity=".35"/>`);
  s += C(540, 1010, 200, "#fff3c8", 0) + C(540, 1010, 150, "#ffe7a0", 0);
  s += P("M-600 1500 Q100 1100 540 1060 Q980 1100 1680 1500 L1680 2400 L-600 2400 Z", "#5d6b46");
  s += R(526, 650, 28, 420, "#6b4a2f", 3, 6) + R(426, 760, 228, 28, "#6b4a2f", 3, 6);
  s += P("M-600 1700 Q300 1600 1680 1720 L1680 2400 L-600 2400 Z", "#4a5638");
  return s;
}
function bubble(x, y, w, h, inner, k) {
  const sc = back(k);
  return G(`translate(${x} ${y}) scale(${sc})`, `<clipPath id="bc"><ellipse cx="0" cy="0" rx="${w}" ry="${h}"/></clipPath>` + E(0, 0, w, h, "#fff", 9) + `<g clip-path="url(#bc)">${inner}</g>` + E(0, 0, w, h, "none", 9) + C(w * .25, h + 60, 30, "#fff", 7) + C(w * .38, h + 120, 18, "#fff", 7));
}
function burst(x, y, k) { let s = ""; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, r0 = 80 + k * 200, r1 = r0 + 70; s += P(`M${x + Math.cos(a) * r0} ${y + Math.sin(a) * r0} L${x + Math.cos(a) * r1} ${y + Math.sin(a) * r1}`, "none", 12, `opacity="${1 - k}"`); } return s + txt(x, y + 40, "POP!", "blk", 130, "#fff", `stroke="${INK}" stroke-width="10" paint-order="stroke" opacity="${1 - k * .6}"`); }
function label(x, y, s, a, k) { return G(`translate(${x} ${y}) rotate(${a}) scale(${back(k)})`, R(-s.length * 26 - 30, -62, s.length * 52 + 60, 100, GOLD, 18, 8) + txt(0, 12, s, "blk", 72, INK)); }

// ------------------------------------------------------------ cenas (tempo final, já em 1,15x)
const SC = [];
function scene(t0, t1, fn) { SC.push({ t0, t1, fn }); }
const WIDE = [540, 960, 1.0], MED = [540, 760, 1.75], CLOSE = [540, 600, 3.1];
function camLerp(a, b, k) { return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; }
function stageShot(t, c, mo) { return cam(c[0], c[1], c[2], stage(t) + manoel(t, Object.assign({ x: 540, y: 1480, s: .95 }, mo)) + (c[2] < 1.3 ? lectern(540, 1480, .95) : "")); }
function stageShotNoLect(t, c, mo) { return cam(c[0], c[1], c[2], stage(t) + manoel(t, Object.assign({ x: 540, y: 1480, s: .95 }, mo))); }

// ------------------------------------------------------------ objetos e cenários novos (academia, mercado, escola, água)
function clock(x, y, r, h, m) {
  let s = C(0, 0, r, "#fff", 8);
  for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6; s += P(`M${Math.sin(a) * r * .8} ${-Math.cos(a) * r * .8} L${Math.sin(a) * r * .92} ${-Math.cos(a) * r * .92}`, "none", i % 3 ? 4 : 8); }
  const ah = ((h % 12) + m / 60) * Math.PI / 6, am = m * Math.PI / 30;
  s += P(`M0 0 L${Math.sin(ah) * r * .5} ${-Math.cos(ah) * r * .5}`, "none", 12) + P(`M0 0 L${Math.sin(am) * r * .75} ${-Math.cos(am) * r * .75}`, "none", 7) + C(0, 0, 9, INK, 0);
  return G(`translate(${x} ${y})`, s);
}
function calendar(x, y, s, mark, k = 1) {
  const D7 = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"]; let c = R(-430, -140, 860, 280, "#fff", 22, 8) + R(-430, -140, 860, 70, "#d23b2f", 22, 8) + txt(0, -88, "SEMANA", "bold", 40, "#fff");
  D7.forEach((d, i) => {
    const bx = -390 + i * 112, on = mark.includes(i), kk = clamp(k * 7 - i, 0, 1);
    c += R(bx, -50, 100, 160, on ? GOLD : "#f2ede4", 12, 5) + txt(bx + 50, -10, d, "bold", 28, INK);
    if (on) c += P(`M${bx + 22} 60 l20 22 l38 -48`, "none", 12, `opacity="${kk}"`);
    else if (mark.length && kk > 0) c += P(`M${bx + 25} 30 l50 50 M${bx + 75} 30 l-50 50`, "none", 8, `stroke="#c9c2b6" opacity="${kk}"`);
  });
  return G(`translate(${x} ${y}) scale(${s})`, c);
}
function gymBg(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="1700" fill="#cfd8dc"/>` + `<rect x="-600" y="1300" width="2280" height="1200" fill="#3a3d44"/>` + P("M-600 1300 L1680 1300", "none", 7);
  for (let i = 0; i < 6; i++) s += P(`M${-400 + i * 420} 1300 L${-700 + i * 520} 2400`, "none", 4, `stroke="#2c2e34"`);
  s += R(80, 230, 920, 130, "#2b2829", 14, 7) + txt(540, 325, "ACADEMIA", "blk", 92, GOLD);
  // estante de halteres
  s += R(-40, 1060, 340, 26, "#555", 6, 6) + R(-40, 1170, 340, 26, "#555", 6, 6) + P("M-20 1086 L-20 1300 M280 1086 L280 1300", "none", 10);
  for (let i = 0; i < 4; i++) { s += G(`translate(${20 + i * 75} 1040)`, R(-30, -14, 60, 28, "#333", 8, 5)); s += G(`translate(${20 + i * 75} 1150)`, R(-30, -16, 60, 32, "#444", 8, 5)); }
  // banco de supino
  s += R(760, 1180, 280, 40, "#8a2a2a", 14, 6) + P("M800 1220 L800 1300 M1000 1220 L1000 1300 M780 1060 L780 1180 M1020 1060 L1020 1180", "none", 10) + R(700, 1046, 400, 18, "#888", 6, 5) + R(690, 1010, 40, 90, "#333", 8, 5) + R(1070, 1010, 40, 90, "#333", 8, 5);
  return s;
}
function lion(x, y, s, t, roar = 0) {
  let c = P("M-260 0 Q-300 -320 -120 -430 L130 -430 Q300 -320 260 0 Z", "#e0a24a");
  c += R(-200, -160, 90, 160, "#e0a24a", 30, 7) + R(110, -160, 90, 160, "#e0a24a", 30, 7) + E(-155, -8, 60, 24, "#e0a24a") + E(155, -8, 60, 24, "#e0a24a");
  c += P(`M240 -120 Q380 -${200 + Math.sin(t * 4) * 30} 360 -330`, "none", 18, `stroke="#e0a24a"`) + P(`M240 -120 Q380 -${200 + Math.sin(t * 4) * 30} 360 -330`, "none", 4) + C(360, -340, 30, "#a85a20");
  let d = ""; for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2, r = i % 2 ? 190 : 250; d += (i ? "L" : "M") + (Math.cos(a) * r) + " " + (-560 + Math.sin(a) * r); }
  c += P(d + "Z", "#a85a20") + C(0, -560, 165, "#e8b25c");
  c += C(-115, -690, 34, "#e8b25c") + C(115, -690, 34, "#e8b25c");
  c += E(-55, -590, 12, 16, INK, 0) + E(55, -590, 12, 16, INK, 0) + P("M-30 -530 L30 -530 L0 -500 Z", "#5a2a1a", 6);
  c += roar ? E(0, -450, 50, 30 + roar * 30, "#5b1d1d", 7) : P("M0 -500 L0 -470 M-40 -455 Q-20 -440 0 -470 Q20 -440 40 -455", "none", 6);
  c += P("M-90 -520 l-70 -10 M-90 -505 l-70 10 M90 -520 l70 -10 M90 -505 l70 10", "none", 4);
  return G(`translate(${x} ${y}) scale(${s})`, c);
}
function bedroom(t, sun = 1) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#e9dcc6"/>` + `<rect x="-600" y="1350" width="2280" height="1200" fill="#9b7653"/>` + P("M-600 1350 L1680 1350", "none", 7);
  s += R(600, 300, 360, 420, "url(#dawn)", 10, 8) + C(780, lerp(720, 470, sun), 70, "#ffe7a0", 6) + P("M780 300 L780 720 M600 510 L960 510", "none", 10);
  s += R(120, 1120, 820, 200, "#5a7fa8", 20, 8) + R(100, 960, 60, 400, "#8a5a3a", 10, 7) + R(920, 1060, 60, 300, "#8a5a3a", 10, 7) + R(160, 1060, 200, 80, "#fff", 30, 7);
  return s;
}
function mirror(x, y, w, h, inner) {
  return G(`translate(${x} ${y})`, R(-w / 2 - 20, -h / 2 - 20, w + 40, h + 40, "#8a8f96", 20, 8) + `<clipPath id="mi"><rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}"/></clipPath>` + R(-w / 2, -h / 2, w, h, "#dfeef5", 4, 6) + `<g clip-path="url(#mi)">${inner}</g>` + P(`M${-w / 2 + 40} ${-h / 2 + 60} L${-w / 2 + 140} ${-h / 2 + 10} M${-w / 2 + 40} ${-h / 2 + 130} L${-w / 2 + 210} ${-h / 2 + 30}`, "none", 8, `stroke="#fff" opacity=".7"`));
}
function churchOut(t, h = 10, m = 0) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + `<rect x="-600" y="1400" width="2280" height="1200" fill="#9aa58a"/>` + P("M-600 1400 L1680 1400", "none", 7);
  s += cloud(200, 260, .9) + cloud(880, 380, .7);
  s += R(170, 700, 740, 720, "#efe5d3", 6, 8) + P("M130 720 L540 380 L950 720 Z", "#a5473a") + R(500, 150, 80, 250, "#efe5d3", 0, 7) + R(470, 230, 140, 26, "#efe5d3", 0, 6);
  s += P("M440 1420 L440 1180 Q540 1080 640 1180 L640 1420 Z", "#6b4a2f") + P("M540 1130 L540 1420", "none", 6);
  s += clock(540, 860, 95, h, m) + R(250, 1000, 120, 160, "#a9cbe0", 50, 6) + R(710, 1000, 120, 160, "#a9cbe0", 50, 6);
  return s;
}
function pew(y) { return R(-100, y, 1280, 60, "#7a4e2e", 10, 7) + R(-100, y - 120, 1280, 40, "#7a4e2e", 10, 7); }
function cow(x, y, s, t, chew = 1) {
  const j = Math.sin(t * 9) * 12 * chew;
  let c = R(-80, -230, 50, 230, "#f4f1ea", 14, 6) + R(150, -230, 50, 230, "#f4f1ea", 14, 6) + R(-160, -230, 50, 210, "#e4e0d6", 14, 6) + R(70, -230, 50, 210, "#e4e0d6", 14, 6);
  c += E(0, -340, 280, 160, "#f4f1ea") + P("M-120 -440 Q-60 -470 -40 -400 Q-80 -350 -140 -380 Z", "#2b2829", 0) + P("M60 -300 Q130 -330 150 -260 Q90 -220 50 -250 Z", "#2b2829", 0) + E(-20, -230, 60, 34, "#f2b8c6");
  c += P(`M-270 -360 Q-330 -300 -320 -230`, "none", 10) + C(-322, -222, 16, "#2b2829", 0);
  const hx = 300, hy = -440;
  c += E(hx - 40, hy - 70, 40, 18, "#e4e0d6") + E(hx + 120, hy - 70, 40, 18, "#e4e0d6") + P(`M${hx - 10} ${hy - 90} l-20 -50 M${hx + 90} ${hy - 90} l20 -50`, "none", 12, `stroke="#d9c9a0"`);
  c += E(hx + 40, hy, 110, 120, "#f4f1ea") + E(hx + 40 + j, hy + 95, 95, 58, "#f2b8c6") + C(hx + 10 + j, hy + 95, 10, INK, 0) + C(hx + 70 + j, hy + 95, 10, INK, 0);
  c += E(hx, hy - 20, 10, 14, INK, 0) + E(hx + 80, hy - 20, 10, 14, INK, 0);
  c += P(`M${hx + 100 + j} ${hy + 140} q30 20 60 0 M${hx + 110 + j} ${hy + 150} l40 50 M${hx + 130 + j} ${hy + 146} l60 34`, "none", 6, `stroke="#5a9a4a"`);
  return G(`translate(${x} ${y}) scale(${s})`, c);
}
function field(t) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + C(860, 330, 90, "#ffe7a0", 0) + cloud(250, 300, .9);
  s += P("M-600 1100 Q300 980 1680 1080 L1680 2400 L-600 2400 Z", "#8fbf5a") + P("M-600 1100 Q300 980 1680 1080", "none", 7);
  for (let i = 0; i < 26; i++) { const x = rnd(i) * 1200 - 60, y = 1180 + rnd(i * 3) * 700; s += P(`M${x} ${y} l-10 -40 M${x} ${y} l8 -46 M${x} ${y} l24 -34`, "none", 5, `stroke="#4f8a32"`); }
  s += R(-100, 980, 70, 160, "#8a5a3a", 6, 6) + R(1100, 980, 70, 160, "#8a5a3a", 6, 6) + P("M-100 1020 L1170 1000 M-100 1080 L1170 1060", "none", 10, `stroke="#8a5a3a"`);
  return s;
}
function blackboard(t, inner = "") {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#e3d7be"/>` + `<rect x="-600" y="1330" width="2280" height="1200" fill="#a87a50"/>` + P("M-600 1330 L1680 1330", "none", 7);
  s += R(60, 230, 960, 640, "#5a3a22", 20, 8) + R(90, 260, 900, 580, "#2f4a3c", 8, 6) + R(120, 860, 840, 26, "#5a3a22", 6, 6) + R(700, 846, 80, 18, "#fff", 4, 4);
  s += `<g opacity=".1">` + P("M140 400 Q300 360 500 420 M600 700 Q760 650 940 720", "none", 30, `stroke="#fff"`) + `</g>` + inner;
  s += R(640, 1100, 460, 30, "#8a5a3a", 6, 7) + P("M680 1130 L680 1330 M1060 1130 L1060 1330", "none", 12);
  return s;
}
function chalk(x, y, str, size, k = 1, cls = "chalk") {
  const n = Math.round(str.length * clamp(k, 0, 1));
  return txt(x, y, str.slice(0, n), cls, size, "#f3efe6", `style="font-family:'Inter';font-weight:700;opacity:.92"`);
}
function store(t, sign, col, kind) {
  let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#f3efe6"/>` + `<rect x="-600" y="1330" width="2280" height="1200" fill="#cfc7b8"/>` + P("M-600 1330 L1680 1330", "none", 7);
  for (let i = 0; i < 10; i++) s += P(`M-600 ${1330 + i * 120} L1680 ${1330 + i * 120}`, "none", 3, `opacity=".3"`);
  s += R(-60, 120, 1200, 190, col, 0, 8) + txt(540, 255, sign, "blk", 110, "#fff", `stroke="${INK}" stroke-width="6" paint-order="stroke"`);
  for (let i = 0; i < 9; i++) s += P(`M${-60 + i * 140} 310 l140 0 l-70 70 Z`, i % 2 ? "#fff" : col, 6);
  if (kind === "shelf") {
    for (let r = 0; r < 4; r++) { const y = 560 + r * 200; s += R(-40, y + 110, 1160, 24, "#9a9a9a", 4, 6); for (let i = 0; i < 11; i++) { const c = ["#d23b2f", "#2b6bfb", "#f2c14e", "#5aa05a", "#e88a3a"][Math.floor(rnd(r * 13 + i) * 5)], h = 70 + rnd(r * 7 + i) * 40; s += R(-20 + i * 104, y + 110 - h, 80, h, c, 8, 5); } }
  } else if (kind === "fruit") {
    for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
      const bx = -20 + i * 290, by = 700 + r * 300, c = [["#d23b2f", 34], ["#f2c14e", 30], ["#e88a3a", 32], ["#5aa05a", 30]][(i + r * 2) % 4];
      s += R(bx, by, 250, 170, "#b98a56", 8, 6) + P(`M${bx} ${by + 60} L${bx + 250} ${by + 60} M${bx} ${by + 115} L${bx + 250} ${by + 115}`, "none", 4);
      for (let k = 0; k < 6; k++) s += C(bx + 40 + (k % 3) * 85, by - 10 - Math.floor(k / 3) * 40, c[1], c[0], 5);
    }
  } else {
    for (let i = 0; i < 3; i++) s += R(-20 + i * 380, 560, 330, 560, "#e7eef2", 10, 7) + R(-5 + i * 380, 580, 300, 520, "#bfe0ee", 6, 4) + P(`M${-5 + i * 380} 760 L${295 + i * 380} 760 M${-5 + i * 380} 940 L${295 + i * 380} 940`, "none", 4);
  }
  return s;
}
function lady(o) { return person(Object.assign({ robe: "#7b4a7a", hair: "bun", glasses: false, skin: "#c98f6a" }, o)); }
function cricket(x, y, t) {
  const j = Math.sin(t * 30) * 4;
  let c = E(0, 0, 70, 30, "#5aa05a") + C(-70, -10, 26, "#5aa05a") + P(`M-80 -30 Q-140 -${120 + j} -40 -140 M-75 -32 Q-60 -${130 - j} 30 -130`, "none", 4) + P("M20 10 L70 -50 L110 30 M-20 20 L-40 50 M10 25 L0 55", "none", 6) + C(-78, -16, 5, INK, 0);
  return G(`translate(${x} ${y})`, c) + txt(x + 60, y - 120 - j, "cri cri…", "em", 64, INK);
}
function computer(x, y, s, typed, extra = "") {
  let c = R(-330, -420, 660, 420, "#2a2a2e", 26, 8) + R(-300, -390, 600, 360, "#f7f7f2", 8, 4) + R(-40, 0, 80, 70, "#2a2a2e", 0, 7) + R(-150, 70, 300, 24, "#2a2a2e", 8, 7);
  c += R(-260, -330, 520, 64, "#fff", 32, 5) + C(-222, -298, 14, "none", 5) + P("M-212 -288 l12 12", "none", 5) + `<text x="-190" y="-286" class="med" font-size="30" fill="#333">${typed}</text>`;
  c += extra;
  return G(`translate(${x} ${y}) scale(${s})`, c);
}
function desk(y) { return R(-100, y, 1280, 50, "#8a5a3a", 8, 7) + R(-60, y + 50, 50, 600, "#6b4a2f", 4, 6) + R(1070, y + 50, 50, 600, "#6b4a2f", 4, 6); }
function mayo(x, y, s, a) {
  return G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, R(-110, -260, 220, 300, "#fbf6e8", 40, 8) + R(-120, -300, 240, 70, "#f2c14e", 14, 8) + R(-110, -170, 220, 120, "#2b6bfb", 0, 6) + txt(0, -97, "MAIONESE", "blk", 40, "#fff"));
}
function bottle(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, P("M-30 -380 L30 -380 L34 -300 Q90 -250 90 -170 L90 0 Q90 20 70 20 L-70 20 Q-90 20 -90 0 L-90 -170 Q-90 -250 -34 -300 Z", "#3a1a12") + R(-90, -170, 180, 110, "#d23b2f", 0, 6) + txt(0, -100, "REFRI", "blk", 40, "#fff") + R(-34, -410, 68, 34, "#d23b2f", 6, 6)); }
function mug(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, P("M90 -260 Q190 -250 190 -140 Q190 -40 90 -50", "none", 22) + P("M90 -260 Q190 -250 190 -140 Q190 -40 90 -50", "none", 8, `stroke="#f2c14e"`) + R(-100, -300, 200, 320, "#f2a93a", 18, 8) + P("M-110 -290 Q-120 -360 -60 -350 Q-30 -400 20 -360 Q70 -400 100 -340 Q140 -330 110 -290 Z", "#fff", 7) + P("M-40 -230 L-40 -20 M30 -230 L30 -20", "none", 5, `stroke="#fff" opacity=".6"`)); }
function bigX(x, y, k, r = 150) { const e = back(k); return G(`translate(${x} ${y}) scale(${e})`, P(`M${-r} ${-r} L${r} ${r} M${r} ${-r} L${-r} ${r}`, "none", 56) + P(`M${-r} ${-r} L${r} ${r} M${r} ${-r} L${-r} ${r}`, "none", 36, `stroke="#d22d2d"`)); }
function check(x, y, k) { return G(`translate(${x} ${y}) scale(${back(k)})`, C(0, 0, 46, "#5aa05a", 7) + P("M-22 2 L-6 20 L24 -16", "none", 11, `stroke="#fff"`)); }
function drop(x, y, s, fill = "#6fc0ea") { return G(`translate(${x} ${y}) scale(${s})`, P("M0 -120 Q70 -20 70 30 Q70 100 0 100 Q-70 100 -70 30 Q-70 -20 0 -120 Z", fill, 7) + P("M-30 20 Q-30 60 0 70", "none", 6, `stroke="#fff" opacity=".8"`)); }
function water(t, y0 = 1200) {
  let s = `<rect x="-600" y="${y0}" width="2280" height="1500" fill="url(#sea)"/>` + P(`M-600 ${y0} L1680 ${y0}`, "none", 6);
  for (let i = 0; i < 8; i++) { const y = y0 + 80 + i * 90, x = ((i * 237 + t * 60) % 1300) - 150; s += P(`M${x} ${y} q30 -20 60 0 q30 -20 60 0`, "none", 6, `stroke="#cfe8f2"`); }
  return s;
}
function stars(t, n = 40) { let s = ""; for (let i = 0; i < n; i++) { const x = rnd(i) * 1200 - 60, y = rnd(i * 5) * 1900, tw = .5 + .5 * Math.sin(t * 5 + i); s += C(x, y, 4 + rnd(i * 7) * 6, "#fff", 0, `opacity="${tw}"`); } return s; }
function qmark(x, y, s, a = 0) { return txt(x, y, "?", "blk", 200 * s, GOLD, `stroke="${INK}" stroke-width="10" paint-order="stroke" transform="rotate(${a} ${x} ${y})"`); }
function spot() { return `<rect x="0" y="0" width="1080" height="1920" fill="url(#spot)"/>`; }
function sticker(x, y, str, a, k, fill = GOLD, size = 72) { return G(`translate(${x} ${y}) rotate(${a}) scale(${back(k)})`, R(-str.length * size * .36 - 30, -size * .86, str.length * size * .72 + 60, size * 1.4, fill, 18, 8) + txt(0, size * .17, str, "blk", size, INK)); }

// ------------------------------------------------------------ tanque de Betesda, a gente de hoje, luz (vieram do desenho "sistema")
const PAR = { robe: "#b9925e", shirt: "#b9925e", pants: "#9a7448", hair: "curly", beard: true, glasses: false, skin: "#c98f6a" };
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


// ------------------------------------------------------------ Lote 1: galhinho, céu/campo simples, objetos
const BG = (sky, floor, y = 1380) => `<rect x="-600" y="-400" width="2280" height="2800" fill="${sky}"/><rect x="-600" y="${y}" width="2280" height="1400" fill="${floor}"/>` + P(`M-600 ${y} L1680 ${y}`, "none", 7);
const out = (x, y, s, size, fill = "#fff", cls = "blk", extra = "") => txt(x, y, s, cls, size, fill, `stroke="${INK}" stroke-width="${Math.max(6, size * .1)}" paint-order="stroke" ${extra}`);
function leaf(x, y, s, a, fill = "#6fae4a") { return G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, P("M0 0 Q30 -60 100 -50 Q90 10 0 0 Z", fill, 6) + P("M10 -6 Q50 -30 84 -42", "none", 4)); }
function avocado(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, P("M0 -70 L0 -20", "none", 8) + P("M0 -30 Q34 -20 44 40 Q62 130 0 134 Q-62 130 -44 40 Q-34 -20 0 -30 Z", "#3f7a35") + P("M-20 20 Q-34 60 -26 96", "none", 7, `stroke="#8fc46a"`)); }
function grapes(x, y, s, n = 10) { let c = P("M0 -60 L0 -10", "none", 8); const R4 = [4, 3, 2, 1]; let k = 0; R4.forEach((m, r) => { for (let i = 0; i < m; i++) if (k++ < n) c += C((i - (m - 1) / 2) * 44, r * 38, 25, "#7a3f98", 6) + C((i - (m - 1) / 2) * 44 - 8, r * 38 - 8, 5, "#d9b8ea", 0); }); return G(`translate(${x} ${y}) scale(${s})`, c); }
function galho(x, y, s, t, o = {}) {   // personagem galho: ponta que se liga à árvore em (0,0), cresce para a direita
  const dry = o.dry || 0, col = dry > .5 ? "#7d6a58" : "#a8703c", lf = dry > .5 ? "#a8904a" : "#6fae4a", look = o.look || [0, 0], m = o.m || 0, bl = o.blink ?? blinkAt(t, .6), br = o.brow || 0, sad = o.sad || 0;
  let c = leaf(120, -70, 1, -40, lf) + leaf(400, -40, 1.1, -10, lf);
  if (o.arms) c += limb([[110, 40], [70, 120], o.arms === "up" ? [30, 20] : [110, 170]], 20, col) + limb([[350, 40], [420, 90], o.arms === "up" ? [450, -20] : [360, 160]], 20, col);
  c += P("M-10 -52 Q200 -110 420 -62 Q470 0 420 58 Q200 100 -10 56 Q-24 0 -10 -52 Z", col, 8) + P("M20 -30 Q60 -40 90 -34 M14 24 Q50 34 84 28 M400 10 Q420 4 436 10", "none", 5);
  const ex = [190, 290];
  for (const e of ex) c += bl ? P(`M${e - 24} -14 Q${e} 2 ${e + 24} -14`, "none", 8) : C(e, -18, 34, "#fff", 6) + C(e + look[0], -18 + look[1], 14, INK, 0);
  c += P(`M158 ${-64 - br * 12 + sad * 8} L214 ${-64 - br * 12 - sad * 10} M266 ${-64 - br * 12 - sad * 10} L322 ${-64 - br * 12 + sad * 8}`, "none", 11);
  c += m > .16 ? E(240, 42, 24, 8 + 18 * m, "#5b1d1d", 6) : P(`M212 ${40 + (sad ? 10 : 0)} Q240 ${40 + (o.smile ? 24 : sad ? -12 : 2)} 268 ${40 + (sad ? 10 : 0)}`, "none", 8);
  if (o.fruit) c += o.kind === "uva" ? grapes(380, 130, o.fruit, 10) : avocado(380, 130, o.fruit);
  if (o.band) c += G("translate(60 0) rotate(8)", R(-30, -66, 60, 128, "#f7e3c4", 10, 6) + P("M-14 -14 L14 14 M14 -14 L-14 14", "none", 7));
  if (o.sweat) c += drop(455, -110, .3);
  return G(`translate(${x} ${y}) rotate(${o.rot || 0}) scale(${(o.flip ? -1 : 1) * s} ${s})`, c);
}
function wifi(x, y, s, k, col = INK) { let c = C(0, 0, 16, col, 0); for (let i = 1; i <= 3; i++) c += `<path d="M${-34 * i} ${-34 * i} Q0 ${-62 * i} ${34 * i} ${-34 * i}" fill="none" stroke="${col}" stroke-width="20" stroke-linecap="round" opacity="${k >= i ? 1 : .2}"/>`; return G(`translate(${x} ${y}) scale(${s})`, c); }
function tree(x, y, s, fr = 1) { let c = P("M-70 0 Q-40 -300 -80 -560 L90 -560 Q50 -300 90 0 Q130 30 160 40 L-150 40 Q-100 30 -70 0 Z", "#8a5a2f", 8); for (const [a, b, r] of [[-220, -660, 170], [220, -680, 180], [0, -820, 220], [-120, -760, 170], [130, -800, 170], [0, -640, 170]]) c += C(a, b, r, "#5f9a45", 8); for (const [a, b, r] of [[-220, -660, 160], [220, -680, 170], [0, -780, 210], [0, -660, 170]]) c += C(a, b, r, "#5f9a45", 0); if (fr) for (const [a, b] of [[-240, -600], [-60, -560], [210, -600], [60, -760]]) c += avocado(a, b, .6); return G(`translate(${x} ${y}) scale(${s})`, c); }
function park(t) { let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="url(#sky)"/>` + cloud(220 + Math.sin(t * .4) * 20, 640, .7) + cloud(900, 560, .6) + P("M-600 1230 Q300 1130 1680 1230 L1680 2400 L-600 2400 Z", "#9cc873") + P("M-600 1480 Q400 1400 1680 1520 L1680 1800 Q400 1660 -600 1760 Z", "#e6d5ac"); s += R(60, 860, 22, 420, "#3a3d44", 4, 6) + C(71, 830, 44, "#ffe9a8", 7); return s; }
function bench(x, y, s) { return G(`translate(${x} ${y}) scale(${s})`, R(-240, -150, 480, 34, "#a8703c", 8, 7) + R(-240, -270, 480, 34, "#a8703c", 8, 7) + R(-240, -220, 480, 34, "#a8703c", 8, 7) + P("M-190 -116 L-190 0 M190 -116 L190 0 M-190 -260 L-190 -140 M190 -260 L190 -140", "none", 16)); }
function sciss(x, y, s, a, open) { return G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, G(`rotate(${open * 24})`, P("M0 0 L-26 -260 Q0 -290 16 -250 L22 0 Z", "#cfd6dc", 7) + P("M0 0 Q30 120 60 210", "none", 48) + P("M0 0 Q30 120 60 210", "none", 32, `stroke="#d23b2f"`)) + G(`rotate(${-open * 24})`, P("M0 0 L26 -260 Q0 -290 -16 -250 L-22 0 Z", "#e6ebef", 7) + P("M0 0 Q-30 120 -60 210", "none", 48) + P("M0 0 Q-30 120 -60 210", "none", 32, `stroke="#d23b2f"`)) + C(0, 0, 18, "#8a8f96", 6)); }
function rope(pts, w = 16) { const d = "M" + pts[0].join(" ") + pts.slice(1).map(p => ` Q${p[0]} ${p[1]} ${p[2]} ${p[3]}`).join(""); return P(d, "none", w + 10) + P(d, "none", w, `stroke="#d9b36a"`) + P(d, "none", 4, `stroke="#8a6a2a" stroke-dasharray="6 16"`); }
function balloonText(x, y, w, h, lines, k, size = 54) { return G(`translate(${x} ${y}) scale(${back(k)})`, R(-w / 2, -h / 2, w, h, "#fff", 44, 8) + lines.map((l, i) => txt(0, (i - (lines.length - 1) / 2) * size * 1.2 + size * .36, l, "blk", size, INK)).join("")); }
const mulher = (t, o) => person(Object.assign({ shirt: "#c9587a", hair: "bun", glasses: false, skin: "#d9a57e", pants: "#4a3f5c", blink: blinkAt(t, .7) }, o));
const mix = (a, b, k) => { const h = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)); const A = h(a), B = h(b); return "#" + A.map((v, i) => Math.round(lerp(v, B[i], clamp(k, 0, 1))).toString(16).padStart(2, "0")).join(""); };

// ------------------------------------------------------------ Lote 2: objetos
const eu = (t, o) => manoel(t, Object.assign({ mic: false, m: 0 }, o));
const setaR = (x, y, s, a, col = GOLD) => G(`translate(${x} ${y}) rotate(${a}) scale(${s})`, P("M-90 0 L80 0 M30 -50 L84 0 L30 50", "none", 38) + P("M-90 0 L80 0 M30 -50 L84 0 L30 50", "none", 22, `stroke="${col}"`));
function boleto(x, y, s, t, nome, o = {}) {   // boleto com perna e cara de bravo
  const w = o.anda ? Math.sin(t * 13) * 16 : 0;
  let c = P(`M-45 120 L${-45 + w} 190 l-26 0 M45 120 L${45 - w} 190 l26 0`, "none", 13) + (o.braco ? P("M-105 10 L-160 -50 M105 10 L160 -50", "none", 13) : "") + R(-110, -130, 220, 255, "#fffdf4", 8, 8) + R(-110, -130, 220, 62, o.cor || "#2b6bfb", 8, 7) + txt(0, -84, nome, "blk", 48, "#fff");
  c += C(-38, -18, 24, "#fff", 6) + C(38, -18, 24, "#fff", 6) + C(-34 + (o.lx || 0), -14, 9, INK, 0) + C(34 + (o.lx || 0), -14, 9, INK, 0) + P("M-68 -56 L-16 -38 M68 -56 L16 -38", "none", 11) + (o.boca ? E(0, 34, 24, 15, "#5b1d1d", 6) : P("M-24 38 Q0 22 24 38", "none", 7));
  for (let i = 0; i < 17; i++) c += R(-88 + i * 10.5, 66, i % 3 ? 3 : 6, 44, INK, 0, 0);
  return G(`translate(${x} ${y}) rotate(${o.rot || 0}) scale(${s})`, c);
}
function bau(x, y, s, ab = 1, o = {}) { let c = ""; if (ab) c += `<circle cx="0" cy="-70" r="${230 * ab}" fill="url(#glow)" opacity="${o.luz ?? 1}"/>` + P("M-140 -80 Q-140 -230 0 -230 Q140 -230 140 -80 Z", "#8a5a2a", 8) + P("M-120 -80 Q-60 -150 0 -110 Q60 -160 120 -80 Z", GOLD, 7) + [-70, -20, 30, 75].map((k, i) => C(k, -92 - (i % 2) * 18, 20, "#ffd76a", 5)).join(""); else c += P("M-140 -80 Q-140 -170 0 -170 Q140 -170 140 -80 Z", "#8a5a2a", 8); return G(`translate(${x} ${y}) scale(${s})`, c + R(-150, -80, 300, 160, "#a8703c", 8, 8) + R(-24, -90, 48, 60, GOLD, 6, 6) + P("M-100 -80 L-100 80 M100 -80 L100 80", "none", 8, `stroke="#d9b36a"`)); }
function carro(x, y, s, t, o = {}) {   // carro de aplicativo, sem marca
  const j = o.anda ? Math.sin(t * 26) * 2 : 0; let c = P("M-330 -50 L-330 -150 Q-325 -178 -290 -182 L-200 -190 Q-140 -300 -40 -304 L110 -304 Q190 -296 250 -196 L320 -176 Q345 -166 345 -126 L345 -50 Z", "#f4f1ea", 9) + P("M-172 -196 Q-126 -280 -34 -282 L-34 -196 Z", "#a9cbe0", 6) + P("M-10 -282 L104 -282 Q168 -276 218 -196 L-10 -196 Z", "#a9cbe0", 6);
  c += P("M-22 -196 L-22 -66", "none", 6) + R(-70, -350, 150, 48, GOLD, 10, 7) + txt(5, -314, "APP", "blk", 40, INK) + R(320, -150, 34, 26, "#f6e28a", 6, 5); const q = o.anda ? t * 500 : 0;
  for (const wx of [-205, 212]) c += C(wx, -48, 62, "#222", 8) + G(`translate(${wx} -48) rotate(${q})`, C(0, 0, 28, "#cfd6dc", 6) + P("M-26 0 L26 0 M0 -26 L0 26", "none", 5));
  return G(`translate(${x} ${y + j}) scale(${(o.flip ? -1 : 1) * s} ${s})`, o.flip ? c.replace(/<text[^>]*>APP<\/text>/, G("scale(-1 1)", txt(-5, -314, "APP", "blk", 40, INK))) : c);
}
function bateria(x, y, s, p, col) { const c = col || (p < .25 ? "#e0463a" : p < .6 ? "#f2b63a" : "#5aa05a"); return G(`translate(${x} ${y}) scale(${s})`, R(-34, -122, 68, 26, "#cfd6dc", 6, 7) + R(-80, -100, 160, 220, "#2b2829", 20, 9) + R(-62, 102 - 184 * Math.min(1, p), 124, 184 * Math.min(1, p), c, 10, 0) + txt(0, 24, Math.round(p * 100) + "%", "blk", p >= 1 ? 54 : 58, "#fff", `stroke="${INK}" stroke-width="9" paint-order="stroke"`)); }
function violao(x, y, s, a) { return G(`translate(${x} ${y}) rotate(${a})`, guitar(0, 130 * s, s)); }
const nota = (x, y, s, col = INK) => G(`translate(${x} ${y}) scale(${s})`, E(0, 0, 22, 16, col, 0) + P("M20 0 L20 -80 Q50 -66 52 -36", "none", 8, `stroke="${col}"`));
function notas(t, x, y, n, col = GOLD) { let s = ""; for (let i = 0; i < n; i++) { const u = (t * .5 + i / n) % 1; s += `<g opacity="${1 - u}">` + nota(x + Math.sin(u * 7 + i * 2) * 120 + (i - n / 2) * 50, y - u * 420, .9, col) + `</g>`; } return s; }
function confete(t, n = 40) { let s = ""; for (let i = 0; i < n; i++) { const y = ((t * (160 + rnd(i) * 200) + rnd(i * 3) * 2000) % 2000) - 60; s += G(`translate(${rnd(i * 7) * 1080} ${y}) rotate(${t * 200 + i * 40})`, R(-12, -7, 24, 14, ["#F2C766", "#2b6bfb", "#d23b2f", "#5aa05a", "#c94fc0"][i % 5], 3, 3)); } return s; }

// ------------------------------------------------------------ Lotes 3 a 5: objetos
const ze = (t, o) => person(Object.assign({ shirt: "#e8b04a", hair: "slick", glasses: false, skin: "#e9b98f", pants: "#6fa0c9", blink: blinkAt(t, .8) }, o));
const FL = (c, y = null, c2 = "#9b7653") => `<rect x="-600" y="-400" width="2280" height="2800" fill="${c}"/>` + (y ? `<rect x="-600" y="${y}" width="2280" height="1600" fill="${c2}"/>` + P(`M-600 ${y} L1680 ${y}`, "none", 8) : "");
const placa = (x, y, w, h, linhas, o = {}) => G(`translate(${x} ${y}) rotate(${o.a || 0}) scale(${o.k === undefined ? 1 : back(o.k)})`, R(-w / 2, -h / 2, w, h, o.bg || "#fff", 24, 9) + linhas.map((l, i) => txt(0, (i - (linhas.length - 1) / 2) * (o.s || 70) * 1.15 + (o.s || 70) * .36, l, "blk", o.s || 70, o.cor || INK)).join(""));
const contador = (x, y, nome, val, o = {}) => G(`translate(${x} ${y}) scale(${o.z || 1})`, R(-300, -150, 600, 300, "#111", 30, 10, `stroke="${GOLD}"`) + txt(0, -72, nome, "bold", 46, "#fff") + txt(0, 104, String(val), "blk", o.s || 180, o.cor || GOLD));
const cadeado = (x, y, s, ab = 0) => G(`translate(${x} ${y}) scale(${s})`, P(`M-70 -40 L-70 ${-120 - ab * 50} Q-70 ${-210 - ab * 50} 0 ${-210 - ab * 50} Q70 ${-210 - ab * 50} 70 ${-120 - ab * 50} L70 ${ab ? -90 : -40}`, "none", 54) + P(`M-70 -40 L-70 ${-120 - ab * 50} Q-70 ${-210 - ab * 50} 0 ${-210 - ab * 50} Q70 ${-210 - ab * 50} 70 ${-120 - ab * 50} L70 ${ab ? -90 : -40}`, "none", 34, `stroke="#aab3bb"`) + R(-120, -50, 240, 200, GOLD, 26, 10) + C(0, 30, 26, INK, 0) + P("M0 30 L0 90", "none", 20));
const teia = (x, y, s) => G(`translate(${x} ${y}) scale(${s})`, [0, 22, 45, 68, 90].map(a => `<path d="M0 0 L${Math.cos(a * .01745) * 200} ${Math.sin(a * .01745) * 200}" stroke="#fff" stroke-width="5" opacity=".85"/>`).join("") + [60, 110, 160].map(r => `<path d="M${r} 0 Q${r * .8} ${r * .35} ${r * .7} ${r * .7} Q${r * .35} ${r * .8} 0 ${r}" fill="none" stroke="#fff" stroke-width="5" opacity=".85"/>`).join(""));
const diabinho = (x, y, s, t, i = 0, o = {}) => G(`translate(${x} ${y + (o.fixo ? 0 : Math.sin(t * 5 + i) * 12)}) rotate(${Math.sin(t * 6 + i) * 9}) scale(${s})`, P("M60 60 Q140 80 130 10 L150 20 L132 -16 L108 10 L122 10", "none", 10) + P("M-62 -60 L-84 -124 L-26 -84 Z M62 -60 L84 -124 L26 -84 Z", "#f7e3c4", 7) + C(0, 0, 90, o.cor || "#c0392b", 9) + E(-32, -14, 18, 22, "#ffe27a", 6) + E(32, -14, 18, 22, "#ffe27a", 6) + C(-28, -12, 7, INK, 0) + C(28, -12, 7, INK, 0) + P("M-64 -52 L-16 -34 M64 -52 L16 -34", "none", 10) + (o.triste ? P("M-34 52 Q0 24 34 52", "none", 9) : P("M-42 30 Q0 74 42 30 Q0 46 -42 30 Z", "#fff", 7)));
const pratoV = (x, y, s, comida = "") => G(`translate(${x} ${y}) scale(${s})`, E(0, 0, 210, 60, "#fff", 9) + E(0, -6, 140, 36, "#eef2f4", 5) + comida + P("M-260 -80 L-260 60 M-280 -80 L-280 -30 M-240 -80 L-240 -30 M260 -80 L260 60", "none", 12));
const luzP = (x, y, k, t) => presence(x, y, k, t);
const poeira = (x, y, k, n = 6) => k <= 0 || k >= 1 ? "" : Array.from({ length: n }, (_, i) => C(x + Math.cos(i * 1.05) * 220 * k, y + Math.sin(i * 1.05) * 80 * k, 46 * (1 - k) + 8, "#fff", 6, `opacity="${1 - k}"`)).join("");

// ------------------------------------------------------------ fecho padrão: Comenta PALAVRA → canal + inscreva-se
function ctaScene(t0, t1, word, q) {
  cue(t0 + .15, "pop", .7); for (let k = 0; k < word.length; k++) cue(t0 + .35 + k * .11, "click", .8);
  scene(t0, t1, (t, lt) => {
    let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#efe7d8"/>` + C(540, 1100, 620, "#e4d7c0", 0);
    s += person({ x: 300, y: 1760, s: .95, m: 0, smile: 1, brow: .5, mic: false, arm: "phone", phone: true, blink: blinkAt(t), look: [8, -4] });
    const k = pr(lt, .15, .35), n = Math.min(word.length, Math.floor(clamp(lt - .3, 0, 9) / .11));
    s += G(`translate(690 1000) scale(${back(k)})`, R(-300, -150, 600, 300, "#fff", 34, 8) + C(-205, -50, 50, "#a8b4a2", 6) + `<text x="-130" y="-60" class="bold" font-size="36" fill="#555">você</text>` + `<text x="-130" y="30" class="blk" font-size="${word.length > 10 ? 48 : word.length > 8 ? 58 : word.length > 6 ? 72 : 92}" fill="${INK}">${word.slice(0, n)}${(lt * 2 % 1) < .5 ? "|" : ""}</text>` + P("M-60 150 L-110 230 L20 150", "#fff", 8));
    if (q) { const w = q.split(" "); let L = [q]; if (q.length > 40) { let i = 1; while (w.slice(0, i).join(" ").length < q.length / 2) i++; L = [w.slice(0, i).join(" "), w.slice(i).join(" ")]; } L.forEach((l, i) => s += txt(540, 300 - (L.length - 1 - i) * 60, l, "med", 46, "#4a4440")); }   // pergunta longa: 2 linhas
    s += txt(540, 470, "Comenta", "blk", 110, INK) + txt(540, 620, word + ".", "em", 170, "#b9842c", `stroke="${INK}" stroke-width="4" paint-order="stroke"`);
    return s;
  });
}
function endScene(t0, t1, what = "a pregação", adj = "completa") {   // what: "a pregação", "o vídeo", "a aula"…
  cue(t0 + 1.5, "click", 1.5); cue(t0 + 1.55, "chime", .5, 0, 1568);
  scene(t0, t1, (t, lt) => {
    let s = `<rect x="-600" y="-400" width="2280" height="2800" fill="#1A1C1B"/>`;
    s += txt(540, 560, "SEU MISSIAS · YOUTUBE", "med", 34, "#cdbf9f", `letter-spacing="8"`);
    s += txt(540, 720, "Assista " + what, "blk", 92, "#F3EFE6") + txt(540, 880, adj, "em", 190, GOLD) + txt(540, 1010, "no canal.", "blk", 92, "#F3EFE6");
    const clicked = lt > 1.5;
    s += G(`translate(540 1250) scale(${clicked ? 1 : 1 + Math.sin(lt * 8) * .03})`, R(-250, -70, 500, 140, clicked ? "#3a3d3b" : "#d23b2f", 70, 8) + `<text x="0" y="22" text-anchor="middle" class="bold" font-size="58" fill="#fff">${clicked ? "✓ Inscrito" : "Inscreva-se"}</text>`);
    const ck = ease(pr(lt, .4, 1.0));
    s += G(`translate(${lerp(900, 640, ck)} ${lerp(1650, 1290, ck)}) scale(${clicked && lt < 1.7 ? .85 : 1})`, P("M0 0 L0 90 L24 68 L42 108 L60 100 L42 62 L76 60 Z", "#fff", 7));
    return s;
  });
}

// ------------------------------------------------------------ sons marcados pelas cenas (lidos pelo sfx.py)
const CUES = [];
function cue(t, kind, g = 1, pan = 0, f = 0) { CUES.push({ t: +t.toFixed(3), kind, g, pan, f }); }

// ------------------------------------------------------------ legenda (2–4 palavras, ênfase em serifa dourada) e título
let CFG = { title: [], titleEnd: 3.5, emph: [], cta: 999, shakes: [], capY: 1610, noCap: [] };
let BL = [];
function buildBlocks() {
  let cur = [];
  for (let i = 0; i < W.length; i++) {
    const w = W[i], prev = W[i - 1];
    if (cur.length && (cur.length >= 4 || /[.?!]$/.test(prev.w) || (/,$/.test(prev.w) && cur.length >= 2) || w.t - prev.e > .35)) { BL.push(cur); cur = []; }
    cur.push(w);
  }
  if (cur.length) BL.push(cur);
}
function captions(t) {
  if (t > CFG.cta - .05) return "";
  for (const [a, b] of CFG.noCap) if (t >= a && t < b) return "";
  const EM = new Set(CFG.emph.map(x => x.toLowerCase()));
  for (let b = 0; b < BL.length; b++) {
    const a = BL[b][0].t - .05, z = b + 1 < BL.length ? Math.min(BL[b + 1][0].t - .05, BL[b][BL[b].length - 1].e + .6) : BL[b][BL[b].length - 1].e + .6;
    if (t >= a && t < z) {
      const k = back(pr(t, a, .16));
      const parts = BL[b].map(w => EM.has(w.w.toLowerCase()) ? `<tspan class="em">${w.w}</tspan>` : `<tspan>${w.w}</tspan>`).join(" ");
      return G(`translate(540 ${CFG.capY}) scale(${.85 + .15 * k})`, `<text x="0" y="0" text-anchor="middle" class="cap">${parts}</text>`);
    }
  }
  return "";
}
function title(t) {
  if (t > CFG.titleEnd) return "";
  const op = 1 - pr(t, CFG.titleEnd - .3, .3), ys = [205, 320, 460];
  return `<g opacity="${op}">` + CFG.title.map(([str, cls], i) => cls === "em" ? txt(540, ys[i], str, "em", 160, GOLD, `stroke="${INK}" stroke-width="12" paint-order="stroke"`) : txt(540, ys[i], str, "blk", 96, "#fff", `stroke="${INK}" stroke-width="14" paint-order="stroke"`)).join("") + `</g>`;
}
function render(t) {
  T = t;
  const sc = SC.find(s => t >= s.t0 && t < s.t1) || SC[SC.length - 1];
  let art = sc.fn(t, t - sc.t0);
  for (const st of CFG.shakes) if (t >= st && t < st + .3) { const a = (1 - (t - st) / .3) * 22; art = G(`translate(${(rnd(t * 99) - .5) * a} ${(rnd(t * 57) - .5) * a})`, art); }
  document.getElementById("art").innerHTML = G("translate(540 960) scale(1.016) translate(-540 -960)", art);   // folga: o tremido do traço não mostra a borda
  document.getElementById("turb").setAttribute("seed", String(1 + Math.floor(t * FPS) % 7));
  document.getElementById("ui").innerHTML = title(t) + captions(t);
}
function boot() { buildBlocks(); window.render = render; window.getCues = () => ({ cues: CUES, cuts: SC.map(s => s.t0).filter(x => x > .5), dur: SC[SC.length - 1].t1 }); render(0); }

// faixa escura no alto, para o título da capa ler bem sobre cenário cheio
function scrim(op = .55) { return `<linearGradient id="scr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#000" stop-opacity="${op}"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient><rect x="0" y="0" width="1080" height="640" fill="url(#scr)"/>`; }
// boca fechada e olhos abertos no 1º quadro (capa)
function coverFace(t) { return t < .45 ? { m: 0, blink: false, look: [0, 0] } : {}; }
