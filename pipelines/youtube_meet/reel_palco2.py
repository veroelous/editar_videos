"""Reel 9:16 da pregação, identidade "cinema" (ref. snapgram A, 11/12/2026; ver referencias/snapgram_2026_12/ANALISE.md).
Palco recortado em tela cheia, enquadramento que troca por frase (aberto / médio / fechado, corte seco que também esconde
os cortes de conteúdo), desfoque de lente nas bordas e na base, gradação quente, legenda curta no peito com entrada desfocada,
frase de efeito empilhada (sans pequeno + serifa itálica dourada gigante + black gigante), flash na virada, pad suave por baixo.
O 1º quadro é a capa (título empilhado já completo). Mesmo reel.json do reel_palco.py, mais:
  title_stack: [[texto, estilo]]  estilo s / i / b (o título da capa; fica até o fim da 1ª frase ou até "title_until")
  stacks: [{"lines": [[texto, estilo, "frase âncora"]], "hold": s}]  cada linha entra quando a âncora é dita; legenda some
  flash: [["frase âncora", "white" | "invert"]]
  gold: [palavras da legenda em dourado]
  music: true/false (pad), handle: "@perfil" (cartão Seguir no fim, só se informado)
  channel: "Seu Missias" → encerramento obrigatório de todo curto (regra de 14/12/2026): depois do "Comenta PALAVRA",
           "Assista o estudo completo no canal" + botão Inscreva-se (≥ 2,5 s); end_line: troca "Assista o estudo"
  srcfx: [[t0, t1, filtro]] filtro ffmpeg na fonte por trecho (ex.: miniatura do Meet ampliada para 1920x1080)
  framed: true → rosto num cartão (câmera fraca, ex.: Meet) em vez de tela cheia; fundo = o próprio quadro desfocado
  fixw (20/12/2026): [["de", "para"], …] troca palavras mal transcritas na legenda (ex.: "hoje eu tenho" → "eu comi").
  card_wide / lev / walk_px (20/12/2026, pedido do Manoel: zoom forte numa live fraca fica borrado): cartão com
          card_wide px da fonte no plano aberto (720 = altura toda de uma fonte 720p) e card_wide/LEV["M"] no médio;
          ex.: lev={"W":1,"M":1.5,"C":1.5}, cycle="M", walk_px=140 → médio da cintura para cima, abre quando ele anda.
  card_src / src_h / sr / grain (20/12/2026, fonte 720p de palco largo): cartão fechado com card_src px da fonte original,
          ampliado por super-resolução x4 (Real-ESRGAN, ../reels_meet/sr.py); sr_mix = peso (0–1) da ampliação comum misturada
          à super-resolução (0,5 fica natural em rosto pequeno); grain = grão de filme (motion.grain).
  layout: "mid" (pedido do Manoel, 14/12/2026) → vídeo no meio (cartão), título FIXO em cima o tempo todo, legenda embaixo
          do cartão (sem frases empilhadas por cima do rosto). card_w/card_y/caption_y/title_y ajustam as posições.
Uso: reel_palco2.py <reel.json> [cover | sheet]"""
import json, os, sys, math, re, subprocess, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, "/home/user/editar_videos/pipelines/efeitos")
import fx
from fx import eo, eio, pr, tw, F, FS_, text_sprite, blur_reveal, with_alpha, lens_edge_blur, stack_phrase, flash

R = json.load(open(sys.argv[1])); PLAN = json.load(open(R["plan"]))
E = f"{PLAN['proj']}/edit"; WK = f"{E}/work_{PLAN['id']}"; D = json.load(open(f"{WK}/dump.json")); SRC = D["src"]
TRK = json.load(open(f"{WK}/track.json")); SPEED = PLAN.get("speed", 1.0); FPS = 30 / SPEED
W, H = 1080, 1920; SW, SH = 1920, 1080
GOLD = (232, 196, 120); INK = (255, 255, 255)
OUT = R["out"].replace(".mp4", "") + ".mp4"; TMP = OUT + ".tmp2"; os.makedirs(TMP, exist_ok=True)
MODE = sys.argv[2] if len(sys.argv) > 2 else "render"
SRCFX = R.get("srcfx", []); FRAMED = R.get("framed", False); CHN = R.get("channel")
MID = R.get("layout") == "mid"; FRAMED = FRAMED or MID
def pre(ts):
    for a_, b_, f_ in SRCFX:
        if a_ <= ts < b_: return f_ + ","
    return ""
def norm(s): return re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())

# ------------------------------------------------------------------ trecho (igual ao reel_palco.py)
ws = [w for w in D["words"] if w["blk"] in R["blks"]]
def find_in(lst, ph, last=False, start=0):
    n = norm(ph).split(); k = len(n)
    for i in range(start, len(lst) - k + 1):
        if [norm(w["text"]) for w in lst[i:i + k]] == n: return i + k - 1 if last else i
    raise KeyError(ph)
a = find_in(ws, R["from"]) if R.get("from") else 0; b = find_in(ws, R["to"], True) if R.get("to") else len(ws) - 1
drop = set()
for f_, t_ in R.get("skip", []): drop |= set(range(find_in(ws, f_), find_in(ws, t_, True) + 1))
ws = [w for j, w in enumerate(ws) if a <= j <= b and j not in drop]
rg = D["ranges"]; segs = []
for w in ws:
    r = rg[w["rk"]]; s0 = r["s"] + (w["start"] - r["o"]); s1 = r["s"] + (min(w["end"], w["start"] + 1.2) - r["o"])   # palavra esticada pelo ASR (silêncio) não entra
    if segs and segs[-1][3] == (w["rk"], w["i"] - 1): segs[-1][1] = s1; segs[-1][2].append((w, s0, s1)); segs[-1][3] = (w["rk"], w["i"])
    else: segs.append([s0, s1, [(w, s0, s1)], (w["rk"], w["i"])])
