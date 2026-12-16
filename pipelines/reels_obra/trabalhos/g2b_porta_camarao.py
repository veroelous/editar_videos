"""G2B — obra entregue: porta camarão (folhas articuladas) em alumínio preto com vidro jateado, residência alto padrão.
Bruto do Drive (2026-12-16, 32 s, 480x848). O áudio tem conversa de terceiros sem relação com a obra (com palavrão):
NO_AMBIENT obrigatório. Público: arquitetos e clientes residenciais."""
from compose_helpers import ph  # noqa

SEGS = [
    (0.0, 3.0, 0.0, 2.4, 1.00, 1.08, None),          # folhas abrindo, dobradiças à vista
    (3.0, 6.5, 2.4, 4.6, 1.08, 1.00, "whip_x"),      # quadro preto + vidro jateado
    (6.5, 10.0, 5.0, 8.0, 1.00, 1.08, "zoom"),       # mão dobrando as folhas
    (10.0, 14.0, 8.0, 11.5, 1.06, 1.00, "leak"),     # ambiente atrás do vidro (ficha técnica)
    (14.0, 17.5, 13.0, 17.0, 1.00, 1.08, "whip_y"),  # detalhe da borda / dobradiças
    (17.5, 21.0, 22.5, 26.0, 1.06, 1.00, "zoom"),    # folhas girando com a sala ao fundo
    (21.0, 24.0, 26.5, 29.0, 1.00, 1.08, "whip_x"),  # fechamento
]
END0, END1 = 24.0, 31.5
NO_AMBIENT = True
HOOK_KICKER, HOOK_TITLE, HOOK_EXIT = "obra entregue · residencial", "PORTA CAMARÃO", 2.7
TAG_TXT = "OBRA ENTREGUE  •  PORTA CAMARÃO"
PHRASES = [
    ph(0.9, "Porta camarão", "em alumínio preto.", 2.85),
    ph(3.35, "Vidro jateado:", "luz entra, privacidade fica.", 6.3),
    ph(6.85, "As folhas dobram", "e liberam o vão.", 9.8),
    ph(14.35, "Dobradiças alinhadas,", "movimento leve.", 17.3),
    ph(17.85, "Integra ou separa", "os ambientes num gesto.", 20.8),
    ph(21.35, "Feita sob medida", "para o seu projeto.", 23.8),
]
FEATURES, FEATURES_END = [], 0.0
SPEC = (10.3, 13.8, [
    ("TIPOLOGIA", "Porta camarão, folhas articuladas"),
    ("SISTEMA", "Alumínio na cor preta"),
    ("VIDRO", "Jateado"),
    ("APLICAÇÃO", "Residencial alto padrão"),
])
CTA_KICKER, CTA_TITLE = "quer integrar ambientes assim?", "ENVIE SEU PROJETO"
CTA_SUB = "Planta ou fotos e medidas do vão pelo WhatsApp."
CTA_SUB2 = "A G2B analisa e envia a proposta técnica."
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]
LOCATION = "São José dos Campos e região"
COVER_SRC, END_BG_SRC = 1.2, 9.5
COVER_KICKER, COVER_PILL = "obra entregue", "PARA ARQUITETOS E RESIDÊNCIAS"
COVER_TITLE = ["PORTA", "CAMARÃO"]
COVER_SUB = "Alumínio preto e vidro jateado."
# trilha (rodízio, 2ª volta): Future Technologies — a faixa há mais tempo sem uso
MUSIC = "assets/musicas/mokka_future_technologies_pray_for_u.mp3"
MUSIC_START = 0.5
