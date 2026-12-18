"""Plano da versão curta (9:16, Reels/Shorts) da demonstração câmera + tablet (gravação de 17/12/2026). Gera curto.json para ../curto.py.
Gancho: "Tem ou não tem?" (242,5 s) — o único trecho em que ele olha para a câmera com o vídeo tocando; capa = 1º quadro com o título.
O fim fecha o gancho: "Vamos descobrir... da máquina aqui" + trailer com som do tablet + "Já dá para saber se tem ou não".
Identidade D+ (azul #2B6BFB + amarelo): o tablet mostra o canal Desenvolve Mais."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); B = "/home/user/editar_videos/brutos/telas_demo"
VEQ = open("/home/user/editar_videos/pipelines/youtube_meet/culto_2104/voice_eq.txt").read().strip()
BUB = lambda x, y, s: dict(box=[x, y, s, s], r=s / 2, cz=1.45, ring=1)
P = dict(
    cam=f"{B}/dl_cam/src.mp4", tab=f"{B}/dl_tab/src.mp4", off=13.68, face=f"{B}/edit/face.json", words=f"{B}/edit/cam_words.json",
    work=f"{B}/edit/work_curto", speed=1.1, morph=0.5,
    segs=[[242.45, 244.3], [86.1, 90.2], [91.9, 97.3], [99.2, 102.75], [106.8, 112.2], [113.9, 119.3], [124.6, 131.9],
          [133.4, 137.7], [140.8, 144.8], [145.9, 153.3], [158.6, 161.4], [229.8, 235.0], [236.5, 240.5], [254.6, 256.5]],
    regions=dict(full=[0, 0, 1440, 1080], papel=[66, 196, 1440, 1080], visual=[170, 500, 850, 922], topo=[66, 196, 1066, 916], lousa=[66, 196, 1166, 951],
                 player=[0, 80, 990, 600], cinema=[0, 235, 1440, 860]),
    auto=[[64.0, 115.6, "papel"], [229.5, 257, "player"], [322.8, 345, "cinema"]], anchor_left=["papel"],
    layouts={
        "mid":     dict(nome="Título fixo + eu no meio", curto="Título + eu", title=1, top="tab", cap_y=1600,
                        cam=dict(box=[90, 470, 900, 900], r=36, cz=1.3), tab=dict(box=[660, 1230, 360, 270], r=18)),
        "midtela": dict(nome="Título fixo + tela no meio", curto="Título + tela", title=1, cap_y=1640,
                        cam=BUB(740, 1110, 290), tab=dict(box=[40, 470, 1000, 720], r=28, src="topo")),
        "pilha":   dict(nome="Tela em cima, eu embaixo", curto="Empilhado", cap_y=1760,
                        cam=dict(box=[0, 810, 1080, 1110], cz=1.0), tab=dict(box=[0, 0, 1080, 810])),
        "lousa":   dict(nome="Lousa em destaque + bolha", curto="Lousa", cap_y=1640, bgtab=0.6,
                        cam=BUB(690, 1060, 340), tab=dict(box=[30, 300, 1020, 700], r=24, src="lousa")),
        "zoom":    dict(nome="Zoom no detalhe + destaque", curto="Zoom + destaque", cap_y=1640, bgtab=0.6,
                        cam=BUB(720, 1150, 300), tab=dict(box=[30, 420, 1020, 633], r=24, src="visual")),
        "cena":    dict(nome="Eu em tela cheia + tablet", curto="Eu + tablet", top="tab", cap_y=1800,
                        cam=dict(box=[0, 0, 1080, 1920], cz=1.0), tab=dict(box=[70, 150, 940, 705], r=22, dev=1)),
        "persp":   dict(nome="Tablet em 3D + bolha", curto="Tablet 3D", cap_y=1660,
                        cam=BUB(330, 170, 420), tab=dict(box=[80, 700, 920, 690], r=22, dev=1, tilt=12)),
        "reacao":  dict(nome="Reação: eu em cima, tela embaixo", curto="Reação", cap_y=960,
                        cam=dict(box=[0, 0, 1080, 1010], cz=1.5), tab=dict(box=[40, 1070, 1000, 750], r=28)),
        "recorte": dict(nome="Eu recortado na frente da tela", curto="Recorte", cut=1, cut_box=[0, 640, 1300], bgtab=1, cap_y=1840,
                        cam=dict(box=[0, 640, 1080, 1280]), tab=dict(box=[0, 300, 1080, 810])),
        "cinema":  dict(nome="Vídeo em faixa (cinema)", curto="Cinema", bgtab=1, cap_y=1660,
                        cam=BUB(395, 1220, 290), tab=dict(box=[0, 600, 1080, 540])),
    },
    timeline=[[242.45, "mid"], [86.1, "midtela"], [91.9, "pilha"], [99.2, "lousa"], [106.8, "zoom"], [113.9, "cena"],
              [124.6, "persp"], [133.4, "reacao"], [145.9, "recorte"], [229.8, "cinema"]],
    title=dict(kicker="Câmera + tablet", l1="Grava a tela e você:", l2="10 FORMATOS"),
    highlight=[dict(t=[110.0, 112.2], box=[496, 688, 770, 812])],
    grid=dict(dur=6.0, title="Qual formato você quer?", sub=["Comenta o", "NÚMERO"]),
    end=dict(dur=3.6, kicker="Desenvolve Mais · YouTube", handle="@CanalDesenvolveMais"),
    accent=[43, 107, 251], yellow=[255, 211, 77], voice_eq=VEQ, tab_sys_track=0, sys_gain=0.5)
import sys
if len(sys.argv) > 1 and sys.argv[1] == "v2":   # versão 2 (18/12/2026): termos de motion só onde a fala pede
    P.update(v2=True, grain=4.5, crf=21, work=f"{B}/edit/work_curto2",
             trans={"2": dict(type="wipe", d=0.55),                                  # eu → tela empilhada: "vira a página"
                    "3": dict(type="pullback", d=0.9, focus=[540, 650], z0=2.0),    # a lousa: começa no detalhe e abre
                    "8": dict(type="pullback", d=0.9, focus=[540, 1000], z0=1.8),   # recorte: começa no rosto e abre
                    "9": dict(type="wipe", d=0.55, angle=18)})                       # cinema: entra varrendo
    P["highlight"] = [dict(h, style="circle") for h in P["highlight"]]
    json.dump(P, open(f"{HERE}/curto_v2.json", "w"), ensure_ascii=False, indent=1); print("plano v2 ok"); sys.exit()
json.dump(P, open(f"{HERE}/curto.json", "w"), ensure_ascii=False, indent=1); print("plano ok")
