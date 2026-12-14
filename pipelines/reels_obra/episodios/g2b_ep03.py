"""G2B Esquadrias e Vidros — Diário da Reforma EP.03 "A concretagem" (bruto: WhatsApp 2026-12-12, 50 s, sem fala).
Evolução real (caminhão-bomba, malha de aço, concreto, eletrodutos e caixas): a barra sobe 3% (7% → 10%).
Correspondência com o EP.02: comparativos ANTES|AGORA no corredor e no quintal. Placa "Golfinho" (3–9 s) fora."""
from compose_helpers import ph  # noqa

EP02 = "brutos/g2b_ep02/src"
SEGS = [
    (0.0, 3.5, 0.0, 2.6, 1.00, 1.08, None),          # gancho: caminhão-bomba no portão
    # corredor do EP.02 (entulho) → corredor hoje, livre
    (3.5, 8.0, 12.0, 16.5, 1.04, 1.00, "whip_x", dict(src=EP02, a=(13.0, 15.0), wipe=(0.9, 0.8), ly=330, a_sub="EP. 02", b_sub="EP. 03")),
    (8.0, 12.0, 21.0, 28.5, 1.00, 1.08, "zoom"),     # equipe a postos, mangote em posição
    (12.0, 16.0, 28.8, 33.0, 1.08, 1.00, "leak"),    # malha de aço no chão
    (16.0, 20.0, 33.0, 37.5, 1.00, 1.08, "whip_y"),  # concreto chegando
    # quintal do EP.02 → quintal hoje, base nova
    (20.0, 24.5, 44.0, 48.0, 1.04, 1.00, "zoom", dict(src=EP02, a=(38.5, 41.0), wipe=(0.9, 0.8), ly=330, a_sub="EP. 02", b_sub="EP. 03")),
    (24.5, 29.0, 38.0, 43.5, 1.00, 1.10, "whip_x"),  # eletrodutos e caixas de passagem
]
END0, END1 = 29.0, 36.6
PHRASES = [
    ph(0.6, "Hoje o dia começou", "com caminhão na porta.", 3.35),
    ph(5.0, "O entulho saiu,", "o caminho está livre.", 7.8),
    ph(8.35, "Equipe a postos,", "mangote em posição.", 11.8),
    ph(12.35, "Malha de aço", "pronta para o concreto.", 15.8),
    ph(16.35, "E o concreto", "começou a chegar.", 19.8),
    ph(21.4, "Mesmo quintal,", "agora com base nova.", 24.3),
    ph(24.85, "Tubulação e caixas", "no lugar antes do piso.", 28.6),
]
HOOK_KICKER, HOOK_TITLE = "diário da reforma · ep. 03", "CONCRETAGEM."
TOAST_TXT = "DIA DE CONCRETAGEM"
TAG_TXT = "EP. 03  •  A CONCRETAGEM"
PILL = (7, 10)
END_PCT = (7, 10)
END_NOTE = "+3% desde o EP. 02"
ANTES_FREEZE = ("brutos/g2b/src", 4.2)
COVER_SRC = 34.5      # concreto fresco
EP_LABEL, COVER_TITLE, COVER_SUB = "EP. 03", "A CONCRETAGEM", "A base da nova sede está sendo feita."
OUTRO_TXT = "Acompanhe a reforma. O DEPOIS vem aí."
# trilha (rodízio, 2ª volta): Inspiring Corporate — entrada forte em 16,85 s cai no fim da capa
MUSIC = "assets/musicas/mokka_inspiring_corporate_stares_to_the_sky.mp3"
MUSIC_START = 15.65
