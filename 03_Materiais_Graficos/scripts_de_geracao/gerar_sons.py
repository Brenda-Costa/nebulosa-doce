# -*- coding: utf-8 -*-
"""
Gera a trilha sonora e os efeitos sonoros do jogo "Nebulosa Doce" (arquivos .wav).

Todos os sons são sintetizados por código (ondas quadrada, triangular e ruído),
no estilo "chiptune" dos videogames antigos. Por isso não há direitos autorais
de terceiros envolvidos.

Uso: python gerar_sons.py   (grava em 03_Materiais_Graficos/sons)
"""
import os
import wave

import numpy as np

TAXA = 22050
AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(os.path.dirname(AQUI), "sons")


def tempo(seg):
    return np.arange(int(TAXA * seg)) / TAXA


def quadrada(freq, seg, duty=0.5):
    t = tempo(seg)
    fase = np.cumsum(np.broadcast_to(freq, t.shape) / TAXA) if np.ndim(freq) else t * freq
    return np.where((fase % 1.0) < duty, 1.0, -1.0)


def triangular(freq, seg):
    fase = tempo(seg) * freq
    return 2 * np.abs(2 * (fase % 1.0) - 1) - 1


def ruido(seg, semente=1):
    return np.random.default_rng(semente).uniform(-1, 1, int(TAXA * seg))


def envelope(n, ataque=0.005, queda=None):
    e = np.ones(n)
    a = max(1, int(TAXA * ataque))
    e[:a] = np.linspace(0, 1, a)
    if queda:
        e *= np.exp(-np.arange(n) / (TAXA * queda))
    return e


