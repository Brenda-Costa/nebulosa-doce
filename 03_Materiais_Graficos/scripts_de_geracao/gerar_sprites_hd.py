# -*- coding: utf-8 -*-
"""
Versão em alta definição (HD) dos sprites do JOGO FINAL "Nebulosa Doce".

Os sprites em pixel art (gerar_sprites.py) continuam sendo usados nos exercícios
da Aula 6. Para o jogo final, pedimos uma imagem mais nítida e com mais detalhes:
aqui cada sprite é desenhado 8 vezes maior (com degradês, brilhos e contornos)
e depois reduzido com filtro de alta qualidade (supersampling), o que deixa as
bordas lisas. As imagens finais têm o DOBRO de pixels do tamanho que ocupam no
jogo (densidade 2), para ficarem nítidas em telas de alta resolução.

Uso: python gerar_sprites_hd.py   (grava em 03_Materiais_Graficos/hd)
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(os.path.dirname(AQUI), "hd")

DENS = 2          # pixels da imagem por pixel do jogo
SS = 4            # supersampling (desenha 4x maior que a imagem final)
F = DENS * SS     # fator total: 1 unidade do jogo = 8 pixels no rascunho

K = (43, 34, 51)
W = (255, 255, 255)
PK = (255, 143, 192)
PKD = (226, 86, 148)
PKL = (255, 214, 233)
LI = (201, 167, 255)
LID = (140, 100, 214)
LIL = (236, 226, 255)
Y = (255, 228, 120)
YD = (255, 165, 60)
CY = (176, 236, 255)
CYD = (80, 160, 220)


def rgba(c, a=255):
    return tuple(c[:3]) + (a,)


class Rascunho:
    """Área de desenho em unidades do jogo (cada unidade = F pixels)."""

    def __init__(self, w, h):
        self.w, self.h = w, h
        self.img = Image.new("RGBA", (w * F, h * F), (0, 0, 0, 0))

    def _p(self, pts):
        return [(x * F, y * F) for x, y in pts]

    def _caixa(self, c):
        return [c[0] * F, c[1] * F, c[2] * F, c[3] * F]

    def mascara(self, forma, *args, **kw):
        m = Image.new("L", self.img.size, 0)
        d = ImageDraw.Draw(m)
        if forma == "elipse":
            d.ellipse(self._caixa(args[0]), fill=255)
        elif forma == "poligono":
            d.polygon(self._p(args[0]), fill=255)
        elif forma == "retangulo":
            d.rounded_rectangle(self._caixa(args[0]), radius=kw.get("raio", 0) * F, fill=255)
        return m

    def pintar(self, mascara, cor_ou_grad, alfa=1.0):
        """Pinta a área da máscara com uma cor ou um degradê (imagem RGBA)."""
        if isinstance(cor_ou_grad, Image.Image):
            camada = cor_ou_grad
        else:
            camada = Image.new("RGBA", self.img.size, rgba(cor_ou_grad))
        m = mascara if alfa == 1.0 else mascara.point(lambda v: int(v * alfa))
        a = np.array(camada.split()[3], dtype=np.float32) * (np.array(m, dtype=np.float32) / 255)
        camada = camada.copy()
        camada.putalpha(Image.fromarray(a.astype(np.uint8)))
        self.img = Image.alpha_composite(self.img, camada)

    def contorno(self, forma, args, cor=K, largura=1.4, **kw):
        """Desenha a forma 'engordada' na cor do contorno (fica atrás do preenchimento)."""
        d = ImageDraw.Draw(self.img)
        lw = largura * F
        if forma == "elipse":
            x0, y0, x1, y1 = self._caixa(args)
            d.ellipse([x0 - lw, y0 - lw, x1 + lw, y1 + lw], fill=rgba(cor))
        elif forma == "poligono":
            d.polygon(self._p(args), fill=rgba(cor), outline=rgba(cor), width=int(lw * 2))
        elif forma == "retangulo":
            x0, y0, x1, y1 = self._caixa(args)
            d.rounded_rectangle([x0 - lw, y0 - lw, x1 + lw, y1 + lw], radius=(kw.get("raio", 0) * F + lw), fill=rgba(cor))

    def grad_vertical(self, c1, c2, y0, y1):
        h = self.img.size[1]
        ys = np.arange(h, dtype=np.float32) / F
        t = np.clip((ys - y0) / max(0.001, (y1 - y0)), 0, 1)[:, None]
        arr = np.zeros((h, self.img.size[0], 4), np.float32)
        for i in range(3):
            arr[:, :, i] = c1[i] + (c2[i] - c1[i]) * t
        arr[:, :, 3] = 255
        return Image.fromarray(arr.astype(np.uint8), "RGBA")

    def grad_radial(self, c_centro, c_borda, cx, cy, raio):
        w, h = self.img.size
        xs = np.arange(w, dtype=np.float32)[None, :] / F
        ys = np.arange(h, dtype=np.float32)[:, None] / F
        t = np.clip(np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / raio, 0, 1)
        arr = np.zeros((h, w, 4), np.float32)
        for i in range(3):
            arr[:, :, i] = c_centro[i] + (c_borda[i] - c_centro[i]) * t
        arr[:, :, 3] = 255
        return Image.fromarray(arr.astype(np.uint8), "RGBA")

    def elipse(self, caixa, cor, alfa=1.0, contorno=None, larg=1.4):
        if contorno:
            self.contorno("elipse", caixa, contorno, larg)
        self.pintar(self.mascara("elipse", caixa), cor, alfa)

    def poligono(self, pts, cor, alfa=1.0, contorno=None, larg=1.4):
        if contorno:
            self.contorno("poligono", pts, contorno, larg)
        self.pintar(self.mascara("poligono", pts), cor, alfa)

    def linha(self, pts, cor, largura=1.0, alfa=255):
        d = ImageDraw.Draw(self.img)
        d.line(self._p(pts), fill=rgba(cor, alfa), width=int(largura * F), joint="curve")
        r = largura * F / 2
        for x, y in self._p([pts[0], pts[-1]]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(cor, alfa))

    def brilho(self, cx, cy, raio, cor, forca=0.8):
        """Luz suave (desfocada) em volta de um ponto."""
        camada = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(camada)
        rr = raio * 0.6
        d.ellipse([(cx - rr) * F, (cy - rr) * F, (cx + rr) * F, (cy + rr) * F], fill=rgba(cor, int(255 * forca)))
        camada = camada.filter(ImageFilter.GaussianBlur(raio * F * 0.25))
        self.img = Image.alpha_composite(self.img, camada)

    def final(self):
        img = self.img.resize((self.w * DENS, self.h * DENS), Image.LANCZOS)
        # suaviza a borda do quadro (brilhos nunca terminam num corte reto)
        w, h = img.size
        xs = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
        ys = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
        fade = np.clip(np.minimum(xs, ys) / 3.0, 0, 1)
        a = np.array(img.split()[3], dtype=np.float32) * fade
        img.putalpha(Image.fromarray(a.astype(np.uint8)))
        return img


def folha(quadros):
    w, h = quadros[0].size
    s = Image.new("RGBA", (w * len(quadros), h), (0, 0, 0, 0))
    for i, q in enumerate(quadros):
        s.paste(q, (i * w, 0))
    return s


def salvar(img, nome):
    os.makedirs(SAIDA, exist_ok=True)
    img.save(os.path.join(SAIDA, nome), optimize=True)
    print(nome, img.size)


def estrela(cx, cy, r_ext, r_int, pontas=5, giro=-math.pi / 2):
    pts = []
    for i in range(pontas * 2):
        a = giro + i * math.pi / pontas
        r = r_ext if i % 2 == 0 else r_int
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return pts


def coracao(cx, cy, s):
    pts = []
    for i in range(40):
        t = i / 40 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 17, cy + y * s / 17))
    return pts


# ---------------- NAVE PIPOCA (64 x 64) ----------------
def nave(f):
    r = Rascunho(64, 64)
    chama = [11, 15, 13, 17][f]
    # brilho e chama do motor (atrás de tudo)
    r.brilho(32, 55 + chama * 0.3, 5 + chama * 0.2, YD, 0.55)
    r.poligono([(25.5, 52), (38.5, 52), (32, 54 + chama)], YD)
    r.poligono([(27.5, 52), (36.5, 52), (32, 53 + chama * 0.75)], Y)
    r.poligono([(29.5, 52), (34.5, 52), (32, 52 + chama * 0.45)], W, 0.9)
    # asas
    for lado in (-1, 1):
        def m(x):
            return 32 + (x - 32) * lado
        asa = [(m(21), 27), (m(1.5), 40), (m(2), 51), (m(9), 53), (m(24), 46)]
        r.contorno("poligono", asa, K, 1.3)
        r.pintar(r.mascara("poligono", asa), r.grad_vertical(LIL, LID, 30, 52))
        r.linha([(m(16), 33), (m(5), 45)], PK, 1.8)
        r.linha([(m(15), 38), (m(7), 47)], PKL, 0.8, 200)
    # corpo redondo
    corpo = (15, 9, 49, 53)
    r.contorno("elipse", corpo, K, 1.5)
    r.pintar(r.mascara("elipse", corpo), r.grad_radial(PKL, PKD, 25, 20, 34))
    # faixa da barriga e parafusos
    r.pintar(r.mascara("elipse", (17, 38, 47, 50)), PKD, 0.35)
    for x, y in [(18, 30), (46, 30), (22, 44), (42, 44)]:
        r.elipse((x - 1, y - 1, x + 1, y + 1), PKD)
        r.elipse((x - 0.5, y - 0.9, x + 0.4, y), PKL)
    # coraçãozinho pintado na lateral
    r.poligono(coracao(19.5, 37, 3.2), W, 0.85)
    # cabine de vidro
    vidro = (22, 18, 42, 36)
    r.contorno("elipse", vidro, K, 1.3)
    r.pintar(r.mascara("elipse", vidro), r.grad_radial(CY, CYD, 28, 22, 16))
    r.elipse((25, 20.5, 31, 25.5), W, 0.85)
    r.elipse((34, 29, 37, 32), W, 0.55)
    # brilho do corpo
    r.pintar(r.mascara("elipse", (17, 13, 27, 21)), W, 0.35)
    # motor
    motor = (25, 50, 39, 55)
    r.contorno("retangulo", motor, K, 1.2, raio=1.5)
    r.pintar(r.mascara("retangulo", motor, raio=1.5), r.grad_vertical((150, 140, 175), (90, 78, 115), 50, 55))
    # laço preto
    for lado in (-1, 1):
        def m(x):
            return 32 + (x - 32) * lado
        laco = [(m(32), 10), (m(25), 3.5), (m(19.5), 4.5), (m(19), 12), (m(24), 15.5)]
        r.contorno("poligono", laco, K, 0.8)
        r.pintar(r.mascara("poligono", laco), r.grad_vertical((92, 74, 112), K, 3, 15))
        r.linha([(m(29), 9.5), (m(22.5), 6.5)], (120, 100, 140), 0.8, 230)
        r.linha([(m(29.5), 11), (m(23), 12.8)], (25, 18, 32), 0.6, 200)
    r.contorno("retangulo", (29, 6.5, 35, 13.5), K, 0.6, raio=2)
    r.pintar(r.mascara("retangulo", (29, 6.5, 35, 13.5), raio=2), r.grad_vertical((110, 90, 130), K, 6, 14))
    # luzes da ponta das asas (piscam)
    acesa = f % 2 == 0
    for x in (4.5, 59.5):
        if acesa:
            r.brilho(x, 49, 4.5, Y, 0.9)
        r.elipse((x - 1.6, 47.4, x + 1.6, 50.6), Y if acesa else LID, contorno=K, larg=0.6)
    return r.final()


# ---------------- NUVENS (64 x 48) ----------------
def nuvem(f, roxa=False):
    r = Rascunho(64, 48)
    s = [0, 0.8, 0, -0.8][f]
    if roxa:
        topo, base, sombra = (214, 190, 255), (128, 88, 205), (92, 60, 160)
    else:
        topo, base, sombra = (205, 198, 222), (122, 110, 148), (88, 78, 112)
    partes = [(5, 17 - s, 27, 39), (15, 5, 42, 31 + s), (33, 11 - s, 59, 37), (10, 21, 54, 44 + s)]
    if roxa and f in (1, 2):  # raio embaixo
        raio = [(31, 37), (27, 43), (32, 42.5), (29, 47)]
        r.brilho(30, 42, 6, Y, 0.6)
        r.linha(raio, K, 3.2)
        r.linha(raio, Y, 1.8)
    for p in partes:
        r.contorno("elipse", p, K, 1.5)
    m = Image.new("L", r.img.size, 0)
    for p in partes:
        m = Image.fromarray(np.maximum(np.array(m), np.array(r.mascara("elipse", p))))
    r.pintar(m, r.grad_vertical(topo, base, 6, 44))
    r.pintar(r.mascara("elipse", (10, 32 + s, 54, 46 + s)), sombra, 0.45)
    r.pintar(r.mascara("elipse", (19, 8, 32, 17)), W, 0.55)
    r.pintar(r.mascara("elipse", (38, 14, 46, 19)), W, 0.35)
    # rosto rabugento
    for lado in (-1, 1):
        cx = 32 + 8 * lado
        r.elipse((cx - 3.2, 21, cx + 3.2, 28), W, contorno=K, larg=0.9)
        olhar = [0, 0.6, 0, -0.6][f]
        r.elipse((cx - 1.6 + olhar, 23.2, cx + 1.6 + olhar, 27.4), K)
        r.elipse((cx - 1.0 + olhar, 23.5, cx + 0.1 + olhar, 24.7), W)
        r.linha([(cx + 5 * lado, 16.5), (cx - 1.5 * lado, 20.8)], K, 2.0)  # sobrancelha brava (ponta de dentro mais baixa)
        r.pintar(r.mascara("elipse", (cx + 3 * lado - 2.5, 28.5, cx + 3 * lado + 2.5, 31)), PK, 0.55)
    if f % 2 == 0:
        r.linha([(27, 33), (29.5, 31.2), (34.5, 31.2), (37, 33)], K, 1.4)
    else:
        boca = (27.5, 30.5, 36.5, 34)
        r.contorno("retangulo", boca, K, 0.9, raio=1.5)
        r.pintar(r.mascara("retangulo", boca, raio=1.5), W)
        r.linha([(30.5, 30.6), (30.5, 34)], K, 0.6)
        r.linha([(33.5, 30.6), (33.5, 34)], K, 0.6)
    return r.final()


# ---------------- LASER (16 x 32) ----------------
def laser(f):
    r = Rascunho(16, 32)
    larg = [4.5, 5.5, 6.5, 5.5][f]
    r.brilho(8, 18, larg, PK, 0.6)
    r.pintar(r.mascara("retangulo", (8 - larg / 2, 8, 8 + larg / 2, 31), raio=larg / 2), PK, 0.75)
    r.pintar(r.mascara("retangulo", (6.3, 9, 9.7, 30), raio=1.7), r.grad_vertical(W, PKL, 9, 30))
    r.contorno("poligono", coracao(8, 6, 5.2), PKD, 0.7)
    r.pintar(r.mascara("poligono", coracao(8, 6, 5.2)), r.grad_vertical(PKL, PK if f % 2 else PKD, 2, 10))
    r.elipse((5.3, 3.4, 7, 5), W, 0.9)
    return r.final()


# ---------------- EXPLOSÃO (64 x 64, 8 quadros) ----------------
def explosao(f):
    r = Rascunho(64, 64)
    c = 32
    if f >= 3:  # fumaça lilás
        alfa = [0, 0, 0, 0.7, 0.6, 0.45, 0.3, 0.14][f]
        rf = [0, 0, 0, 8, 9.5, 11, 12, 13][f]
        for dx, dy in [(-12, -8), (11, -10), (-9, 12), (12, 10), (0, 0)]:
            r.pintar(r.mascara("elipse", (c + dx - rf, c + dy - rf, c + dx + rf, c + dy + rf)), (196, 184, 222), alfa)
    rb = [8, 14, 19, 23, 26, 28, 0, 0][f]
    if rb:  # luz e anel rosa
        r.brilho(c, c, min(rb, 24), PK, 0.7 if f < 4 else 0.35)
        anel = Image.new("L", r.img.size, 0)
        d = ImageDraw.Draw(anel)
        d.ellipse([(c - rb) * F, (c - rb) * F, (c + rb) * F, (c + rb) * F], outline=255, width=int(2.6 * F))
        r.pintar(anel, PKL if f < 4 else PK, 0.95 if f < 5 else 0.5)
    rc = [5, 10, 14, 15, 12, 7, 0, 0][f]
    if rc:  # centro branco-amarelo
        r.pintar(r.mascara("elipse", (c - rc, c - rc, c + rc, c + rc)), r.grad_radial(W, Y if f < 3 else YD, c, c, rc))
    dist = [4, 10, 16, 21, 25, 27, 29, 0][f]
    if dist:  # corações e estrelinhas voando
        for i in range(10):
            a = i * math.pi / 5 + 0.25
            x, y = c + math.cos(a) * dist, c + math.sin(a) * dist
            t = [3.2, 3.2, 3, 2.8, 2.5, 2, 1.4, 0][f]
            if i % 2 == 0:
                r.poligono(coracao(x, y, t), [PK, LI, PKD][i % 3], contorno=K, larg=0.4)
            else:
                r.poligono(estrela(x, y, t, t * 0.45), Y, contorno=YD, larg=0.3)
    return r.final()


# ---------------- POWER-UP coração-estrela (32 x 32) ----------------
def powerup(f):
    r = Rascunho(32, 32)
    esc = [1, 1.06, 1, 0.94][f]
    r.brilho(16, 16, 13, Y, 0.45)
    pts = estrela(16, 16.8, 13.5 * esc, 6.4 * esc, giro=-math.pi / 2 + f * 0.06)
    r.contorno("poligono", pts, (200, 110, 40), 0.9)
    r.pintar(r.mascara("poligono", pts), r.grad_radial((255, 250, 205), YD, 13, 11, 16))
    r.contorno("poligono", coracao(16, 17.2, 5.4 * esc), K, 0.6)
    r.pintar(r.mascara("poligono", coracao(16, 17.2, 5.4 * esc)), r.grad_vertical(PK, PKD, 12, 22))
    r.elipse((12.6, 13.4, 14.8, 15.3), W, 0.9)
    pos = [(4, 5), (27, 6), (27, 26), (5, 26)][f]
    r.poligono(estrela(pos[0], pos[1], 3, 0.8, 4, 0), W)
    return r.final()


# ---------------- LOGOTIPO HD ----------------
def logo():
    L, A = 420, 200
    esc = 4
    img = Image.new("RGBA", (L * esc, A * esc), (0, 0, 0, 0))
    fonte = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 74 * esc)
    for i, (txt, c1, c2) in enumerate([("NEBULOSA", PKL, PKD), ("DOCE", LIL, LID)]):
        camada = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(camada)
        w = d.textlength(txt, font=fonte)
        x, y = (L * esc - w) / 2, (4 + i * 92) * esc
        d.text((x, y + 7 * esc), txt, font=fonte, fill=rgba(K), stroke_width=9 * esc, stroke_fill=rgba(K))
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).text((x, y), txt, font=fonte, fill=255)
        h = img.size[1]
        t = np.clip((np.arange(h) / esc - (14 + i * 92)) / 62, 0, 1)[:, None]
        g = np.zeros((h, img.size[0], 4), np.float32)
        for k in range(3):
            g[:, :, k] = c1[k] + (c2[k] - c1[k]) * t
        g[:, :, 3] = np.array(m)
        camada = Image.alpha_composite(camada, Image.fromarray(g.astype(np.uint8)))
        img = Image.alpha_composite(img, camada)
    img = img.resize((L * 2, A * 2), Image.LANCZOS)
    salvar(img, "logo.png")


# ---------------- FUNDOS HD (480 x 640 no jogo -> 960 x 1280) ----------------
def fundos():
    L, A = 480 * DENS, 640 * DENS
    rnd = random.Random(21)

    def com_emenda(desenhar, nome, desfoque=0):
        """Desenha 3 vezes (em cima, no meio e embaixo) para a imagem emendar ao repetir."""
        img = Image.new("RGBA", (L, A * 3), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        for elem in desenhar:
            for k in range(3):
                elem(d, k * A)
        if desfoque:
            img = img.filter(ImageFilter.GaussianBlur(desfoque))
        salvar(img.crop((0, A, L, 2 * A)), nome)

    # estrelas (camada mais distante)
    elems = []
    for _ in range(320):
        x, y = rnd.uniform(0, L), rnd.uniform(0, A)
        tam = rnd.choice([1.2, 1.6, 2, 2.4, 3.2])
        cor = rnd.choice([W, W, PKL, LIL, Y])
        brilho = rnd.random() < 0.12

        def e(d, dy, x=x, y=y, tam=tam, cor=cor, brilho=brilho):
            d.ellipse([x - tam, y + dy - tam, x + tam, y + dy + tam], fill=rgba(cor, 235))
            if brilho:  # estrela de 4 pontas
                d.line([(x - tam * 4, y + dy), (x + tam * 4, y + dy)], fill=rgba(cor, 170), width=2)
                d.line([(x, y + dy - tam * 4), (x, y + dy + tam * 4)], fill=rgba(cor, 170), width=2)
        elems.append(e)
    com_emenda(elems, "fundo_estrelas.png")

    # nuvens fofas / nebulosa (camada do meio)
    elems = []
    for _ in range(9):
        x, y = rnd.uniform(0, L), rnd.uniform(0, A)
        cor = rnd.choice([W, PKL, LIL])
        bolas = [(x + rnd.uniform(-130, 130), y + rnd.uniform(-35, 35), rnd.uniform(45, 95)) for _ in range(6)]

        def e(d, dy, bolas=bolas, cor=cor):
            for bx, by, br in bolas:
                d.ellipse([bx - br * 1.3, by + dy - br * 0.8, bx + br * 1.3, by + dy + br * 0.8], fill=rgba(cor, 85))
        elems.append(e)
    com_emenda(elems, "fundo_nuvens.png", desfoque=18)

    # arco-íris (aparece nos céus de dia)
    arco = Image.new("RGBA", (L, A), (0, 0, 0, 0))
    cores = [(255, 120, 150), (255, 175, 110), (255, 230, 120), (140, 225, 150), (120, 195, 255), (170, 150, 255), (220, 150, 255)]
    for (cx, cy, raio, faixa) in [(L * 0.15, A * 0.62, 520, 30), (L * 0.95, A * 0.2, 300, 18)]:
        d = ImageDraw.Draw(arco)
        for i, c in enumerate(cores):
            rr = raio - i * faixa
            d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 180, 360, fill=rgba(c, 150), width=faixa + 2)
    arco = arco.filter(ImageFilter.GaussianBlur(3))
    salvar(arco, "fundo_arcoiris.png")

    # doces e planetinhas (camada mais próxima, mais rápida)
    r = Rascunho(480, 640)
    rnd2 = random.Random(5)
    for i in range(7):
        x, y = rnd2.uniform(40, 440), 40 + i * 88 + rnd2.uniform(-15, 15)
        if i % 2 == 0:
            cor = [PK, LI, Y, (150, 220, 255)][i % 4]
            for lado in (-1, 1):
                r.poligono([(x + 6 * lado, y), (x + 14 * lado, y - 6), (x + 14 * lado, y + 6)], cor, contorno=K, larg=0.8)
            r.elipse((x - 8, y - 6, x + 8, y + 6), cor, contorno=K, larg=0.8)
            r.linha([(x - 4, y - 3), (x + 2, y + 4)], W, 1.2, 200)
            r.linha([(x + 1, y - 4), (x + 5, y + 1)], W, 1.2, 120)
        else:
            cor = [PKL, LI, (150, 220, 255)][i % 3]
            anel = [(x - 19 + k * 38 / 30, y + math.sin(k / 30 * math.pi) * -5 + 1) for k in range(31)]
            r.linha(anel, Y, 1.4)
            r.elipse((x - 11, y - 11, x + 11, y + 11), r.grad_radial(W, cor, x - 4, y - 4, 16), contorno=K, larg=0.8)
            frente = [(x - 19 + k * 38 / 30, y + math.sin(k / 30 * math.pi) * 5 + 1) for k in range(31)]
            r.linha(frente, Y, 1.4)
    salvar(r.img.resize((L, A), Image.LANCZOS), "fundo_doces.png")


if __name__ == "__main__":
    salvar(folha([nave(f) for f in range(4)]), "nave_hd.png")
    salvar(folha([nuvem(f) for f in range(4)]), "nuvem_hd.png")
    salvar(folha([nuvem(f, roxa=True) for f in range(4)]), "nuvem_trovao_hd.png")
    salvar(folha([laser(f) for f in range(4)]), "laser_hd.png")
    salvar(folha([explosao(f) for f in range(8)]), "explosao_hd.png")
    salvar(folha([powerup(f) for f in range(4)]), "powerup_hd.png")
    salvar(nave(0).resize((48, 48), Image.LANCZOS), "vida_hd.png")
    logo()
    fundos()