o = 0.0; SEG = []; WR = []
for s0, s1, lst, _ in segs:
    s0 -= 0.12; s1 += 0.25; SEG.append((s0, s1, o))
    for w, a_, b_ in lst: WR.append(dict(text=w["text"], start=o + a_ - s0, end=o + b_ - s0, seg=len(SEG) - 1))
    o += s1 - s0
for fa, fb in R.get("fixw", []):   # palavras mal transcritas (só a legenda): ["hoje eu tenho", "eu comi"] = o que ele falou de fato
    aw, bw = fa.split(), fb.split()
    for i in range(len(WR) - len(aw) + 1):
        if [norm(WR[i + k]["text"]) for k in range(len(aw))] == [norm(x) for x in aw]:
            for k in range(len(aw)): WR[i + k]["text"] = bw[k] if k < len(bw) else None
            if len(bw) > len(aw): WR[i + len(aw) - 1]["text"] = " ".join(bw[len(aw) - 1:])
            last = WR[i + len(aw) - 1]["end"]; keep = [w for w in WR[i:i + len(aw)] if w["text"]]; keep[-1]["end"] = last
            WR[i:i + len(aw)] = keep; break
HOLD = R.get("cover_hold", 0.35); TAIL = R.get("tail", 6.6 if CHN else 4.8 if R.get("handle") else 3.4); SPEECH = o; TOTAL = HOLD + o + TAIL
print("reel", round(TOTAL / SPEED, 1), "s finais;", len(SEG), "trechos", flush=True)
if MODE == "words":
    for w in WR: print(f"{HOLD + w['start']:6.2f} {w['text']}")
    sys.exit()
def at(ph, last=False):   # frase do trecho → tempo no reel (1x, com HOLD); "frase|k" = a k-ésima palavra da frase
    if "|" in ph:
        ph, k = ph.rsplit("|", 1); j = find_in(WR, ph) + int(k); return HOLD + (WR[j]["end"] if last else WR[j]["start"])
    j = find_in(WR, ph, last); return HOLD + (WR[j]["end"] if last else WR[j]["start"])

# ------------------------------------------------------------------ legenda: 2–4 palavras, troca rápida
# blocos estilo Nelmo: até 6 palavras / 30 letras, quebra em ponto, vírgula (com ≥ 3 palavras) e pausa
EMPH = {norm(x) for x in R.get("emph", []) + R.get("gold", [])}
STOP = set("a o as os e é de do da dos das que com em na no nas nos um uma uns umas para pra por se te me ao à mas pelo pela seu sua".split())
PH, cur = [], []
for j, w in enumerate(WR):
    cur.append(w); nx = WR[j + 1] if j + 1 < len(WR) else None; c = w["text"][-1]
    if c in ".?!" or (c in ",;:" and len(cur) >= 3) or not nx or nx["start"] - w["end"] > 0.4:
        PH.append(cur); cur = []
    elif (len(cur) >= 7 or sum(len(x["text"]) + 1 for x in cur) > 32) and not (norm(w["text"]) in EMPH and nx and norm(nx["text"]) in EMPH):   # quebra forçada: não terminar em palavra de ligação nem separar "Espírito Santo"
        keep = []
        while len(cur) > 2 and norm(cur[-1]["text"]) in STOP: keep.insert(0, cur.pop())
        PH.append(cur); cur = keep
def rows_of(p):
    """Linha 2 (grande) = o fim da ideia: última palavra de conteúdo (+ a anterior, se curta) e um artigo antes.
    Se a linha 1 ficaria com uma palavrinha solta, o bloco inteiro vai para a linha 2."""
    n = len(p); em = [i for i, w in enumerate(p) if norm(w["text"]) in EMPH]
    tx = [w["text"] for w in p]; st = [norm(x) in STOP for x in tx]
    e0 = em[-1] if em else None
    while e0 is not None and e0 - 1 in em: e0 -= 1   # "Espírito Santo" juntos
    if em and 1 <= e0 and n - e0 <= 3: cut = e0
    else:
        cut = n - 1
        if n >= 3 and not st[n - 2] and len(tx[n - 2]) + len(tx[n - 1]) <= 16: cut = n - 2
        if cut - 1 >= 1 and st[cut - 1]: cut -= 1
    if len(" ".join(tx[:cut])) <= 4 and len(" ".join(tx)) <= 22: cut = 0
    return [(HOLD + w["start"], w["text"], 0 if i < cut else 1, norm(w["text"]) in EMPH) for i, w in enumerate(p)]

# ------------------------------------------------------------------ eventos do roteiro
T_TITLE_END = at(R["title_until"], True) + 0.25 if R.get("title_until") else HOLD + next(
    (w["end"] for w in WR if w["text"][-1] in ".?!"), 3.0) + 0.25
T_TITLE_END = min(T_TITLE_END, HOLD + R.get("title_max", 4.0))
STK = []
for s in R.get("stacks", []):
    items = []; dy = [-90, 40, -40, 70, 0]
    for i, ln in enumerate(s["lines"]):
        items.append((at(ln[2]) if len(ln) > 2 else (items[-1][0] + 0.25 if items else 0), ln[0], ln[1], ln[3] if len(ln) > 3 else dy[i % 5]))
    t_end = max(at(ln[2], True) for ln in s["lines"] if len(ln) > 2) + s.get("hold", 1.4)
    STK.append(dict(items=items, t0=items[0][0], t1=t_end))
