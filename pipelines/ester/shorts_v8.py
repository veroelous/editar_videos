#!/usr/bin/env python3
"""Roteiros dos 6 shorts do vídeo 8 ("15 de nov": maternidade). Cada cena = trechos do bruto + beats de animação.
Tempos são sempre do bruto, achados pelas palavras da transcrição (linha L<n> = frase numerada pelo mesmo critério do vídeo longo)."""
import re

_RAW = []
_LINES = []


def _norm(x): return re.sub(r"[^\wÀ-ÿ]", "", x).lower()


def _lines(raw):
    out, cur, i0 = [], [], None
    for i, w in enumerate(raw):
        if i0 is None: i0 = i
        cur.append(i)
        if (w["w"][-1] in ".?!" and len(cur) > 6) or len(cur) > 45:
            out.append((i0, i)); cur = []; i0 = None
    if cur: out.append((i0, len(raw) - 1))
    return out


def L(n): a, b = _LINES[n - 1]; return _RAW[a]["s"], _RAW[b]["e"]
def R(n0, n1=None): return L(n0)[0], L(n1 or n0)[1]


def T(n, word, nth=1):
    a, b = _LINES[n - 1]; c = 0
    for i in range(a, b + 1):
        if _norm(_RAW[i]["w"]) == _norm(word):
            c += 1
            if c == nth: return _RAW[i]["s"]
    raise KeyError(f"L{n}: palavra {word!r} #{nth} não achada")


def RW(n, w0, w1=None, nth1=1):
    """trecho de dentro de uma linha: da palavra w0 até o fim da palavra w1 (ou da linha)"""
    a, b = _LINES[n - 1]; s = T(n, w0)
    if w1 is None: return s, _RAW[b]["e"]
    c = 0
    for i in range(a, b + 1):
        if _norm(_RAW[i]["w"]) == _norm(w1):
            c += 1
            if c == nth1: return s, _RAW[i]["e"]
    raise KeyError(w1)


def K(*lines):   # beat "kin"
    return lines


def sc(theme, ranges, beats): return dict(theme=theme, ranges=ranges, beats=beats)
def kin(at, *ls, **kw): return dict(kind="kin", at=at, lines=[dict(t=t, sz=sz, at=a, hi=h, st=st) for t, sz, a, h, st in ls], **kw)
def ln(t, sz, at, hi=False, st="serif"): return (t, sz, at, hi, st)


# -----------------------------------------------------------------------------------------------------------------
def s1():
    return dict(title="Enquanto eu me *escondia*", cta_t=1500.0, scenes=[
        sc("A", [(T(2, "Enquanto"), L(2)[1])], [
            kin(None, ln("Enquanto eu me", 46, T(2, "Enquanto")), ln("escondia,", 96, T(2, "escondia"), True), ln("minhas filhas", 48, T(2, "filhas")),
                ln("me apresentavam", 60, T(2, "apresentavam"), True), ln("ao mundo", 48, T(2, "mundo")))]),
        sc("B", [R(71, 74)], [
            kin(T(71, "queria"), ln("Eu queria", 58, T(71, "queria")), ln("me esconder.", 100, T(71, "esconder"), True)),
            kin(T(72, "buscar"), ln("Ao buscar e levar,", 50, T(72, "buscar")), ln("eu escondia", 66, T(72, "sempre", 2)), ln("o meu braço", 92, T(72, "braço"), True)),
            kin(T(73, "Então"), ln("Elas me chamavam:", 46, T(73, "chamavam")), ln("“essa daqui", 74, T(73, "essa"), True), ln("é a minha mãe”", 74, T(73, "minha"), True)),
            dict(kind="icons", at=T(74, "Ficavam"), head="E as crianças…", items=[
                dict(ic="cloud", lab="medo", at=T(74, "medo")), dict(ic="eye", lab="curiosidade", at=T(74, "curiosidade"))])]),
        sc("A", [R(75, 77)], [
            kin(T(75, "Nath"), ln("A Nath chamava", 52, T(75, "Nath")), ln("os amiguinhos", 84, T(75, "amiguinho"), True)),
            dict(kind="bubble", at=T(76, "Falava"), sz=31, msgs=[
                dict(who="Nath", side="L", text="Não precisa ter medo, ó!", at=T(76, "não")),
                dict(who="Nath", side="L", text="Isso daqui é o bracinho da minha mãe. O papai do céu fez ela dessa forma.", at=T(77, "Isso"))])]),
        sc("B", [R(82)], [
            dict(kind="bubble", at=None, sz=33, msgs=[
                dict(who="Manu", side="R", text="Essa daqui é minha mãe. Ela não tem a mão, o Papai do Céu fez ela dessa forma.", at=T(82, "essa"))]),
            dict(kind="hand", at=L(82)[1] - 3.4)]),
    ])


