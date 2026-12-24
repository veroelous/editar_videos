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

# --- beats visuais (o palco NÃO repete a fala: só ícone/desenho, palavra de destaque, lista, número) -----------------------
def word(at, ic, w, **kw): return dict(kind="word", at=at, ic=ic, word=w, **kw)
def talk(at, *msgs): return dict(kind="talk", at=at, msgs=[dict(who=w, side=sd, ic=ic, lab=lab, at=a) for w, sd, ic, lab, a in msgs])
def hand(at): return dict(kind="hand", at=at)


def s1():
    return dict(title="Enquanto eu me *escondia*", cta_t=1500.0, scenes=[
        sc("A", [(T(2, "Enquanto"), L(2)[1])], [
            word(None, "cloud", "escondida"),
            word(T(2, "apresentavam"), ["heart", "sun"], "ao mundo", join="→")]),
        sc("B", [R(71, 74)], [
            word(None, "lock", "esconder"),
            word(T(72, "braço"), "mao", "o braço"),
            talk(T(73, "Então"), ("Filhas", "L", "heart", "minha mãe!", T(73, "essa"))),
            dict(kind="icons", at=T(74, "Ficavam"), head="E as crianças…", items=[
                dict(ic="cloud", lab="medo", at=T(74, "medo")), dict(ic="eye", lab="curiosidade", at=T(74, "curiosidade"))])]),
        sc("A", [R(75, 77)], [
            word(None, ["person", "person"], "a Nath", join="+"),
            talk(T(76, "Falava"), ("Nath", "L", "heart", "sem medo", T(76, "não"))),
            word(T(77, "Isso"), ["mao", "heart"], "bracinho da mamãe", join="=")]),
        sc("B", [R(82)], [
            talk(None, ("Manu", "R", "heart", "minha mãe", T(82, "essa"))),
            hand(L(82)[1] - 3.4)]),
    ])


def s2():
    return dict(title="A mãe pediu para me *demitir*", cta_t=1500.0, scenes=[
        sc("A", [R(113, 114)], [
            word(None, "school", "a escola"),
            talk(T(114, "Eu"), ("Amiga", "L", "bubble", "preciso falar", T(114, "Eu")))]),
        sc("B", [RW(116, "uma", None), R(117, 119)], [
            word(None, "phone", "uma mãe ligou"),
            word(T(117, "porque"), "mao", "minha mão"),
            word(T(119, "E"), "cross", "dispensada")]),
        sc("A", [R(123), R(127, 128)], [
            talk(None, ("Amiga", "L", "school", "minha escola", T(123, "eu"))),
            word(T(127, "Faculdade,"), "star", "melhor professora"),
            word(T(128, "muito"), "cross", "sem faculdade")]),
        sc("B", [R(139), R(141)], [
            word(None, "sun", "sem me esconder"),
            hand(T(141, "você"))]),
    ])


def s3():
    return dict(title="A menina e a *trança*", cta_t=1500.0, scenes=[
        sc("A", [R(209, 212)], [
            word(None, "book", "biblioteca"),
            talk(T(211, "Você"), ("Menina", "R", "braid", "e o cabelo?", T(211, "Você")))]),
        sc("B", [R(213, 216)], [
            word(None, "braid", "trança"),
            word(T(215, "olha"), "cross", "não consigo")]),
        sc("A", [R(224, 226)], [
            word(None, "person", "a menina voltou"),
            talk(T(225, "Ah,"), ("Menina", "R", "sparkle", "trouxe pra você", T(225, "Ah,")))]),
        sc("B", [R(232), R(234)], [
            word(None, ["braid", "check"], "a solução", join="="),
            word(T(232, "Deus"), ["heart", "person"], "Deus usou crianças", join="+"),
            hand(L(234)[1] - 2.2)]),
    ])


def s4():
    return dict(title="Eu posso afirmar que eu me *amo*", cta_t=1500.0, scenes=[
        sc("A", [R(265, 266)], [
            word(None, "sun", "todo dia"),
            dict(kind="icons", at=T(266, "Eu"), head="Tem dias em que eu…", items=[
                dict(ic="cloud", lab="fico triste", at=T(266, "triste")), dict(ic="lock", lab="quero me trancar", at=T(267, "trancada"))])]),
        sc("B", [RW(267, "Aí", None), R(268)], [
            word(None, "cloud", "respira fundo"),
            word(T(268, "Deus"), ["sparkle", "heart"], "transformada", join="→")]),
        sc("A", [R(270, 271)], [
            dict(kind="steps", at=None, items=[
                dict(t="afirmo quem eu sou", ic="sun", at=T(270, "afirmando")), dict(t="guerreira", ic="star", at=T(271, "Guerreiro")),
                dict(t="forte", ic="heart", at=T(271, "forte"))])]),
        sc("B", [R(272, 274)], [
            word(None, "heart", "eu me amo"),
            dict(kind="number", at=T(274, "Eu"), value=100, suffix="% eu me amo", label="", ring=1.0)]),
    ])


def s5():
    return dict(title="Ônibus lotado, duas *filhas*", cta_t=1500.0, scenes=[
        sc("A", [R(300, 301)], [
            word(None, "person", "ao médico"),
            dict(kind="icons", at=T(301, "Manu"), items=[dict(ic="person", lab="Manu", at=T(301, "Manu")), dict(ic="person", lab="Nath", at=T(301, "Natália"))], arrows=False)]),
        sc("B", [R(302, 305)], [
            dict(kind="icons", at=None, head="O ônibus lotado…", items=[dict(ic="bus", lab="em pé", at=T(302, "ônibus")),
                                                                         dict(ic="heart", lab="a Manu no colo", at=T(303, "Segurando")), dict(ic="person", lab="a Nath dormindo", at=T(304, "dormiu"))]),
            word(T(305, "E"), "cross", "ninguém levantou")]),
        sc("A", [R(306, 308)], [
            word(None, "eye", "alguém viu"),
            talk(T(307, "E"), ("Alguém", "L", "check", "senta aqui", T(307, "pediu")))]),
        sc("B", [R(313)], [
            word(None, "star", "desafios"),
            hand(L(313)[1] - 2.0)]),
    ])


def s6():
    return dict(title="O que ele veio *roubar*", cta_t=1500.0, scenes=[
        sc("A", [R(357, 358)], [
            word(None, "book", "João 10:10"),
            word(T(358, "ladrão"), "cross", "o ladrão")]),
        sc("B", [R(362, 364)], [
            dict(kind="steps", at=None, items=[
                dict(t="a minha paz", ic="sun", at=T(362, "paz")), dict(t="a minha alegria", ic="sparkle", at=T(362, "alegria")),
                dict(t="a minha esperança", ic="star", at=T(362, "esperança"))]),
            word(T(363, "sonho"), "heart", "o meu sonho")]),
        sc("A", [R(364)], [
            dict(kind="steps", at=None, items=[
                dict(t="casar", ic="heart", at=T(364, "Casar,")), dict(t="ter filhos", ic="person", at=T(364, "filhos"))]),
            word(T(364, "roubar"), "cross", "tudo roubado")]),
        sc("B", [R(359, 360)], [
            word(None, "sun", "vida"),
            hand(T(360, "Abundância,"))]),
    ])


SPECS = dict(s1=s1, s2=s2, s3=s3, s4=s4, s5=s5, s6=s6)


def build(name, raw, clean):
    global _RAW, _LINES
    _RAW = raw; _LINES = _lines(raw)
    return SPECS[name]()