FLASH = [(at(ph) - 0.05, kind) for ph, kind in R.get("flash", [])]
GOLDW = {norm(x) for x in R.get("gold", [])}
T_CTA = HOLD + SPEECH + 0.15
T_CH = T_CTA + (2.9 if R.get("cta", True) else 0.0)   # canal + inscreva-se depois do "Comenta"

# ------------------------------------------------------------------ enquadramento por frase
LEV = {"W": 1.0, "M": 1.32, "C": 1.62}; LEV.update(R.get("lev", {}))
CYCLE = R.get("cycle", "MCWCMC")
SHOTS = [(0.0, "C")]   # (t no reel, nível); capa e gancho fechados
lastcut = 0.0; ci = 0
for i, p in enumerate(PH[1:], 1):
    t = HOLD + p[0]["start"] - 0.06; prev = PH[i - 1][-1]
    newseg = p[0]["seg"] != prev["seg"]
    if newseg or (t - lastcut >= 1.6 and prev["text"][-1] in ".?!,;:") or t - lastcut >= 3.4:
        lv = CYCLE[ci % len(CYCLE)]; ci += 1
        if lv == SHOTS[-1][1]: lv = CYCLE[ci % len(CYCLE)]; ci += 1
        SHOTS.append((t, lv)); lastcut = t
def shot(t):
    k = max(i for i, (ts, _) in enumerate(SHOTS) if ts <= t or i == 0); t0 = SHOTS[k][0]
    t1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else TOTAL
    if any(s["t0"] - 0.1 <= t <= s["t1"] for s in STK): lvl = "M"   # frase empilhada: médio, sem trocar
    elif t >= T_CTA: lvl = "W"
    else: lvl = SHOTS[k][1]
    push = 1.0 + 0.035 * pr(t, t0, max(1.0, t1 - t0))   # empurrão lento dentro do plano
    return LEV[lvl] * push

# ------------------------------------------------------------------ vídeo
def person_coarse(ts):
    i = ts / TRK["dt"]; n = np.arange(len(TRK["x"])); return float(np.interp(i, n, TRK["x"])), float(np.interp(i, n, TRK["y"]))

# Câmera que acompanha (regra do Manoel, 13/12/2026): o track.json do longo tem 1 ponto a cada 2 s e é muito suavizado,
# então o close ficava para trás quando ele anda e a tela esvaziava. Aqui: rastreio fino (5/s) só nos trechos do reel,
# suavização curta (~0,4 s) dentro de cada trecho; e plano que abre sozinho quando ele anda rápido (ver SHOTS abaixo).
FDT = 0.2
def fine_track():
    cache = f"{TMP}/track_fine.json"; key = [[round(a, 3), round(b, 3)] for a, b, _ in SEG]
    if os.path.exists(cache):
        c = json.load(open(cache))
        if c.get("key") == key: return c["segs"]
    import cv2, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    from scipy.ndimage import median_filter, gaussian_filter1d
    sg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(
        model_asset_path="/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models/selfie_multiclass.tflite"),
        output_category_mask=True))
    segs = []
    if PLAN.get("track_mode") == "det":   # plano geral (pregador pequeno): detector em ladrilhos, ver person_det.py
        from person_det import PersonDet
        D = PersonDet("/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models", band=tuple(PLAN.get("track_band", (0.19, 0.72))))
        for s0, s1, _ in SEG:
            p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{s0:.3f}", "-t", f"{s1 - s0 + 0.4:.3f}", "-i", SRC, "-vf", f"{pre(s0)}fps={1 / FDT},scale=1280:720",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
            xs, ys, px = [], [], person_coarse(s0)[0] / 1.5
            while True:
                b = p.stdout.read(1280 * 720 * 3)
                if len(b) < 1280 * 720 * 3: break
                r = D(np.frombuffer(b, np.uint8).reshape(720, 1280, 3), px)
                if r: px = r[0]; xs.append(1.5 * r[0]); ys.append(1.5 * r[1])
                else: xs.append(np.nan); ys.append(np.nan)
            xs, ys = np.array(xs), np.array(ys); ok = ~np.isnan(xs); idx = np.arange(len(xs)); miss = (~ok).astype(int).tolist()
            if ok.sum() == 0: cx, cy = person_coarse((s0 + s1) / 2); xs[:] = cx; ys[:] = cy
            else: xs = np.interp(idx, idx[ok], xs[ok]); ys = np.interp(idx, idx[ok], ys[ok])
            if len(xs) > 4: xs = gaussian_filter1d(median_filter(xs, 3), 2.0); ys = gaussian_filter1d(median_filter(ys, 5), 3.0)
            segs.append(dict(s0=s0, x=xs.round(1).tolist(), y=ys.round(1).tolist(), miss=miss))
        json.dump({"key": key, "segs": segs}, open(cache, "w")); return segs
    for s0, s1, _ in SEG:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{s0:.3f}", "-t", f"{s1 - s0 + 0.4:.3f}", "-i", SRC, "-vf", f"{pre(s0)}fps={1 / FDT},scale=960:540",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        xs, ys, ws_ = [], [], []
        while True:
            b = p.stdout.read(960 * 540 * 3)
            if len(b) < 960 * 540 * 3: break
            im = np.frombuffer(b, np.uint8).reshape(540, 960, 3)
            m = (np.squeeze(sg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(im))).category_mask.numpy_view()) > 0).astype(np.uint8)
            n, lab, st_, cen = cv2.connectedComponentsWithStats(m)
            i = 1 + int(np.argmax(st_[1:, 4])) if n > 1 else 0
            if i and st_[i, 4] > 600: xs.append(2 * cen[i, 0]); ys.append(2 * st_[i, 1]); ws_.append(2 * st_[i, 2])
            else: xs.append(np.nan); ys.append(np.nan); ws_.append(np.nan)
        xs, ys = np.array(xs), np.array(ys); ok = ~np.isnan(xs); idx = np.arange(len(xs)); miss = (~ok).astype(int).tolist()
        if ok.sum() == 0: cx, cy = person_coarse((s0 + s1) / 2); xs[:] = cx; ys[:] = cy
        else: xs = np.interp(idx, idx[ok], xs[ok]); ys = np.interp(idx, idx[ok], ys[ok])
        if len(xs) > 4: xs = gaussian_filter1d(median_filter(xs, 3), 2.0); ys = gaussian_filter1d(median_filter(ys, 3), 2.5)
        segs.append(dict(s0=s0, x=xs.round(1).tolist(), y=ys.round(1).tolist(), miss=miss))
    json.dump({"key": key, "segs": segs}, open(cache, "w")); return segs
