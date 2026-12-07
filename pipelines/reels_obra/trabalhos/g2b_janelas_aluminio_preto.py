"""G2B — instalação concluída: janelas de correr em alumínio preto, grandes vãos, prédio em obra (empreendimento).
Bruto do Drive "Vídeos 02/12/26" (enviado 2026-12-04, 35 s, sem fala). Público: construtoras, arquitetos, engenheiros."""
from compose_helpers import ph  # noqa

SEGS = [
    (0.0, 3.0, 4.8, 7.8, 1.00, 1.08, None),          # vão grande, vista para as torres
    (3.0, 6.5, 7.8, 11.0, 1.08, 1.00, "whip_x"),     # mão abrindo a folha de correr
    (6.5, 10.0, 0.0, 3.5, 1.00, 1.10, "zoom"),       # detalhe do perfil preto no canto
    (10.0, 14.0, 16.5, 20.0, 1.06, 1.00, "leak"),    # janela larga (ficha técnica)
    (14.0, 17.5, 25.0, 28.5, 1.00, 1.08, "whip_y"),  # folha aberta / vista
    (17.5, 21.5, 30.8, 34.5, 1.06, 1.00, "zoom"),    # ambiente já rebocado com a janela
]
END0, END1 = 21.5, 29.0
NO_AMBIENT = False
HOOK_KICKER, HOOK_TITLE, HOOK_EXIT = "instalação concluída · empreendimento", "JANELAS DE CORRER", 2.7
TAG_TXT = "INSTALAÇÃO  •  ALUMÍNIO PRETO"
PHRASES = [
    ph(0.9, "Janelas de correr", "para empreendimento.", 2.85),
    ph(3.35, "Abertura leve,", "deslizamento suave.", 6.3),
    ph(6.85, "Perfis em alumínio preto,", "acabamento de alto padrão.", 9.8),
    ph(14.35, "Grandes vãos,", "vista sem interrupção.", 17.3),
    ph(17.85, "Da alvenaria crua", "ao ambiente pronto.", 21.3),
]
FEATURES, FEATURES_END = [], 0.0
COTAS = [(0.6, 2.9, (70, 1290), (1010, 1290), "VÃO")]
SPEC = (10.3, 13.8, [
    ("TIPOLOGIA", "Janelas de correr, 2 folhas"),
    ("SISTEMA", "Alumínio na cor preta"),
    ("VIDRO", "Incolor"),
    ("APLICAÇÃO", "Empreendimento"),
])
CTA_KICKER, CTA_TITLE = "está com um empreendimento em obra?", "ENVIE SEU PROJETO"
CTA_SUB = "Planta ou quadro de esquadrias pelo WhatsApp."
CTA_SUB2 = "A G2B analisa e envia a proposta técnica da obra."
CONTACTS = ["(12) 98146-2275", "(12) 99662-3231"]
LOCATION = "São José dos Campos e região"
COVER_SRC, END_BG_SRC = 6.0, 18.5
COVER_KICKER, COVER_PILL = "instalação concluída", "PARA CONSTRUTORAS E ARQUITETOS"
COVER_TITLE = ["JANELAS EM", "ALUMÍNIO PRETO"]
COVER_SUB = "Grandes vãos para empreendimentos."
# trilha (rodízio): Ambient Cinematic — entrada forte ~14,2 s cai no fim da capa
MUSIC = "assets/musicas/mokka_ambient_cinematic_soft_light.mp3"
MUSIC_START = 13.0