def s2():
    return dict(title="A mãe pediu para me *demitir*", cta_t=1500.0, scenes=[
        sc("A", [R(113, 114)], [
            kin(T(113, "um"), ln("Um dia, minha amiga,", 46, T(113, "dia")), ln("a dona da escola,", 60, T(113, "chegou"), True), ln("me chamou", 80, T(113, "falou"), True)),
            dict(kind="bubble", at=T(114, "Eu"), sz=36, msgs=[dict(who="Amiga", side="L", text="Ester, eu preciso falar com você.", at=T(114, "Eu"))])]),
        sc("B", [RW(116, "uma", None), R(117, 119)], [
            kin(T(116, "uma"), ln("Uma mãe ligou", 70, T(116, "uma"), True), ln("para a escola", 56, T(116, "aqui"))),
            dict(kind="bubble", at=T(117, "porque"), sz=34, msgs=[
                dict(who="Filha", side="R", text="A professora não tem mão!", at=T(117, "falando"))]),
            kin(T(119, "E"), ln("Para a filha continuar,", 50, T(119, "pra")), ln("eu precisava", 66, T(119, "eu"), True), ln("ser dispensada.", 84, T(119, "dispensar"), True))]),
        sc("A", [R(123), R(127, 128)], [
            dict(kind="bubble", at=None, sz=34, msgs=[
                dict(who="Amiga", side="L", text="Eu falei para ela tirar a filha dela da minha escola.", at=T(123, "eu"))]),
            kin(T(127, "Faculdade,"), ln("“Você é uma das", 52, T(127, "você")), ln("melhores professoras”", 74, T(127, "melhores"), True),
                ln("e eu sem faculdade", 50, T(128, "muito")))]),
        sc("B", [R(139), R(141)], [
            kin(T(139, "Então,"), ln("Eu comecei a ver:", 50, T(139, "comecei")), ln("não precisava", 74, T(139, "precisava")), ln("me esconder tanto", 84, T(139, "esconder"), True)),
            dict(kind="hand", at=T(141, "você"), lines=["Uma pessoa normal.", "Uma mãe como outra qualquer."])]),
    ])


def s3():
    return dict(title="A menina e a *trança*", cta_t=1500.0, scenes=[
        sc("A", [R(209, 212)], [
            kin(T(209, "Mas"), ln("Eu também ficava", 48, T(209, "também")), ln("na biblioteca", 80, T(209, "biblioteca"), True), ln("dos pequenininhos", 58, T(209, "pequenininhos"))),
            dict(kind="bubble", at=T(211, "Você"), sz=34, msgs=[
                dict(who="Menina", side="R", text="Tia, você não tem a mão. Como faz para pentear o cabelo das suas filhas?", at=T(211, "Você"))])]),
        sc("B", [R(213, 216)], [
            dict(kind="icons", at=T(214, "Aí"), head="E ela perguntou:", items=[dict(ic="braid", lab="trança?", at=T(214, "trança"))]),
            kin(T(215, "olha"), ln("“Trança é uma coisa", 50, T(215, "trança")), ln("que eu não consigo”", 66, T(215, "não"), True))]),
        sc("A", [R(224, 226)], [
            kin(T(224, "Estava"), ln("Na sexta-feira,", 56, T(224, "Estava")), ln("a menina voltou", 70, T(224, "veio"), True)),
            dict(kind="bubble", at=T(225, "Ah,"), sz=33, msgs=[
                dict(who="Menina", side="R", text="Eu trouxe isso daqui pra você ver. Com isso você consegue fazer trança!", at=T(225, "Ah,"))])]),
        sc("B", [R(232), R(234)], [
            dict(kind="icons", at=None, items=[dict(ic="braid", lab="ela achou a solução", at=T(232, "Então,"))]),
            kin(T(232, "Deus"), ln("Deus foi usando", 62, T(232, "Deus"), True), ln("até as crianças", 82, T(232, "crianças"), True), ln("para me ajudar", 54, T(234, "ajudar"))),
            dict(kind="hand", at=L(234)[1] - 2.2, lines=["Nessa minha cura.", "Simples assim."])]),
    ])