FT = fine_track() if MODE in ("render", "sheet") else []
def _ft(ts):
    for s in FT:
        if s["s0"] - 0.05 <= ts <= s["s0"] + len(s["x"]) * FDT: return s
    return None
def person(ts):
    s = _ft(ts)
    if s is None: return person_coarse(ts)
    i = (ts - s["s0"]) / FDT; n = np.arange(len(s["x"])); return float(np.interp(i, n, s["x"])), float(np.interp(i, n, s["y"]))
def speed(ts):   # px/s na fonte (1920)
    s = _ft(ts)
    if s is None or len(s["x"]) < 3: return 0.0
    i = int(min(max(round((ts - s["s0"]) / FDT), 1), len(s["x"]) - 2)); return abs(s["x"][i + 1] - s["x"][i - 1]) / (2 * FDT)
def src_at(t):
    if t < HOLD: return None
    u = min(t - HOLD, SPEECH - 0.02)
    for s0, s1, oo in SEG:
        if u < oo + (s1 - s0): return s0 + (u - oo)
    return SEG[-1][1] - 0.05
if FT:   # plano que acompanha o movimento: andando rápido → aberto; andando → no máximo médio
    _new = []
    for k, (t0, lv) in enumerate(SHOTS):
        t1 = SHOTS[k + 1][0] if k + 1 < len(SHOTS) else T_CTA
        sp = max([speed(src_at(t)) for t in np.arange(max(t0, HOLD), max(t1, HOLD + 0.01), 0.2) if src_at(t) is not None] or [0.0])
        if sp > 260 or (R.get("walk_px") and sp > R["walk_px"]): lv = "W"
        elif sp > 140 and lv == "C": lv = "M"
        _new.append((t0, lv))
    SHOTS[:] = _new; print('planos:', {k: sum(1 for _, l in SHOTS if l == k) for k in 'WMC'}, flush=True)
    for s in FT:   # aviso: pregador fora do quadro por mais de 1 s (cortar o trecho)
        run = 0
        for j, m_ in enumerate(s["miss"] + [0]):
            if m_: run += 1
            elif run:
                if run * FDT > 1.0: print(f"AVISO: pregador fora do quadro {run * FDT:.1f} s na fonte {s['s0'] + (j - run) * FDT:.1f}", flush=True)
                run = 0
_dec = {"p": None, "k": None, "f": None, "img": None}
def frame_at(ts, k):
    fi = int(round((ts - SEG[k][0]) * FPS))
    if _dec["k"] != k or _dec["f"] != fi:
        if _dec["p"]: _dec["p"].kill()
        _dec["p"] = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", SRC, "-vf", f"{pre(ts)}fps={FPS},scale={SW}:{SH}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE); _dec["k"] = k
    b = _dec["p"].stdout.read(SW * SH * 3); _dec["f"] = fi + 1
    if len(b) == SW * SH * 3: _dec["img"] = Image.frombytes("RGB", (SW, SH), b)
    return _dec["img"] or Image.new("RGB", (SW, SH))
def still(ts):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ts:.3f}", "-i", SRC, "-frames:v", "1", "-vf", f"{pre(ts)}scale={SW}:{SH}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.frombytes("RGB", (SW, SH), b[:SW * SH * 3])

_lx = np.arange(256, dtype=np.float32) / 255
def _curve(x, lift, gain, gamma):
    x = np.where(x > 0.62, 0.62 + (x - 0.62) * 0.6, x)   # segura os altos (telão branco) para o look de cinema
    return np.clip((lift + (gain - lift) * x) ** gamma, 0, 1)
