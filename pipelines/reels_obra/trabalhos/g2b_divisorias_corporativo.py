"""G2B — obra entregue: divisórias e salas em vidro em ambiente corporativo (3 vídeos do Drive "Vídeos 02/12/26").
Público: ARQUITETOS E ENGENHEIROS. Não citar o nome do cliente final (obra de uma rede varejista).
Bruto = v1 + v2 + v3 concatenados (480x848, sem fala). Offsets no bruto: V1=0, V2=17.0, V3=43.0."""
from compose_helpers import ph  # noqa

V1, V2, V3 = 0.0, 17.0, 43.0
SEGS = [
    (0.0, 3.5, V3 + 1.0, V3 + 6.0, 1.00, 1.10, None),            # gancho: contorna a sala de vidro
    (3.5, 7.5, V2 + 0.0, V2 + 7.0, 1.10, 1.00, "whip_x"),         # corredor de divisórias (cota PISO → FORRO)
    (7.5, 11.5, V3 + 10.0, V3 + 17.0, 1.00, 1.08, "zoom"),       # porta de vidro abrindo
    (11.5, 15.0, V2 + 8.5, V2 + 15.0, 1.06, 1.00, "whip_y"),      # outra porta, puxador
    (15.0, 19.0, V1 + 0.0, V1 + 6.0, 1.00, 1.06, "leak"),         # visão geral (ficha técnica)
    (19.0, 23.0, V1 + 7.0, V1 + 12.5, 1.06, 1.00, "whip_x"),      # porta em uso
    (23.0, 27.0, V3 + 18.0, V3 + 24.0, 1.00, 1.08, "zoom"),      # interior da sala (cotas PRUMO / NÍVEL)
    (27.0, 30.5, V2 + 19.5, V2 + 23.5, 1.04, 1.12, "whip_y"),     # fechamento: visão geral
]
END0, END1 = 30.5, 38.0
HOOK_KICKER, HOOK_TITLE, HOOK_EXIT = "para arquitetos e engenheiros", "DO PROJETO À OBRA", 3.2
TAG_TXT = "OBRA ENTREGUE  •  DIVISÓRIAS EM VIDRO"
PHRASES = [
    ph(1.0, "Você especifica.", "A G2B executa.", 3.35),
    ph(3.85, "Divisórias em vidro", "do piso ao forro.", 7.3),
    ph(7.85, "Portas em vidro,", "abertura leve e precisa.", 11.3),
    ph(11.85, "Ferragens e puxadores", "alinhados ao milímetro.", 14.8),
    ph(19.35, "Mais luz,", "mais integração.", 22.8),
    ph(23.35, "Prumo, nível e alinhamento", "conferidos em cada vão.", 26.8),
    ph(27.35, "Perfis discretos:", "o vidro é o protagonista.", 30.3),
]
FEATURES, FEATURES_END = [], 0.0
# cotas de projeto (px de saída 1080x1920): vertical = piso→forro; prumo e nível no interior
COTAS = [
    (4.0, 7.2, (930, 330), (930, 1180), "PISO → FORRO"),
    (23.5, 26.6, (840, 300), (840, 1150), "PRUMO"),
    (24.1, 26.6, (180, 1230), (900, 1230), "NÍVEL"),
]
SPEC = (15.3, 18.8, [
    ("TIPOLOGIA", "Salas e divisórias em vidro"),
    ("SISTEMA", "Perfis de alumínio"),
    ("PORTAS", "Vidro com puxador"),
    ("ESCOPO", "Medição, fabricação e instalação"),
    ("USO", "Ambiente corporativo"),
])
# CTA de lead qualificado
CTA_KICKER, CTA_TITLE = "tem um projeto em especificação?", "ENVIE SUA PLANTA"
CTA_SUB = "Planta, memorial ou fotos do local pelo WhatsApp."
CTA_SUB2 = "A G2B analisa a viabilidade técnica e envia a proposta."
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]
LOCATION = "São José dos Campos e região"
COVER_SRC, END_BG_SRC = V3 + 4.0, V2 + 21.0
COVER_KICKER, COVER_PILL = "obra entregue", "PARA ARQUITETOS E ENGENHEIROS"
COVER_TITLE = ["DIVISÓRIAS", "EM VIDRO"]
COVER_SUB = "Do projeto à obra, sem improviso."
# trilha (rodízio): Future Technologies — entrada forte em 1,70 s cai no fim da capa
MUSIC = "assets/musicas/mokka_future_technologies_pray_for_u.mp3"
MUSIC_START = 0.5
