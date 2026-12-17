"""Plano da demonstração de layouts câmera + tablet (gravação de 17/12/2026). Gera plano.json para ../compor.py.
Sincronia: tablet = câmera - 13,68 s (correlação do áudio do microfone do tablet com o da câmera).
Cortes pedidos na gravação: antes de abrir o OneNote (tela do gravador), o trecho do Wi-Fi ruim ("editor, você corta")
e as instruções ao editor (só a lousa, sem cabeçalho; tela inteira nas outras telas) — executadas: região "papel"."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); B = "/home/user/editar_videos/brutos/telas_demo"
VEQ = open("/home/user/editar_videos/pipelines/youtube_meet/culto_2104/voice_eq.txt").read().strip()
P = dict(
    cam=f"{B}/dl_cam/src.mp4", tab=f"{B}/dl_tab/src.mp4", off=13.68, face=f"{B}/edit/face.json", work=f"{B}/edit/work",
    segs=[[61.7, 175.6], [215.0, 256.5], [318.15, 344.5]],
    regions=dict(full=[0, 0, 1440, 1080], papel=[66, 196, 1440, 1080], detalhe=[120, 320, 1040, 838],
                 player=[0, 80, 990, 600], cinema=[0, 235, 1440, 860]),
    auto=[[64.0, 115.6, "papel"], [229.5, 257, "player"], [322.8, 345, "cinema"]],
    layouts={
        "eu":      dict(nome="Eu em destaque (tablet em miniatura)", top="tab",
                        cam=dict(box=[0, 0, 1920, 1080]), tab=dict(box=[1468, 628, 400, 300], r=16)),
        "split":   dict(nome="Tela dividida", cam=dict(box=[64, 150, 880, 780], r=28, cz=1.35), tab=dict(box=[976, 150, 880, 780], r=28)),
        "lousa":   dict(nome="Lousa em destaque + câmera pequena", cam=dict(box=[1578, 700, 300, 300], r=150, cz=1.45, ring=1),
                        tab=dict(box=[48, 48, 1500, 984], r=24)),
        "detalhe": dict(nome="Lousa em detalhe (zoom)", cam=dict(box=[1612, 772, 256, 256], r=128, cz=1.45, ring=1),
                        tab=dict(box=[0, 0, 1920, 1080], src="detalhe")),
        "vertical": dict(nome="Rosto na vertical (celular) + tablet", cam=dict(box=[104, 84, 512, 910], r=40, phone=1),
                         tab=dict(box=[700, 166, 1150, 748], r=22)),
        "cena":    dict(nome="Tablet encaixado na cena", top="tab", cam=dict(box=[0, 0, 1920, 1080], cz=1.18, fx=0.30),
                        tab=dict(box=[948, 196, 880, 660], r=22, dev=1)),
        "persp":   dict(nome="Tablet em perspectiva 3D", cam=dict(box=[96, 250, 600, 580], r=28, cz=1.5),
                        tab=dict(box=[740, 140, 1100, 825], r=22, dev=1, tilt=14)),
        "moldura": dict(nome="Moldura com título", brand=1, cam=dict(box=[1270, 150, 592, 885], r=18, cz=1.25),
                        tab=dict(box=[58, 150, 1180, 885], r=18)),
        "cheia":   dict(nome="Tablet em tela cheia + bolha", cam=dict(box=[1628, 790, 250, 250], r=125, cz=1.45, ring=1),
                        tab=dict(box=[240, 0, 1440, 1080])),
        "cinema":  dict(nome="Vídeo em detalhe (cinema)", cam=dict(box=[1628, 790, 250, 250], r=125, cz=1.45, ring=1),
                        tab=dict(box=[0, 0, 1920, 1080])),
    },
    timeline=[[61.7, "eu"], [66.5, "split"], [79.0, "lousa"], [92.0, "detalhe"], [106.0, "vertical"], [115.4, "cena"],
              [133.0, "persp"], [160.6, "moldura"], [215.0, "cheia"], [229.5, "cinema"], [248.0, "eu"],
              [318.15, "cheia"], [323.0, "cinema"], [340.0, "eu"]],
    lower_third=dict(t=[62.4, 66.2], nome="Manoel Gonçalves", sub="teste: câmera + tela do tablet"),
    brand_kicker="Manoel Gonçalves · teste de tela", brand_title="Navegando no tablet", brand_tag="TELA DO TABLET",
    anchor_left=["papel", "detalhe"], final=True, final_dur=7.0, final_title="Qual layout você quer usar?", voice_eq=VEQ, tab_sys_track=0, sys_gain=0.5)
json.dump(P, open(f"{HERE}/plano.json", "w"), ensure_ascii=False, indent=1); print("plano ok")