LUT = np.concatenate([(_curve(_lx, 0.025, 1.03, 1.04) * 255), (_curve(_lx, 0.02, 0.995, 1.06) * 255), (_curve(_lx, 0.03, 0.93, 1.10) * 255)]).astype(np.uint8).tolist()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = Image.fromarray((np.clip(1 - 0.42 * (((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2), 0.55, 1) * 255).astype(np.uint8), "L")
BOT = Image.fromarray(np.maximum(np.clip((yy - H * 0.58) / (H * 0.42), 0, 1) ** 1.4 * 190,
                                  np.clip((H * 0.24 - yy) / (H * 0.24), 0, 1) ** 1.2 * 150).astype(np.uint8), "L")   # escurece a base (legenda e CTA) e o telão no alto
BLACK = Image.new("RGB", (W, H), (0, 0, 0))

def frame_crop(im, ts, z):
    px, py = person(ts); cw = SH * W / H / z; ch = SH / z
    x0 = min(max(px - cw / 2, 0), SW - cw); y0 = min(max(py - (0.20 if z > 1.1 else 0.16) * ch - 30 / z, 0), SH - ch)
    out = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    if z > 1.2: out = out.filter(ImageFilter.UnsharpMask(radius=2.2, percent=45, threshold=2))
    hx, hy = (px - x0) / cw * W, (py - y0) / ch * H
    return out, hx, hy

CW, CY = R.get("card_w", 940), R.get("card_y", 250)   # cartão do rosto (modo framed)
CSRC = R.get("card_src"); SRC_H = R.get("src_h", 1080)   # fonte 720p: src_h=720
UPS = None
if R.get("sr") and MODE in ("render", "sheet", "cover"):
    sys.path.insert(0, "/home/user/editar_videos/pipelines/reels_meet"); from sr import Upscaler
    UPS = Upscaler("/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models", threads=R.get("sr_threads", 2))
_cmask = Image.new("L", (CW, CW), 0); ImageDraw.Draw(_cmask).rounded_rectangle([0, 0, CW - 1, CW - 1], radius=34, fill=255)
_csh = Image.new("L", (W, H), 0); ImageDraw.Draw(_csh).rounded_rectangle([(W - CW) // 2 - 6, CY + 18, (W + CW) // 2 + 6, CY + CW + 30], radius=40, fill=170)
_csh = _csh.filter(ImageFilter.GaussianBlur(28))
def framed_img(im, ts, z):
    """Câmera fraca: rosto num cartão quadrado de cantos suaves, fundo = o mesmo quadro desfocado e escuro."""
    px, py = person(ts); zf = 1 + (z - 1) * 0.35; S = SH / zf
    if R.get("card_wide"): S = min(SH, R["card_wide"] * SH / SRC_H / z)   # plano aberto = card_wide px da fonte; médio = card_wide / LEV["M"]
    elif CSRC: S = CSRC * SH / SRC_H / (1 + (z - 1) * 0.3)   # palco largo: cartão bem mais fechado (card_src = lado em px da fonte original)
    x0 = min(max(px - S / 2, 0), SW - S); y0 = min(max(py - 0.12 * S, 0), SH - S)
    if UPS is not None:   # super-resolução x4 (Real-ESRGAN) do recorte na resolução original da fonte
        n_ = max(16, int(round(S * SRC_H / SH)))
        small = im.resize((n_, n_), Image.BOX, box=(x0, y0, x0 + S, y0 + S))
        card = Image.fromarray(UPS(np.asarray(small))).resize((CW, CW), Image.LANCZOS)
        if R.get("sr_mix"):   # mistura com ampliação comum: tira o aspecto de pintura da super-resolução em rosto muito pequeno
            card = Image.blend(card, small.resize((CW, CW), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2)), R["sr_mix"])
    else: card = im.resize((CW, CW), Image.LANCZOS, box=(x0, y0, x0 + S, y0 + S)).filter(ImageFilter.UnsharpMask(radius=2, percent=50, threshold=2))
    bw = SH * W / H; bx = min(max(px - bw / 2, 0), SW - bw)
    bg = im.resize((54, 96), Image.BILINEAR, box=(bx, 0, bx + bw, SH)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)
    bg = Image.blend(bg, Image.new("RGB", (W, H), (16, 16, 18)), 0.62)
    bg = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), bg, _csh)
    bg.paste(card, ((W - CW) // 2, CY), _cmask)
    d = ImageDraw.Draw(bg); d.rounded_rectangle([(W - CW) // 2, CY, (W + CW) // 2 - 1, CY + CW - 1], radius=34, outline=(235, 225, 205), width=2)
    return bg, W / 2, CY + (py - y0) / S * CW

def grade(img, hx, hy, z):
    if FRAMED: return Image.composite(BLACK, img.point(LUT), BOT)
    img = lens_edge_blur(img, hx, hy + 330 + 120 * (z - 1), 400 + 60 * (z - 1), 720, blur=20, feather=0.6, strength=0.95)
    img = img.point(LUT)
    img = Image.composite(img, BLACK, VIG)
    return Image.composite(BLACK, img, BOT)

CAP_Y = R.get("caption_y", 1160)
def caption(L, t):
    u = t - HOLD
    for i, p in enumerate(PH):
        t_out = (PH[i + 1][0]["start"] - 0.04) if i + 1 < len(PH) else p[-1]["end"] + 0.5
        if p[0]["start"] - 0.06 <= u < t_out + 0.12:
            fx.caption_nelmo(L, rows_of(p), t, W / 2, CAP_Y, strong=(250, 244, 232), emph=GOLD, t_out=HOLD + t_out)
_hm = None
def hands(img, t):
    global _hm
    if _hm is None: _hm = fx.HandMasker("/tmp/claude-0/-home-user-editar-videos/0ca601e2-5ead-5526-97c2-0a2240f4e1d5/scratchpad/models", video=True)
    m = _hm(img.convert("RGB").resize((540, 960)), t=t)
    return m.resize((W, H), Image.BILINEAR)

def title_fixed(L, t):
    """layout mid: título fixo no topo do começo até o encerramento do canal."""
    ko = pr(t, T_CH - 0.3, 0.3) if CHN else 0
    if ko >= 1: return
    ty = R.get("title_y", 225); al = int(220 * (1 - ko))
    items = [(-1, ln[0], ln[1], 0) for ln in R["title_stack"]]
    stack_phrase(L, items, 0.5, W / 2, ty, ink=INK, accent=GOLD, small=50, big=112, maxw=R.get("title_maxw", 900))
    if ko > 0:   # saída: apaga o título suavemente
        a = L.getchannel("A").point(lambda v: int(v * (1 - ko))); L.putalpha(a)
    kk = R.get("kicker", "MANOEL GONÇALVES · PREGAÇÃO").upper(); f = F("Inter-SemiBold", 24); sp_ = " ".join(kk)
    d = ImageDraw.Draw(L); y_k = ty - 62
    d.text((W / 2 - tw(sp_, f) / 2, y_k), sp_, font=f, fill=(235, 225, 205, al)); d.line([(W / 2 - 36, y_k + 40), (W / 2 + 36, y_k + 40)], fill=GOLD + (al,), width=3)

def title_stack(L, t, k=1.0):
    ko = pr(t, T_TITLE_END - 0.25, 0.25) if t > HOLD else 0
    if ko >= 1: return
    items = [(-1, ln[0], ln[1], ln[2] if len(ln) > 2 else [-30, 40, 0][i % 3]) for i, ln in enumerate(R["title_stack"])]
    stack_phrase(L, items, 0.5 if t < HOLD else t, W / 2, R.get("title_y", 1040), ink=INK, accent=GOLD, small=60, big=170, t_end=T_TITLE_END, maxw=R.get("title_maxw", 860))
    kk = R.get("kicker", "MANOEL GONÇALVES · PREGAÇÃO").upper()
    f = F("Inter-SemiBold", 26); sp_ = " ".join(kk)   # espaçado
    d = ImageDraw.Draw(L); al = int(220 * (1 - ko))
    y_k = R.get("title_y", 1040) - 105; d.text((W / 2 - tw(sp_, f) / 2, y_k), sp_, font=f, fill=(235, 225, 205, al))
    d.line([(W / 2 - 40, y_k + 46), (W / 2 + 40, y_k + 46)], fill=GOLD + (al,), width=3)

def cta(L, t):
    if t < T_CTA: return
    lines = R.get("cta", ["Comenta *AMÉM*."])
    items = []; tt_ = T_CTA
    q = lines[0]; items.append((tt_, q, "s", 0))
    m = re.match(r"(.*?)\*(.+?)\*", lines[1]) if len(lines) > 1 else None
    if m:
        items.append((tt_ + 0.35, m.group(1).strip() or "Comenta", "i", -40)); items.append((tt_ + 0.7, m.group(2).strip(" ."), "b", 30))
    stack_phrase(L, items, t, W / 2, 1020, ink=INK, accent=GOLD, small=56, big=150, t_end=T_CH - 0.05 if CHN else None)
    if R.get("handle"): fx.follow_card(L, R["handle"], t, tt_ + 0.9, W / 2 + 60, 1660, avatar=AVATAR, scale=2.6, verified=False)

def sub_button(L, t, t0, cx, cy):
    """Botão Inscreva-se (vermelho fosco) → cursor clica → 'Inscrito' grafite com sino."""
    if t < t0: return
    k = eo(pr(t, t0, 0.3)); clicked = t >= t0 + 1.0; pk = 1.0 + 0.08 * math.sin(math.pi * pr(t, t0 + 1.0, 0.25)) if clicked else 1.0
    lab = "Inscrito" if clicked else "Inscreva-se"; f = F("Inter-Bold", 54); bw, bh = (tw(lab, f) + 150) * pk, 124 * pk
    d = ImageDraw.Draw(L); a = int(255 * k); y = cy + 30 * (1 - k)
    col = (58, 58, 62, a) if clicked else (196, 22, 28, a)
    d.rounded_rectangle([cx - bw / 2, y - bh / 2, cx + bw / 2, y + bh / 2], radius=int(bh / 2), fill=col)
    ix = cx - bw / 2 + 52 * pk; iy = y   # ícone: play (antes) / sino (depois)
    if clicked:
        d.pieslice([ix - 18, iy - 24, ix + 18, iy + 16], 180, 360, fill=(255, 255, 255, a)); d.rectangle([ix - 18, iy - 5, ix + 18, iy + 12], fill=(255, 255, 255, a))
        d.ellipse([ix - 6, iy + 12, ix + 6, iy + 22], fill=(255, 255, 255, a))
    else: d.polygon([(ix - 14, iy - 20), (ix - 14, iy + 20), (ix + 20, iy)], fill=(255, 255, 255, a))
    d.text((ix + 40 * pk, y - 33), lab, font=f, fill=(255, 255, 255, a))
    if t0 + 0.35 <= t < t0 + 2.2:   # cursor
        cu = eio(pr(t, t0 + 0.35, 0.6)); mx = cx + bw * 0.18 + (1 - cu) * 220; my = y + 20 + (1 - cu) * 160
        if t0 + 0.95 <= t < t0 + 1.1: mx += 2; my += 3
        z = 3.2; pts = [(0, 0), (0, 17), (4.5, 13), (7.5, 20), (10, 19), (7, 12.5), (12.5, 12.5)]
        d.polygon([(mx + x * z, my + y_ * z) for x, y_ in pts], fill=(255, 255, 255, 255), outline=(20, 20, 20, 255))

def channel_end(L, t):
    if not CHN or t < T_CH: return
    items = [(T_CH, R.get("end_line", "Assista o estudo"), "s", 0), (T_CH + 0.3, R.get("end_word", "completo"), "i", -40), (T_CH + 0.6, "no canal.", "b", 30)]
    stack_phrase(L, items, t, W / 2, 930, ink=INK, accent=GOLD, small=58, big=150)
    kk = " ".join(f"{CHN.upper()} · YOUTUBE"); f = F("Inter-SemiBold", 28); d = ImageDraw.Draw(L); al = int(225 * eo(pr(t, T_CH, 0.4)))
    d.text((W / 2 - tw(kk, f) / 2, 820), kk, font=f, fill=(235, 225, 205, al)); d.line([(W / 2 - 40, 868), (W / 2 + 40, 868)], fill=GOLD + (al,), width=3)
    sub_button(L, t, T_CH + 0.9, W / 2, 1470)

def render(t):
    cover = t < HOLD; ts = src_at(t) if not cover else COVER_TS
    if cover:
        im = COVER; z = LEV["C"]
    else:
        tt = min(t, HOLD + SPEECH - 0.02)
        k = next((j for j, (s0, s1, _) in enumerate(SEG) if s0 <= ts <= s1 + 0.01), len(SEG) - 1); im = frame_at(ts, k); z = shot(t)
    img, hx, hy = framed_img(im, ts, z) if FRAMED else frame_crop(im, ts, z)
    img = grade(img, hx, hy, z).convert("RGBA")
    if t >= T_CTA:   # depois da fala: quadro congela, desfoca e escurece sob o CTA
        kc = eo(pr(t, T_CTA, 0.5)); bl = img.filter(ImageFilter.GaussianBlur(14 * kc))
        img = Image.blend(bl, Image.new("RGBA", (W, H), (0, 0, 0, 255)), 0.45 * kc)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    in_title = t < T_TITLE_END and not MID; in_stack = any(s["t0"] - 0.1 <= t <= s["t1"] for s in STK) and not MID
    if MID: title_fixed(L, t)
    elif in_title: title_stack(L, t)
    for s in (STK if not MID else []):
        if s["t0"] - 0.15 <= t <= s["t1"] + 0.25: stack_phrase(L, s["items"], t, W / 2, 1000, ink=INK, accent=GOLD, small=58, big=165, t_end=s["t1"] + 0.2)
    cta(L, t); channel_end(L, t)
    base = img.copy(); img.alpha_composite(L)
    if not cover and not in_title and not in_stack and t < T_CTA:   # legenda no peito, mãos passam na frente
        C = Image.new("RGBA", (W, H), (0, 0, 0, 0)); caption(C, t)
        if C.getbbox() and MID: img.alpha_composite(C)
        elif C.getbbox():
            hm = hands(base, t); capd = img.copy(); capd.alpha_composite(C)
            img = Image.composite(img, capd, hm)
    if R.get("grain"):   # grão de filme (motion.grain): disfarça a compressão da live
        import motion as MO; img = MO.grain(img, t, R["grain"], fps=FPS)
    out = img.convert("RGB")
    for tf, kind in FLASH: out = flash(out, t, tf, kind)
    if t > TOTAL - 0.45: out = Image.blend(BLACK, out, max(0.0, (TOTAL - t) / 0.45))
    return out

# capa: quadro do pregador (cover_at em s do trecho)
COVER_TS = float(R["cover_src"]) if R.get("cover_src") is not None else src_at(HOLD + R.get("cover_at", 0.5))   # cover_src: s do vídeo-fonte (quadro de outro ponto da pregação)
COVER = still(COVER_TS)

_px, _py = person(COVER_TS); AVATAR = COVER.crop((int(_px - 65), int(_py), int(_px + 65), int(_py + 130)))
if MODE == "cover":
    render(0).save(OUT.replace(".mp4", "_capa.jpg"), quality=92); print("capa ok", round(COVER_TS, 2), person(COVER_TS)); sys.exit()
if MODE == "sheet":   # folha de conferência: 12 quadros espalhados
    NS = int(sys.argv[3]) if len(sys.argv) > 3 else 12   # "sheet 48": folha densa para conferir se a câmera acompanha
    ts_ = [0.0] + [float(x) for x in np.linspace(HOLD + 0.5, TOTAL - 0.6, NS - 1)]
    th = [render(t).resize((270, 480)) for t in ts_]; rows = (NS + 11) // 12; sh = Image.new("RGB", (270 * 12, 480 * rows))
    for i, im in enumerate(th): sh.paste(im, ((i % 12) * 270, (i // 12) * 480))
    sh.save(OUT.replace(".mp4", "_folha.jpg"), quality=88); print("folha ok", [round(x, 1) for x in ts_]); sys.exit()

# ------------------------------------------------------------------ áudio: voz + pad + efeitos
inp, fl = [], []
for j, (s0, s1, _) in enumerate(SEG):
    inp += ["-ss", f"{s0:.3f}", "-t", f"{s1 - s0:.3f}", "-i", SRC]
    fl.append(f"[{j}:a]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={s1 - s0 - 0.04:.3f}:d=0.04[a{j}]")
chain = (";".join(fl) + ";" + "".join(f"[a{j}]" for j in range(len(SEG))) + f"concat=n={len(SEG)}:v=0:a=1,adelay={int(HOLD * 1000)}|{int(HOLD * 1000)},apad=pad_dur={TAIL},"
         + (PLAN["voice_pre"] + "," if PLAN.get("voice_pre") else "") + "highpass=f=90,afftdn=nf=-28:nr=10,acompressor=threshold=-22dB:ratio=3:attack=6:release=120:makeup=2," + (PLAN["voice_eq"] + "," if PLAN.get("voice_eq") else "") + "loudnorm=I=-14:TP=-1.5:LRA=7,"
         f"atempo={SPEED}[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y"] + inp + ["-filter_complex", chain, "-map", "[out]", "-ac", "2", "-ar", "48000", f"{TMP}/voz.wav"], check=True)
import soundfile as sf
v, SR_ = sf.read(f"{TMP}/voz.wav", dtype="float32"); N = len(v); rng = np.random.default_rng(7)
def tt(n): return np.arange(n) / SR_
def put(buf, x, t, g=1.0):
    i = int(t * SR_)
    if i >= len(buf) or i + len(x) <= 0: return
    x = x[max(0, -i):]; i = max(0, i); n = min(len(x), len(buf) - i); buf[i:i + n] += g * x[:n]
def lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR_); return np.fft.irfft(X / (1 + (f / fc) ** 4), len(x))
mix = np.zeros(N)
MUSIC = R.get("music_file", "/home/user/editar_videos/brutos/musica/tensions_run_high.m4a")
if R.get("music", True) and os.path.exists(MUSIC):   # trilha do canal (curtos), em loop com cruzamento, abaixando na fala
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(R.get("music_start", 0)), "-i", MUSIC, "-ar", str(SR_), "-ac", "2", f"{TMP}/mus.wav"], check=True)
    m_, _ = sf.read(f"{TMP}/mus.wav", dtype="float32"); xf = int(2.0 * SR_)
    while len(m_) < N:
        r_ = np.linspace(0, 1, xf)[:, None]; m_ = np.concatenate([m_[:-xf], m_[-xf:] * (1 - r_) + m_[:xf] * r_, m_[xf:]])
    pad = m_[:N] / (np.sqrt(np.mean(m_[:N] ** 2)) + 1e-9) * 0.1   # RMS fixo (−20 dBFS) antes do ganho
    vm = np.abs(v).mean(1); hop = int(0.05 * SR_)
    e_ = np.array([vm[i:i + hop].mean() for i in range(0, N, hop)]); act = np.convolve((e_ > 0.02).astype(float), np.ones(10) / 10, "same")
    duck = np.interp(np.arange(N), np.arange(len(act)) * hop, act)
    tN = np.arange(N) / SR_; tc = T_CTA / SPEED
    g = 10 ** (R.get("music_db", -13) / 20) * (1 - 0.5 * duck) * np.where(tN >= tc, 1.8, 1.0)
    g[: int(0.8 * SR_)] *= np.linspace(0.3, 1, int(0.8 * SR_))
    fo = int(max(0, (TOTAL / SPEED - 1.2)) * SR_); g[fo:] *= np.linspace(1, 0, N - fo) if fo < N else 1
    mix_m = pad * g[:, None]
def whoosh(d=0.45):
    n = int(d * SR_); x = rng.standard_normal(n); y = np.zeros(n)
    for k_ in range(10): a_, b_ = k_ * n // 10, (k_ + 1) * n // 10; y[a_:b_] = lp(x[a_:b_], 300 + 2600 * (k_ / 10) ** 1.4)
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 / (np.abs(y).max() + 1e-9)
def bell(f=880, d=1.6):
    n = int(d * SR_); t_ = tt(n); return sum(a_ * np.sin(2 * np.pi * f * h_ * t_) * np.exp(-t_ * (2 + h_)) for h_, a_ in ((1, 1), (2.76, .35), (5.4, .12)))
def boom(d=1.4):
    n = int(d * SR_); t_ = tt(n); return np.sin(2 * np.pi * np.cumsum(40 + 50 * np.exp(-t_ * 6)) / SR_) * np.exp(-t_ * 3.2)
for tf, kind in FLASH: put(mix, whoosh(0.5), (tf - 0.3) / SPEED, 0.16); put(mix, boom(), tf / SPEED, 0.22)
for s in STK:
    for it in s["items"]:
        if it[2] != "s": put(mix, bell(990 if it[2] == "i" else 660, 1.3), it[0] / SPEED, 0.09)
put(mix, bell(1046, 1.4), (T_CTA + 0.7) / SPEED, 0.12)
if CHN: put(mix, whoosh(0.45), (T_CH - 0.2) / SPEED, 0.12); put(mix, bell(1318, 0.9), (T_CH + 1.9) / SPEED, 0.10)
fin = v + mix[:, None] + (mix_m if R.get("music", True) and os.path.exists(MUSIC) else 0)
pk = np.abs(fin).max()
if pk > 0.97: fin *= 0.97 / pk
sf.write(f"{TMP}/mix.wav", fin.astype(np.float32), SR_)

NF = int(TOTAL * FPS)
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}", "-i", "-", "-i", f"{TMP}/mix.wav",
                        "-map", "0:v", "-map", "1:a", "-vf", f"setpts=PTS/{SPEED},fps=30", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
for fi in range(NF):
    enc.stdin.write(render(fi / FPS).tobytes())
    if fi % 300 == 0: print("quadro", fi, "/", NF, flush=True)
enc.stdin.close(); enc.wait()
render(0).save(OUT.replace(".mp4", "_capa.jpg"), quality=92)
print("ok", OUT, round(os.path.getsize(OUT) / 2 ** 20, 1), "MiB")
