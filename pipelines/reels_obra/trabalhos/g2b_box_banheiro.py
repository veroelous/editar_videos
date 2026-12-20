"""G2B — reel de 23/12/2026: box de banheiro e espelhos ("o cômodo que toda visita usa").
Assunto novo (nunca abordado nos posts da G2B). Fotos = MODELOS de referência da galeria do site (arquivos "*-exemplo"):
o texto apresenta os tipos que a G2B faz, sem afirmar que são obras entregues.
Bruto sintético: cada foto vira 4 s de cartão sobre fundo desfocado (0 abrir, 4 correr, 8 painel fixo, 12 sob medida, 16 espelho)."""
from compose_helpers import ph  # noqa

SEGS = [
    (0.0, 3.5, 0.2, 3.8, 1.00, 1.08, None),          # box de abrir (gancho)
    (3.5, 7.5, 4.2, 7.8, 1.08, 1.00, "whip_x"),      # box de correr
    (7.5, 11.5, 8.2, 11.8, 1.00, 1.08, "zoom"),      # painel fixo
    (11.5, 15.5, 12.2, 15.8, 1.06, 1.00, "leak"),    # sob medida (ficha técnica)
    (15.5, 19.5, 16.2, 19.8, 1.00, 1.08, "whip_y"),  # espelho
    (19.5, 23.0, 0.5, 3.5, 1.18, 1.30, "zoom", (0.42, 0.40)),  # detalhe da ferragem do box de abrir
]
END0, END1 = 23.0, 30.5
NO_AMBIENT = True
HOOK_KICKER, HOOK_TITLE, HOOK_EXIT = "fim de ano em casa", "O CÔMODO DA VISITA", 3.2
TAG_TXT = "BOX E ESPELHOS  •  SOB MEDIDA"
PHRASES = [
    ph(0.9, "Toda visita de fim de ano", "passa pelo banheiro.", 3.35),
    ph(3.85, "Box de correr:", "prático no dia a dia.", 7.3),
    ph(7.85, "Painel fixo:", "visual limpo, sem porta.", 11.3),
    ph(15.85, "Espelhos sob medida", "que ampliam o ambiente.", 19.3),
    ph(19.85, "Ferragem preta, cromada:", "o acabamento é seu.", 22.8),
]
FEATURES, FEATURES_END = [], 0.0
SPEC_SUB = "MODELOS G2B"   # fotos de referência, não obra entregue
SPEC = (11.8, 15.3, [
    ("MODELOS", "Abrir, correr e painel fixo"),
    ("VIDRO", "Temperado, como pede a norma"),
    ("FERRAGENS", "Preta, cromada e outras"),
    ("MEDIDA", "Sob medida para o seu banheiro"),
])
CTA_KICKER, CTA_TITLE = "vai reformar o banheiro em 2027?", "PEÇA SEU ORÇAMENTO"
CTA_SUB = "Foto e medidas do banheiro pelo WhatsApp."
CTA_SUB2 = "A G2B indica o modelo certo e envia a proposta."
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]
LOCATION = "São José dos Campos e região"
COVER_SRC, END_BG_SRC = 1.0, 9.0
COVER_KICKER, COVER_PILL = "fim de ano em casa", "BOX E ESPELHOS SOB MEDIDA"
COVER_TITLE = ["O CÔMODO", "DA VISITA"]
COVER_SUB = "Toda visita passa pelo banheiro."
# trilha (rodízio, 2ª volta): Ambient Cinematic — calma, combina com banheiro; entrada forte ~14,2 s no fim da capa
MUSIC = "assets/musicas/mokka_ambient_cinematic_soft_light.mp3"
MUSIC_START = 13.0
