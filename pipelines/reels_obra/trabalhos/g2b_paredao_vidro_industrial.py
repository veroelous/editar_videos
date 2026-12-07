"""G2B — obra entregue: paredões de vidro, visores e portas com visor em ambiente industrial
(Drive 1PNox0IQ…, 60 s, 480x864, COM narração do instalador).
Pedidos do cliente: (1) cortar o trecho do problema do cimento/reboco na mola da porta (bruto 35,8 s em diante);
(2) tirar a narração do áudio, mas usá-la como base das legendas. Público: arquitetos, engenheiros, construtoras."""
from compose_helpers import ph  # noqa

SEGS = [  # tudo antes de 35 s do bruto (o problema da mola fica de fora); tomadas tremidas descartadas
    (0.0, 3.0, 7.0, 9.8, 1.00, 1.08, None),          # "paredão de vidro": corredor envidraçado
    (3.0, 6.5, 23.0, 25.4, 1.08, 1.00, "whip_x"),    # visor nítido
    (6.5, 10.0, 17.6, 19.2, 1.00, 1.08, "zoom"),     # "últimos acabamentos, funcionando" (instalador atrás do visor)
    (10.0, 14.0, 19.4, 23.0, 1.06, 1.00, "leak"),    # corredor com portas (ficha técnica)
    (14.0, 17.5, 29.0, 31.0, 1.00, 1.08, "whip_y"),  # "portinha… o vidrinho fixo"
    (17.5, 22.0, 31.0, 33.4, 1.06, 1.00, "zoom"),    # "fechando bonitinho"
]
END0, END1 = 22.0, 29.5
NO_AMBIENT = True
HOOK_KICKER, HOOK_TITLE, HOOK_EXIT = "obra entregue · ambiente industrial", "PAREDÃO DE VIDRO", 2.7
TAG_TXT = "OBRA ENTREGUE  •  VIDROS INTERNOS"
PHRASES = [  # legendas baseadas na narração do instalador
    ph(0.9, "Paredões de vidro", "de ponta a ponta.", 2.85),
    ph(3.35, "Visores em vidro", "integrando cada ambiente.", 6.3),
    ph(6.85, "Últimos acabamentos", "e tudo funcionando.", 9.8),
    ph(14.35, "Portas com visor", "em vidro fixo.", 17.3),
    ph(17.85, "Ferragens no ponto,", "fechamento suave.", 21.8),
]
FEATURES, FEATURES_END = [], 0.0
SPEC = (10.3, 13.8, [
    ("TIPOLOGIA", "Paredões e visores em vidro"),
    ("PORTAS", "Com visor em vidro fixo"),
    ("AMBIENTE", "Industrial"),
    ("ESCOPO", "Medição, fabricação e instalação"),
])
CTA_KICKER, CTA_TITLE = "tem uma obra industrial ou corporativa?", "ENVIE SEU PROJETO"
CTA_SUB = "Planta, memorial ou fotos do local pelo WhatsApp."
CTA_SUB2 = "A G2B analisa a viabilidade técnica e envia a proposta."
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]
LOCATION = "São José dos Campos e região"
COVER_SRC, END_BG_SRC = 8.6, 21.0
COVER_KICKER, COVER_PILL = "obra entregue", "PARA ARQUITETOS E ENGENHEIROS"
COVER_TITLE = ["PAREDÃO", "DE VIDRO"]
COVER_SUB = "Vidros internos em ambiente industrial."
# trilha (rodízio): Corporate Official — energia constante desde ~2 s
MUSIC = "assets/musicas/mokka_corporate_official.mp3"
MUSIC_START = 1.0
