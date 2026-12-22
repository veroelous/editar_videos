"""Gera lote3|4|5/Informações para publicar.md. Uso: python3 lib/textos_lotes_3_4_5.py (depois: python3 pacote.py)"""
import os
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
# lote: (nome, "completo", [(data, arquivo, short normal, título, descrição, CTA, tags yt, legenda, tags ig)])
L = {
3: ("Retrospectiva", "Vídeo completo", [
("sáb 09/01", "09_sete_voltas_no_quarteirao.mp4", "retrospectiva-reel-03-fe-nao-e-controle", "Sete voltas no quarteirão para convencer Deus",
"Vigília, jejum, sete voltas no quarteirão, subir o monte… tudo para Deus fazer o que eu estou mandando. Mas se sou eu que determino o que vai acontecer, quem é Deus nessa história?\n\nEu posso orar pedindo a misericórdia dele. Mas preciso ter intimidade para entender o que está no coração dele.",
"Você ora para mandar ou para entender? Comenta INTIMIDADE.", "#oração #fé #intimidadecomdeus #animação #shorts",
"1ª volta no quarteirão… 2ª… 7ª! 🏃💦\n\nE Deus: \"Mas isso não está nos meus planos, Zé.\" 😅\n\nVigília, jejum e monte não são controle remoto de Deus. Pode orar, pode pedir misericórdia. Mas fé também é ter intimidade para entender o que está no coração dele. ❤️\n\nMarca aquele amigo que já está na sexta volta!", "#oração #fé #intimidadecomdeus #jejum #vidacristã #humorcristão #animação #reels"),
("qui 14/01", "12_100_gramas_de_mortadela.mp4", "retrospectiva-reel-10-deus-esta-onde-voce-esta", "100 gramas de mortadela e uma oração",
"Você está no balcão do mercado, pede 100 gramas de mortadela e a atendente está com o olho cheio de lágrima. O que você faz? Ora ali mesmo ou fala \"domingo tem culto lá na igreja\"?\n\nA presença de Deus não fica esperando no prédio. Ela te acompanha.",
"Onde você já orou por alguém? Comenta AQUI PODE.", "#oração #igreja #presençadedeus #animação #shorts",
"\"100 gramas de mortadela, por favor.\" 🥪\n\nE a atendente chorando atrás do balcão. 😢\n\nVersão 1: \"Vou orar por você.\" Ali mesmo, no mercado. 🙏\nVersão 2: \"Olha, domingo lá na igreja tem culto…\" 🤦\n\nQual das duas é você? A presença não fica presa no prédio: ela te acompanha.", "#oração #igreja #presençadedeus #evangelismo #vidacristã #humorcristão #animação #reels"),
("qui 21/01", "14_o_parente_no_dia_errado.mp4", "retrospectiva-reel-09-deus-nao-e-agenda", "O parente veio no dia errado",
"O parente viajou 120 km para te visitar. Mas hoje é dia de fazer um negócio na igreja, e em primeiro lugar é Deus, né? Então tchau, tio!\n\nSerá que é Deus que está em primeiro lugar, ou é uma agenda? Eu posso ir àquele aniversário, e Deus está lá comigo.",
"O que ocupa o primeiro lugar: Deus ou a agenda? Comenta AGENDA.", "#família #igreja #prioridades #animação #shorts",
"O tio veio de Osasco. 120 km. Com mala e tudo. 🚗🧳\n\n\"Tchau, tio, hoje tem coisa na igreja!\" 👋\n\nQuantas festas de aniversário a gente já perdeu assim? 🎂 Às vezes quem está em primeiro lugar não é Deus. É a agenda.\n\nAonde eu for, eu levo Deus comigo. Manda para aquele parente que você está devendo uma visita!", "#família #igreja #prioridades #parente #vidacristã #humorcristão #animação #reels"),
("ter 26/01", "16_seu_nome_escrito_a_lapis.mp4", "retrospectiva-reel-06-quem-decide-quem-pertence", "Seu nome escrito a lápis?",
"\"Se você não fizer tal coisa, Deus vai riscar o seu nome do livro da vida.\" Como se o nome do Joãozinho estivesse lá escrito a lápis e a gente andasse com a borracha na mão.\n\nPor que a gente quer tanto ter um poder que não é nosso?",
"Quem decide quem pertence? Comenta PERTENÇO.", "#livrodavida #graça #igreja #animação #shorts",
"O nome do Joãozinho está no livro da vida ou não está? Quem decide? 📺\n\nLigue agora e vote! ☎️😂\n\nTem gente que anda com a borracha na mão: \"se você não fizer isso assim, assim e assim, nós vamos riscar.\" ✏️ Só que esse poder não é nosso.\n\nMarca um Joãozinho que precisa ouvir isso.", "#livrodavida #graça #pertencer #igreja #vidacristã #humorcristão #animação #reels"),
]),
4: ("Zorobabel e Videira", "Pregação completa", [
("seg 18/01", "10_comecou_no_pique_e_parou.mp4", "11_nao_por_forca", "Começou o ano no pique e já parou tudo?",
"Lista de ano novo: emagrecer, fazer curso, ler a Bíblia toda. Hoje é 18 de janeiro e já parou tudo?\n\nCom o povo que reconstruía o templo aconteceu parecido: a obra parou por anos, por desânimo e por ataque. E a resposta veio em Zacarias 4:6: não por força nem por violência, mas pelo meu Espírito.",
"O que você já parou este ano? Comenta PELO ESPÍRITO.", "#anonovo #janeiro #zacarias #animação #shorts",
"1º de janeiro: emagrecer, fazer curso, ler a Bíblia TODA! 🎆💪\n\n18 de janeiro: 🛋️🍕\n\nCalma, não é só com você. A obra do templo também parou, e por anos. Desânimo e ataque existem. 🎯\n\n\"Não por força nem por violência, mas pelo meu Espírito.\" (Zacarias 4:6)\n\nPare de tentar resolver tudo no braço. Marca quem já largou a lista!", "#anonovo #janeiro #metas #zacarias #vidacristã #humorcristão #animação #reels"),
("sáb 30/01", "19_vamos_trancar_deus_na_igreja.mp4", "05_deus_nao_mora_em_predios", "Vamos trancar Deus na igreja?",
"No louvor a gente fala: \"Deus está aqui\". Aí o culto acaba, meio-dia todo mundo vai embora, e Deus? Vai ficar trancado no prédio até domingo?\n\nO Espírito Santo sai dali com você e vai para a sua casa. Ele não vem pelo prédio. Vem por sua causa.",
"Onde Deus mora? Comenta HABITA EM MIM.", "#espíritosanto #igreja #presençadedeus #animação #shorts",
"Acabou o culto. Meio-dia. Todo mundo correndo para o almoço. 🍗🏃\n\nE Deus, fica trancado aí até domingo? 🔒⛪\n\nNão! Ele sai com você e vai para a sua casa. 🏠 Não é o prédio. Ele vem por sua causa, porque te ama e quer habitar no seu coração. ❤️\n\nManda para quem deixa Deus na igreja e só busca no domingo!", "#espíritosanto #igreja #presençadedeus #domingo #vidacristã #humorcristão #animação #reels"),
("qui 11/02", "20_jejum_nao_e_dieta.mp4", "07_jejum_nao_e_dieta", "Jejum não é dieta",
"\"Vou fazer um jejum aqui para perder 5 quilos.\" Isso não é jejum. Seja sincero e fala: estou de dieta. Aí sim, é outra coisa.\n\nJejum é espiritual. É respirar fundo e largar aquelas coisinhas que você sabe quais são. Não consegue 40 dias? Faz 10. Começa com 5. Mas começa!",
"Do que você precisa jejuar? Comenta JEJUM.", "#jejum #dieta #quaresma #animação #shorts",
"\"Vou fazer um jejum para perder 5 quilos.\" ⚖️\n\nMeu filho, isso é DIETA. 🥗😂\n\nJejum é quando você ia dar uma cacetada em alguém… respira fundo… e entrega uma flor. 🔨➡️🌼\n\nNão consegue 40 dias? Faz 10. Começa com 5. Mas começa! 💪\n\nMarca quem está \"jejuando\" para caber na roupa.", "#jejum #dieta #quaresma #oração #vidacristã #humorcristão #animação #reels"),
("ter 09/02", "23_a_biblia_nao_e_self_service.mp4", "04_biblia_nao_e_autoajuda", "A Bíblia não é self-service",
"\"Vamos ver que versículo vai ter hoje aqui…\" Um pouquinho de promessa, um salmo 23 e pula o que incomoda. Só que a Bíblia não é um catálogo de promessas para massagear o nosso ego.\n\nA história não é sobre mim, nem sobre você. É tudo sobre ele.",
"Você lê ou só escolhe o versículo do dia? Comenta É SOBRE ELE.", "#bíblia #versículododia #jesus #animação #shorts",
"Self-service de versículo: 🍽️\n\n✅ Promessa\n✅ Salmo 23\n✅ Bênção\n🕸️ Arrepender\n🕸️ Perdoar\n\nEssas duas cubas do canto estão cheias de teia de aranha… 👀😂\n\nA Bíblia não é catálogo, não é coach e não é autoajuda. A história é sobre ele.\n\nQual cuba você anda pulando?", "#bíblia #versículododia #jesus #palavradedeus #vidacristã #humorcristão #animação #reels"),
("sáb 13/02", "24_dez_anos_zoado.mp4", "08_jesus_te_ama_mesmo_assim", "Dez anos na igreja e zoado?",
"Eu posso chegar na igreja de qualquer jeito? Pode! A porta está aberta. Eu posso continuar 10 anos do mesmo jeito? Aí não.\n\nJesus te ama mesmo você sendo errado. Ele não concorda com o seu erro, mas te ama. E ele é forte o bastante para mudar você. (Contém ironia!)",
"O que Deus já mudou em você? Comenta AMÉM.", "#jesus #transformação #igreja #animação #shorts",
"Pode chegar na igreja de qualquer jeito? PODE! De boia e skate, se precisar. 🛹🛟\n\nPode ficar 10 anos do mesmo jeito? NÃO. 🕸️\n\n\"Ah, mas Deus não consegue me mudar.\" Nossa, então você é mais forte que Deus? 💪☀️😅\n\nEle te ama assim. E, por amar, não te deixa assim. Conta aqui: o que ele já mudou em você?", "#jesus #transformação #graça #igreja #vidacristã #humorcristão #animação #reels"),
]),
5: ("Lucas 11", "Pregação completa", [
("ter 12/01", "11_voce_vai_ter_que_me_engolir.mp4", "05_voce_vai_ter_que_me_engolir", "Você vai ter que me engolir",
"Existem muitas partes, mas um só corpo. Você pode até não querer que eu seja, mas eu sou do corpo. Então vai ter que me engolir! E eu ainda dou uma travada na passagem.\n\nO fulano não faz do seu jeito? Foi Deus que colocou ele ali daquele jeito.",
"Quem você precisa engolir na igreja? Comenta CORPO.", "#corpodecristo #igreja #unidade #animação #shorts",
"Um só corpo. Muitas partes. E você vai ter que me engolir! 😂\n\n(E eu ainda vou travar na garganta, só para dar trabalho. 😮‍💨)\n\n\"Ah, mas o fulano não faz do meu jeito.\" Foi Deus que pôs ele ali, daquele jeito mesmo. 🧩\n\nMarca, com amor, alguém que precisa te engolir na igreja. 👀", "#corpodecristo #igreja #unidade #irmãos #vidacristã #humorcristão #animação #reels"),
("sáb 23/01", "15_a_greve_do_intestino.mp4", "06_a_parte_menos_honrosa", "A greve do intestino",
"Qual é a parte mais importante do corpo? O cérebro? O coração? Espera ter uma crise intestinal para você ver.\n\nNa igreja também tem ministério que ninguém está vendo. Mas quem tem que ver vai ver.",
"Qual ministério ninguém vê na sua igreja? Comenta HONRA.", "#igreja #servir #ministério #animação #shorts",
"Cérebro em 1º, coração em 2º, pulmão em 3º. 🧠❤️🫁\n\nAí o intestino entrou em GREVE. ✊🚫🚽\n\nAgora me fala qual é o mais importante. 😂\n\nTem gente que varre, arruma cadeira e lava louça, e ninguém está nem vendo. 🧹 Mas quem tem que ver vai ver.\n\nMarca alguém que serve sem aparecer. Hoje a honra é dessa pessoa! 👑", "#igreja #servir #ministério #honra #vidacristã #humorcristão #animação #reels"),
("qui 28/01", "17_isso_e_igreja_ou_e_clube.mp4", "02_isso_nao_esta_na_biblia", "Isso é igreja ou é clube?",
"\"Faz a tua parte que eu te ajudarei.\" Todo mundo fala que é versículo. Mas não está na Bíblia!\n\nE gostar de churrasco e de gente, mas não ler a Bíblia e não orar, é o quê? É um clube. Igreja fica de pé com as três pernas: Bíblia, oração e pessoas.",
"Qual frase você achava que era versículo? Comenta TRIPÉ.", "#bíblia #igreja #oração #animação #shorts",
"\"Deus ajuda quem cedo madruga.\" 🐓\n\nQual é o livro, capítulo e versículo? Pode procurar. A gente espera… 📖⏳😂\n\nTem churrasco? Tem. Tem piscina? Tem. Tem Bíblia e oração? Ih… 🥩🏊 Então é clube.\n\nIgreja é banquinho de três pernas: Bíblia, oração e pessoas. Tirou uma, cai.\n\nQual frase você jurava que era versículo?", "#bíblia #igreja #oração #comunhão #vidacristã #humorcristão #animação #reels"),
("qui 04/02", "22_a_novela_mexicana_da_ceia.mp4", "01_fui_ensinado_errado_sobre_a_ceia", "A novela mexicana da ceia",
"Eu fui ensinado assim: se tiver algum pecado ou alguma falha, não tome a ceia. Aí era um tal de levanta pra cá, levanta pra lá, pedir perdão para todo mundo. E o cara da bateria não pedia perdão para ninguém! Uma novela mexicana.\n\nO pão representa. O vinho representa. E o corpo somos nós. (O começo é irônico: é como me ensinaram, não o jeito que é.)",
"Como te ensinaram sobre a ceia? Comenta CEIA.", "#ceia #santaceia #igreja #animação #shorts",
"Dia de ceia, e a igreja inteira de olho no baterista: \"será que ele vai pedir perdão?\" 🔭🥁\n\nNÃO PEDIU! 😱📺 (música de novela mexicana)\n\nFoi assim que me ensinaram. E era para ser uma alegria…\n\nO pão representa. O vinho representa. E o corpo somos nós. 🍞🍷❤️\n\nNa sua igreja também tinha essa novela? Conta aqui.", "#ceia #santaceia #igreja #comunhão #vidacristã #humorcristão #animação #reels"),
])}
for n, (origem, comp, D) in L.items():
    o = f"# Informações para publicar: desenhos do Lote {n} (Seu Missias)\n\nSão **{len(D)} desenhos** verticais ({origem}), com a voz do Manoel. É só copiar o que está em cada caixa cinza e colar, sem mudar nada. O documento com os 24 desenhos juntos, na ordem de postagem, é o `pacote/Informações para publicar.md`.\n\n## Quando postar\n\n| Data e hora (São Paulo) | Arquivo | Short normal do mesmo trecho |\n|---|---|---|\n"
    o += "".join(f"| {d[0]}, 12:00 | `{d[1]}` | `{d[2]}` |\n" for d in D) + "\n**Regra:** o desenho sai pelo menos **3 dias depois** do Short normal do mesmo trecho.\n\n"
    for i, d in enumerate(D, 1):
        t = f"{d[3]} (versão desenho) | Seu Missias"; assert len(t) <= 100
        y = f"{d[4]}\n\n💬 {d[5]}\n▶ {comp} no canal Seu Missias.\n\n{d[6]}"; g = f"{d[7]}\n\n💬 {d[5]}\n▶ {comp} no YouTube, no canal Seu Missias.\n\n{d[8]}"; assert len(g) < 2200
        o += f"## {i}. {d[3]}\n\nArquivo: `{d[1]}` · Postar: **{d[0]}, 12:00**\n\n**YouTube: título**\n```\n{t}\n```\n\n**YouTube: descrição**\n```\n{y}\n```\n\n**Instagram: legenda**\n```\n{g}\n```\n\n"
    open(f"{A}/lote{n}/Informações para publicar.md", "w").write(o)