def s4():
    return dict(title="Eu posso afirmar que eu me *amo*", cta_t=1500.0, scenes=[
        sc("A", [R(265, 266)], [
            kin(None, ln("Eu tenho que", 48, T(265, "eu")), ln("lutar todos", 74, T(265, "lutar"), True), ln("os dias", 74, T(265, "dias"), True)),
            dict(kind="icons", at=T(266, "Eu"), head="Tem dias em que eu…", items=[
                dict(ic="cloud", lab="fico triste", at=T(266, "triste")), dict(ic="lock", lab="quero me trancar", at=T(267, "trancada"))])]),
        sc("B", [RW(267, "Aí", None), R(268)], [
            kin(T(267, "Aí"), ln("Aí eu respiro", 56, T(267, "respiro")), ln("fundo e falo:", 56, T(267, "fundo")), ln("“não.”", 110, T(267, "não"), True)),
            kin(T(268, "Deus"), ln("Deus já me", 60, T(268, "Deus")), ln("transformou", 94, T(268, "transformou"), True))]),
        sc("A", [R(270, 271)], [
            dict(kind="steps", at=T(270, "afirmando"), items=[
                dict(t="afirmo quem eu sou", ic="sun", at=T(270, "afirmando")), dict(t="mulher guerreira", ic="star", at=T(271, "Guerreiro")),
                dict(t="mulher forte", ic="heart", at=T(271, "forte"))])]),
        sc("B", [R(272, 274)], [
            kin(T(272, "Eu"), ln("Eu sou uma pessoa", 48, T(272, "pessoa")), ln("que me ama.", 84, T(272, "ama"), True)),
            dict(kind="number", at=T(274, "Eu"), value=100, suffix="% eu me amo", label="", ring=1.0)]),
    ])


def s5():
    return dict(title="Ônibus lotado, duas *filhas*", cta_t=1500.0, scenes=[
        sc("A", [R(300, 301)], [
            kin(None, ln("Uma vez eu precisei", 44, T(300, "uma")), ln("ir ao médico", 76, T(300, "médico"), True), ln("com as duas", 60, T(300, "duas"), True)),
            dict(kind="icons", at=T(301, "Manu"), items=[dict(ic="person", lab="Manu", at=T(301, "Manu")), dict(ic="person", lab="Nath", at=T(301, "Natália"))], arrows=False)]),
        sc("B", [R(302, 305)], [
            dict(kind="icons", at=T(302, "O"), head="O ônibus lotado…", items=[dict(ic="bus", lab="em pé", at=T(302, "ônibus")),
                                                                              dict(ic="heart", lab="a Manu no colo", at=T(303, "Segurando")), dict(ic="person", lab="a Nath dormindo", at=T(304, "dormiu"))]),
            kin(T(305, "E"), ln("E ninguém", 66, T(305, "ninguém"), True), ln("para dar lugar.", 84, T(305, "lugar"), True))]),
        sc("A", [R(306, 308)], [
            kin(T(306, "Até"), ln("Até que alguém", 52, T(306, "Até")), ln("viu a situação", 70, T(306, "situação"), True)),
            dict(kind="bubble", at=T(307, "E"), sz=34, msgs=[dict(who="Alguém", side="L", text="Levanta e dá lugar pra ela sentar.", at=T(307, "pediu"))])]),
        sc("B", [R(313)], [
            kin(None, ln("Eram desafios", 56, T(313, "desafios")), ln("que eu precisei", 56, T(313, "que")), ln("enfrentar.", 100, T(313, "enfrentar"), True)),
            dict(kind="hand", at=L(313)[1] - 2.0, lines=["E eu fui vencendo", "cada um deles."])]),
    ])


def s6():
    return dict(title="O que ele veio *roubar*", cta_t=1500.0, scenes=[
        sc("A", [R(357, 358)], [
            kin(None, ln("João 10:10", 88, T(357, "João"), True), ln("“O ladrão veio", 56, T(358, "ladrão")), ln("pra roubar, matar", 56, T(358, "roubar")), ln("e destruir.”", 56, T(358, "destruir"))),
        ]),
        sc("B", [R(362, 364)], [
            dict(kind="steps", at=T(362, "Então"), items=[
                dict(t="a minha paz", ic="dove" if False else "sun", at=T(362, "paz")), dict(t="a minha alegria", ic="sparkle", at=T(362, "alegria")),
                dict(t="a minha esperança", ic="star", at=T(362, "esperança"))]),
            kin(T(363, "É"), ln("minha felicidade", 64, T(363, "felicidade"), True), ln("o meu sonho…", 64, T(363, "sonho")))]),
        sc("A", [R(364)], [
            kin(None, ln("Casar.", 90, T(364, "Casar,"), True), ln("Ter filhos.", 90, T(364, "filhos"), True), ln("Ele veio roubar", 48, T(364, "roubar")), ln("tudo isso.", 64, T(364, "isso")))]),
        sc("B", [R(359, 360)], [
            kin(T(359, "Mas"), ln("Mas eu vim", 64, T(359, "vim")), ln("para que tenham vida", 54, T(359, "tenham"), True)),
            dict(kind="hand", at=T(360, "Abundância,"), lines=["Vida em abundância.", "Uma vida plena."])]),
    ])


SPECS = dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6)


def build(name, raw, clean):
    global _RAW, _LINES
    _RAW = raw; _LINES = _lines(raw)
    return SPECS[name]()