def gravar(nome, sinal, volume=0.6):
    os.makedirs(SAIDA, exist_ok=True)
    sinal = np.clip(sinal * volume, -1, 1)
    dados = (sinal * 32767).astype("<i2").tobytes()
    with wave.open(os.path.join(SAIDA, nome), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        w.writeframes(dados)
    print(f"{nome}: {len(sinal) / TAXA:.2f} s")


def nota(n):
    """Número MIDI -> frequência em Hz (69 = Lá 440 Hz)."""
    return 440.0 * 2 ** ((n - 69) / 12)


# ---------------- efeitos ----------------
def efeito_tiro():
    seg = 0.12
    f = np.linspace(1400, 600, int(TAXA * seg))
    s = quadrada(f, seg, 0.25)
    return s * envelope(len(s), 0.002, 0.05)


def efeito_explosao():
    seg = 0.5
    r = ruido(seg, 3)
    # filtro passa-baixa simples que vai "fechando" (som abafado no fim)
    saida, ultimo = np.zeros_like(r), 0.0
    alfa = np.linspace(0.6, 0.05, len(r))
    for i, x in enumerate(r):
        ultimo += alfa[i] * (x - ultimo)
        saida[i] = ultimo
    return saida * envelope(len(r), 0.002, 0.15) * 2.2


def efeito_powerup():
    partes = []
    for n in [72, 76, 79, 84, 88]:
        s = quadrada(nota(n), 0.07, 0.5)
        partes.append(s * envelope(len(s), 0.002, 0.08))
    return np.concatenate(partes)


def efeito_dano():
    seg = 0.35
    f = np.linspace(300, 90, int(TAXA * seg))
    s = quadrada(f, seg, 0.5) * 0.7 + ruido(seg, 5) * 0.3
    return s * envelope(len(s), 0.002, 0.12)


def efeito_clique():
    s = quadrada(nota(84), 0.05, 0.5)
    return s * envelope(len(s), 0.001, 0.02)


def efeito_gameover():
    partes = []
    for n, d in [(72, 0.22), (69, 0.22), (65, 0.22), (60, 0.6)]:
        s = triangular(nota(n), d) * 0.8 + quadrada(nota(n), d, 0.5) * 0.25
        partes.append(s * envelope(len(s), 0.005, d * 0.6))
    return np.concatenate(partes)


# ---------------- trilha (loop de 8 compassos, 120 bpm) ----------------
def trilha():
    bpm = 120
    colcheia = 60 / bpm / 2          # 0,25 s
    compasso = colcheia * 8
    total = compasso * 8              # 16 s
    n = int(TAXA * total)
    mix = np.zeros(n)

    def tocar(sinal, inicio_seg, vol):
        i = int(inicio_seg * TAXA)
        fim = min(n, i + len(sinal))
        mix[i:fim] += sinal[:fim - i] * vol

    # acordes (raiz do baixo) - Dó, Lá menor, Fá, Sol
    progressao = [48, 45, 41, 43, 48, 45, 41, 43]
    # melodia: uma nota por colcheia (None = pausa)
    melodia = [
        [72, None, 76, 79, 76, None, 74, 72],
        [69, None, 72, 76, 74, None, 72, 69],
        [65, None, 69, 72, 74, 72, 69, 67],
        [67, None, 71, 74, 79, 77, 76, 74],
        [72, 76, 79, 84, 83, 79, 76, 74],
        [72, None, 69, 72, 76, None, 74, 72],
        [69, 72, 77, 76, 74, 72, 71, 69],
        [67, None, 71, None, 74, 76, 74, 71],
    ]
    for c in range(8):
        base = c * compasso
        # baixo triangular (colcheias alternando raiz e oitava)
        for k in range(8):
            raiz = progressao[c] + (12 if k % 2 else 0)
            s = triangular(nota(raiz), colcheia * 0.9)
            tocar(s * envelope(len(s), 0.003, 0.18), base + k * colcheia, 0.55)
        # melodia quadrada
        for k, m in enumerate(melodia[c]):
            if m is None:
                continue
            s = quadrada(nota(m), colcheia * 0.85, 0.25)
            tocar(s * envelope(len(s), 0.003, 0.2), base + k * colcheia, 0.22)
        # chimbal (ruído curto) em toda colcheia e "caixa" nos tempos 2 e 4
        for k in range(8):
            r = ruido(0.03, c * 8 + k)
            tocar(r * envelope(len(r), 0.001, 0.01), base + k * colcheia, 0.12)
            if k in (2, 6):
                r = ruido(0.12, 99 + k)
                tocar(r * envelope(len(r), 0.001, 0.04), base + k * colcheia, 0.3)
    return mix


# ---------------- trilha POP animada (versão final do jogo) ----------------
def serra(freq, seg):
    fase = tempo(seg) * freq
    return 2 * (fase % 1.0) - 1


def passa_baixa(sinal, alfa):
    """Filtro simples: deixa o som mais 'redondo' (alfa pequeno = mais abafado)."""
    saida = np.empty_like(sinal)
    ultimo = 0.0
    for i in range(len(sinal)):
        ultimo += alfa * (sinal[i] - ultimo)
        saida[i] = ultimo
    return saida


def trilha_pop():
    """
    Música pop dançante ORIGINAL composta para o jogo (128 bpm, Ré maior).
    Estrutura: 8 compassos de verso (bumbo, palmas, baixo e arpejo) +
    8 compassos de refrão (entra a melodia principal e os acordes cheios).
    Progressão I - V - vi - IV (Ré, Lá, Si menor, Sol), muito comum no pop.
    """
    bpm = 128
    batida = 60 / bpm
    compasso = batida * 4
    n_comp = 16
    n = int(TAXA * compasso * n_comp)
    extra = int(TAXA * 2)                       # sobra para "caudas" que voltam ao início (loop sem emenda)
    bateria, baixo, acordes, arpejo, melodia = (np.zeros(n + extra) for _ in range(5))

    def tocar(faixa, sinal, inicio, vol):
        i = int(inicio * TAXA)
        faixa[i:i + len(sinal)] += sinal[:len(faixa) - i] * vol

    raizes = [50, 45, 47, 43]                    # Ré, Lá, Si, Sol (graves)
    triades = [[62, 66, 69], [61, 64, 69], [62, 66, 71], [62, 67, 71]]  # D, A, Bm, G

    refrao = [
        [78, None, 81, None, 81, 83, 81, 78],
        [76, None, 76, 78, 76, None, 73, None],
        [74, None, 78, None, 78, 81, 78, 76],
        [74, 76, 78, None, 79, 78, 76, None],
        [78, None, 81, None, 86, None, 85, 83],
        [81, None, 76, None, 81, 83, 85, None],
        [86, 85, 83, 81, 83, None, 78, None],
        [79, 78, 76, 74, 76, None, None, None],
    ]

    bumbo = np.sin(2 * np.pi * np.cumsum(np.linspace(150, 45, int(TAXA * 0.22))) / TAXA)
    bumbo *= envelope(len(bumbo), 0.001, 0.07)
    palma = np.zeros(int(TAXA * 0.12))
    for k, d in enumerate([0, 0.012, 0.024]):  # 3 batidas bem juntinhas = som de palmas
        r = ruido(0.09, 30 + k)
        i = int(TAXA * d)
        palma[i:i + len(r)] += r
    palma = np.diff(palma, prepend=0) * envelope(len(palma), 0.001, 0.05)
    chimbal = np.diff(ruido(0.07, 77), prepend=0) * envelope(int(TAXA * 0.07), 0.001, 0.025)

    for c in range(n_comp):
        base = c * compasso
        k = c % 4
        e_refrao = c >= 8
        for b in range(4):
            t = base + b * batida
            tocar(bateria, bumbo, t, 0.9)
            tocar(bateria, chimbal, t + batida / 2, 0.35 if e_refrao else 0.25)
            if b in (1, 3):
                tocar(bateria, palma, t, 0.55)
        if c == 7:  # virada antes do refrão: palmas acelerando
            for j in range(8):
                tocar(bateria, palma, base + 2 * batida + j * batida / 4, 0.25 + j * 0.04)
        # baixo: colcheias pulando de oitava
        for j in range(8):
            nota_b = raizes[k] + (12 if j % 2 else 0)
            s = passa_baixa(serra(nota(nota_b), batida / 2 * 0.9), 0.12)
            tocar(baixo, s * envelope(len(s), 0.004, 0.2), base + j * batida / 2, 0.55)
        # arpejo em semicolcheias (sobe e desce nas notas do acorde)
        padrao = [0, 1, 2, 1, 0, 2, 1, 2] * 2
        for j, idx in enumerate(padrao):
            nt = triades[k][idx] + 12
            s = quadrada(nota(nt), batida / 4 * 0.8, 0.3)
            tocar(arpejo, s * envelope(len(s), 0.002, 0.05), base + j * batida / 4, 0.12)
        # acordes cheios (3 serras levemente desafinadas por nota) no refrão
        if e_refrao:
            for nt in triades[k]:
                for desafina in (-0.12, 0, 0.12):
                    s = serra(nota(nt + desafina), compasso)
                    tocar(acordes, s * envelope(len(s), 0.02), base, 0.07)
            for j, m in enumerate(refrao[c - 8]):
                if m is None:
                    continue
                dur = batida / 2 * 0.92
                t = tempo(dur)
                vibrato = 1 + 0.006 * np.sin(2 * np.pi * 6 * t) * np.clip(t * 8, 0, 1)
                fase = np.cumsum(nota(m) * vibrato) / TAXA
                s = np.where(fase % 1 < 0.5, 1.0, -1.0) * 0.6 + (2 * (fase % 1) - 1) * 0.4
                tocar(melodia, s * envelope(len(s), 0.004, 0.35), base + j * batida / 2, 0.3)

    acordes = passa_baixa(acordes, 0.08)
    # "pump" do pop: baixo e acordes abaixam um pouco a cada batida do bumbo
    t = np.arange(n + extra) / TAXA
    pump = 1 - 0.55 * np.exp(-(t % batida) / 0.07)
    # eco na melodia (colcheia pontuada)
    atraso = int(TAXA * batida * 0.75)
    eco = melodia.copy()
    eco[atraso:] += melodia[:-atraso] * 0.35
    eco[2 * atraso:] += melodia[:-2 * atraso] * 0.15

    mix = bateria + (baixo + acordes) * pump + arpejo + eco
    final = mix[:n].copy()
    final[:extra] += mix[n:]                     # caudas voltam ao começo: o loop não "estala"
    final = final / np.max(np.abs(final))
    final = np.tanh(final * 2.4) / np.tanh(2.4)   # compressão suave: música mais 'cheia'
    return final * 0.9


if __name__ == "__main__":
    gravar("tiro.wav", efeito_tiro(), 0.35)
    gravar("explosao.wav", efeito_explosao(), 0.7)
    gravar("powerup.wav", efeito_powerup(), 0.4)
    gravar("dano.wav", efeito_dano(), 0.5)
    gravar("clique.wav", efeito_clique(), 0.35)
    gravar("gameover.wav", efeito_gameover(), 0.5)
    gravar("trilha_chiptune.wav", trilha(), 0.55)   # primeira versão (exercícios)
    gravar("trilha.wav", trilha_pop(), 0.8)            # versão final do jogo
