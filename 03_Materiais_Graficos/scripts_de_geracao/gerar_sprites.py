# -*- coding: utf-8 -*-
"""
Gera todos os sprites em pixel art do projeto "Nebulosa Doce".

Como o LibreSprite não estava instalado no computador, os desenhos foram feitos
por código: cada sprite é desenhado pixel a pixel numa grade pequena (ex.: 32x32)
com formas simples (retângulos, elipses e linhas, sem suavização) e depois é
ampliado 2x com "vizinho mais próximo", para manter o visual de pixel art.

Os arquivos .ase (formato do Aseprite/LibreSprite) são gravados com as camadas
separadas (ex.: corpo, sombra, detalhes, luzes), para poderem ser abertos e
editados no LibreSprite.

Uso: python gerar_sprites.py   (gera tudo dentro de 03_Materiais_Graficos)
"""
import math
import os
import random
import struct
import zlib

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.dirname(AQUI)  # 03_Materiais_Graficos

# ---------------- Paleta "Nebulosa Doce" ----------------
K = (43, 34, 51, 255)        # preto arroxeado #2b2233
W = (255, 255, 255, 255)
PK = (255, 143, 192, 255)    # rosa principal #ff8fc0
PKD = (226, 86, 148, 255)    # rosa escuro
PKL = (255, 205, 226, 255)   # rosa claro
LI = (201, 167, 255, 255)    # lilás #c9a7ff
LID = (140, 100, 214, 255)   # lilás escuro
LIL = (232, 218, 255, 255)   # lilás claro
Y = (255, 228, 120, 255)     # amarelo estrela
YD = (255, 170, 70, 255)     # laranja
CY = (160, 228, 255, 255)    # azul claro (vidro)
CYD = (90, 170, 220, 255)
GR = (128, 116, 150, 255)    # nuvem
GRL = (176, 166, 198, 255)
GRD = (88, 78, 112, 255)
T = (0, 0, 0, 0)


def nova(w, h):
    return Image.new("RGBA", (w, h), T)


def ampliar(img, f=2):
    return img.resize((img.width * f, img.height * f), Image.NEAREST)


def juntar(camadas):
    """Junta várias camadas (de baixo para cima) numa imagem só."""
    base = nova(*camadas[0].size)
    for c in camadas:
        base = Image.alpha_composite(base, c)
    return base


def folha(quadros, colunas=None):
    """Monta uma spritesheet (linha única ou grade) a partir de uma lista de quadros."""
    colunas = colunas or len(quadros)
    w, h = quadros[0].size
    linhas = math.ceil(len(quadros) / colunas)
    s = nova(w * colunas, h * linhas)
    for i, q in enumerate(quadros):
        s.paste(q, ((i % colunas) * w, (i // colunas) * h))
    return s


def salvar(img, *caminho):
    p = os.path.join(SAIDA, *caminho)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    return p


# ---------------- Gravador de arquivo .ase (Aseprite / LibreSprite) ----------------
def _str(s):
    b = s.encode("utf-8")
    return struct.pack("<H", len(b)) + b


def _chunk(tipo, dados):
    return struct.pack("<IH", len(dados) + 6, tipo) + dados


def gravar_ase(caminho, nomes_camadas, quadros_por_camada, duracao_ms=100):
    """
    nomes_camadas: lista de nomes, de baixo para cima.
    quadros_por_camada: lista (uma por camada) de listas de imagens RGBA (uma por quadro).
    """
    w, h = quadros_por_camada[0][0].size
    n_quadros = len(quadros_por_camada[0])
    corpo = b""
    for f in range(n_quadros):
        chunks = []
        if f == 0:
            # paleta (chunk 0x2019) com as cores do projeto
            cores = [K, W, PK, PKD, PKL, LI, LID, LIL, Y, YD, CY, CYD, GR, GRL, GRD]
            pal = struct.pack("<III8x", len(cores), 0, len(cores) - 1)
            for c in cores:
                pal += struct.pack("<HBBBB", 0, *c)
            chunks.append(_chunk(0x2019, pal))
            for nome in nomes_camadas:
                dados = struct.pack("<HHHHHHB3x", 3, 0, 0, 0, 0, 0, 255) + _str(nome)
                chunks.append(_chunk(0x2004, dados))
        for i, quadros in enumerate(quadros_por_camada):
            img = quadros[f].convert("RGBA")
            caixa = img.getbbox()
            if not caixa:
                continue  # camada vazia neste quadro
            recorte = img.crop(caixa)
            dados = struct.pack("<HhhBHh5x", i, caixa[0], caixa[1], 255, 2, 0)
            dados += struct.pack("<HH", recorte.width, recorte.height)
            dados += zlib.compress(recorte.tobytes())
            chunks.append(_chunk(0x2005, dados))
        conteudo = b"".join(chunks)
        cab = struct.pack("<IHHH2xI", 16 + len(conteudo), 0xF1FA,
                          min(len(chunks), 0xFFFF), duracao_ms, len(chunks))
        corpo += cab + conteudo
    cabecalho = struct.pack("<IHHHHHIHIIB3xHBBhhHH84x",
                            128 + len(corpo), 0xA5E0, n_quadros, w, h, 32, 1, 100,
                            0, 0, 0, 0, 1, 1, 0, 0, 16, 16)
    assert len(cabecalho) == 128
    os.makedirs(os.path.dirname(caminho), exist_ok=True)
    with open(caminho, "wb") as arq:
        arq.write(cabecalho + corpo)


def ler_ase(caminho):
    """Lê de volta um .ase gravado acima (usado só para conferir o arquivo)."""
    with open(caminho, "rb") as arq:
        b = arq.read()
    tamanho, magia, n, w, h, prof = struct.unpack_from("<IHHHHH", b, 0)
    assert magia == 0xA5E0 and tamanho == len(b) and prof == 32
    pos, camadas, quadros = 128, [], []
    for _ in range(n):
        tam_q, mq, _old, _dur = struct.unpack_from("<IHHH", b, pos)
        assert mq == 0xF1FA
        n_chunks = struct.unpack_from("<I", b, pos + 12)[0]
        p = pos + 16
        cels = {}
        for _c in range(n_chunks):
            tam_c, tipo = struct.unpack_from("<IH", b, p)
            d = b[p + 6:p + tam_c]
            if tipo == 0x2004:
                ln = struct.unpack_from("<H", d, 16)[0]
                camadas.append(d[18:18 + ln].decode())
            elif tipo == 0x2005:
                cam, x, y, _op, tipo_cel = struct.unpack_from("<HhhBH", d, 0)
                cw, ch = struct.unpack_from("<HH", d, 16)
                px = zlib.decompress(d[20:])
                cels[cam] = (x, y, Image.frombytes("RGBA", (cw, ch), px))
            p += tam_c
        quadros.append(cels)
        pos += tam_q
    return w, h, camadas, quadros


def conferir_ase(caminho, quadros_esperados):
    """Remonta cada quadro do .ase e compara com a imagem esperada."""
    w, h, camadas, quadros = ler_ase(caminho)
    for f, cels in enumerate(quadros):
        img = nova(w, h)
        for i in range(len(camadas)):
            if i in cels:
                x, y, c = cels[i]
                tmp = nova(w, h)
                tmp.paste(c, (x, y))
                img = Image.alpha_composite(img, tmp)
        assert img.tobytes() == quadros_esperados[f].tobytes(), f"quadro {f} diferente em {caminho}"
    return f"{os.path.basename(caminho)}: {len(quadros)} quadros, camadas {camadas} - OK"


# ======================================================================
# 1) NAVE "PIPOCA" (vista de cima) - grade 32x32, 4 quadros, 4 camadas
# ======================================================================
def nave_camadas(f):
    corpo, sombra, detalhes, luzes = nova(32, 32), nova(32, 32), nova(32, 32), nova(32, 32)
    d = ImageDraw.Draw(corpo)
    # asas lilás
    d.polygon([(9, 15), (2, 22), (3, 25), (11, 22)], fill=LI, outline=K)
    d.polygon([(22, 15), (29, 22), (28, 25), (20, 22)], fill=LI, outline=K)
    # corpo redondo rosa
    d.ellipse([7, 6, 24, 25], fill=PK, outline=K)
    # sombra (lado de baixo/direita)
    ds = ImageDraw.Draw(sombra)
    ds.chord([8, 7, 23, 24], 20, 160, fill=PKD)
    ds.ellipse([8, 7, 23, 22], fill=T)  # deixa só a "meia-lua" de sombra
    # detalhes: cabine de vidro, laço preto e propulsor
    dd = ImageDraw.Draw(detalhes)
    dd.ellipse([12, 11, 19, 18], fill=CY, outline=K)
    dd.point([(14, 13), (13, 14)], fill=W)
    dd.polygon([(15, 5), (9, 1), (7, 2), (7, 7), (9, 9)], fill=K)       # laço esquerdo
    dd.polygon([(16, 5), (22, 1), (24, 2), (24, 7), (22, 9)], fill=K)   # laço direito
    dd.rectangle([14, 3, 17, 7], fill=K)                                 # nó do laço
    dd.line([(9, 3), (9, 6)], fill=LID)                                  # dobra do laço
    dd.line([(22, 3), (22, 6)], fill=LID)
    dd.point([(15, 4)], fill=LID)
    dd.rectangle([13, 24, 18, 26], fill=K)             # propulsor
    dd.line([(10, 19), (12, 21)], fill=PKL)            # brilho do corpo
    # luzes: pontas das asas piscando + chama do motor
    dl = ImageDraw.Draw(luzes)
    acesa = f % 2 == 0
    dl.point([(3, 23), (28, 23)], fill=Y if acesa else LID)
    chama = [3, 5, 4, 6][f]
    dl.polygon([(13, 27), (18, 27), (15.5, 27 + chama)], fill=YD)
    dl.polygon([(14, 27), (17, 27), (15.5, 26 + chama)], fill=Y)
    return [corpo, sombra, detalhes, luzes]


def gerar_nave():
    nomes = ["corpo", "sombra", "detalhes", "luzes"]
    camadas_1x = [nave_camadas(f) for f in range(4)]
    quadros_1x = [juntar(c) for c in camadas_1x]
    quadros = [ampliar(q) for q in quadros_1x]
    salvar(folha(quadros), "nave", "nave_frames.png")        # 4 quadros de 64x64
    salvar(folha(quadros_1x), "originais_1x", "nave_frames_32.png")
    salvar(quadros[0], "nave", "nave.png")                    # quadro único (aulas 3, 4 e 8)
    por_camada = [[ampliar(camadas_1x[f][i]) for f in range(4)] for i in range(4)]
    caminho = os.path.join(SAIDA, "nave", "nave_pipoca.ase")
    gravar_ase(caminho, nomes, por_camada, 120)
    print(conferir_ase(caminho, quadros))
    # ícone de vida (nave pequena)
    salvar(quadros_1x[0], "interface", "vida.png")
    return quadros


# ======================================================================
# 2) INIMIGOS: nuvem rabugenta e nuvem de trovão (32x24, 4 quadros)
# ======================================================================
def nuvem(f, cor, cor_clara, cor_escura, raio=False):
    img = nova(32, 24)
    d = ImageDraw.Draw(img)
    s = [0, 1, 0, -1][f]  # "respiração" da nuvem
    partes = [(3, 9 - s, 14, 20), (9, 3, 22, 16 + s), (17, 6 - s, 29, 19), (6, 11, 26, 21 + s)]
    for p in partes:
        d.ellipse(p, fill=K)
    for x0, y0, x1, y1 in partes:
        d.ellipse([x0 + 1, y0 + 1, x1 - 1, y1 - 1], fill=cor)
    d.ellipse([10, 4, 17, 9], fill=cor_clara)
    d.line([(8, 19 + s), (24, 19 + s)], fill=cor_escura)
    # rosto rabugento: sobrancelhas inclinadas e boca torta
    d.line([(10, 10), (13, 12)], fill=K)
    d.line([(21, 10), (18, 12)], fill=K)
    d.rectangle([11, 13, 12, 14], fill=K)
    d.rectangle([19, 13, 20, 14], fill=K)
    d.point([(11, 13), (19, 13)], fill=W)
    boca = [(14, 17), (15, 16), (17, 16), (18, 17)] if f % 2 == 0 else [(14, 16), (18, 17)]
    d.line(boca, fill=K)
    if raio and f in (1, 2):
        d.line([(26, 18), (24, 21), (27, 21), (25, 24)], fill=Y)
    return img


def gerar_inimigos():
    n1 = [nuvem(f, GR, GRL, GRD) for f in range(4)]
    n2 = [nuvem(f, LID, LI, (98, 64, 170, 255), raio=True) for f in range(4)]
    salvar(folha([ampliar(q) for q in n1]), "inimigos", "nuvem.png")
    salvar(folha([ampliar(q) for q in n2]), "inimigos", "nuvem_trovao.png")
    salvar(folha(n1), "originais_1x", "nuvem_32x24.png")
    salvar(folha(n2), "originais_1x", "nuvem_trovao_32x24.png")


# ======================================================================
# 3) LASER (16x32, 4 quadros) - camadas: brilho, nucleo
# ======================================================================
def laser_camadas(f):
    brilho, nucleo = nova(16, 32), nova(16, 32)
    db = ImageDraw.Draw(brilho)
    larg = [4, 5, 6, 5][f]
    db.rounded_rectangle([8 - larg, 6, 7 + larg, 30], radius=larg, fill=(255, 143, 192, 110))
    dn = ImageDraw.Draw(nucleo)
    dn.rounded_rectangle([6, 9, 9, 29], radius=2, fill=PK)
    dn.rectangle([7, 10, 8, 28], fill=W)
    # coraçãozinho na ponta
    dn.polygon([(4, 4), (8, 9), (12, 4), (10, 2), (8, 4), (6, 2)], fill=PKD if f % 2 else PK)
    dn.point([(6, 3)], fill=W)
    return [brilho, nucleo]


def gerar_laser():
    cam = [laser_camadas(f) for f in range(4)]
    quadros = [juntar(c) for c in cam]
    salvar(folha(quadros), "laser", "laser.png")
    caminho = os.path.join(SAIDA, "laser", "laser.ase")
    gravar_ase(caminho, ["brilho", "nucleo"], [[cam[f][i] for f in range(4)] for i in range(2)], 80)
    print(conferir_ase(caminho, quadros))


# ======================================================================
# 4) EXPLOSÃO (32x32, 8 quadros) - camadas: fumaça, partículas, brilho, centro
# ======================================================================
def explosao_camadas(f):
    fumaca, part, brilho, centro = nova(32, 32), nova(32, 32), nova(32, 32), nova(32, 32)
    c = 16
    # centro: cresce até o quadro 3 e depois some
    r = [3, 6, 8, 9, 7, 4, 0, 0][f]
    if r:
        ImageDraw.Draw(centro).ellipse([c - r, c - r, c + r, c + r], fill=W if f < 3 else Y)
    # brilho: anel rosa que se expande
    rb = [5, 8, 11, 13, 14, 15, 0, 0][f]
    if rb:
        db = ImageDraw.Draw(brilho)
        db.ellipse([c - rb, c - rb, c + rb, c + rb], outline=PK if f < 4 else PKL, width=2)
    # partículas: 8 pontos que voam para fora
    dist = [2, 5, 8, 11, 13, 14, 15, 0][f]
    if dist:
        dp = ImageDraw.Draw(part)
        for i in range(8):
            ang = i * math.pi / 4 + 0.3
            x, y = c + math.cos(ang) * dist, c + math.sin(ang) * dist
            cor = [Y, PK, LI, W][i % 4]
            tam = 1 if f < 5 else 0
            dp.rectangle([x - tam, y - tam, x + tam, y + tam], fill=cor)
    # fumaça: nuvens lilás que aparecem no fim e vão clareando
    if f >= 3:
        df = ImageDraw.Draw(fumaca)
        alfa = [0, 0, 0, 200, 180, 140, 90, 45][f]
        rf = [0, 0, 0, 4, 5, 6, 6, 7][f]
        for dx, dy in [(-6, -4), (5, -5), (-4, 6), (6, 5), (0, 0)]:
            df.ellipse([c + dx - rf, c + dy - rf, c + dx + rf, c + dy + rf], fill=(176, 166, 198, alfa))
    return [fumaca, part, brilho, centro]


def gerar_explosao():
    cam = [explosao_camadas(f) for f in range(8)]
    quadros = [juntar(c) for c in cam]
    salvar(folha(quadros), "explosao", "explosao.png")
    salvar(folha([ampliar(q) for q in quadros]), "explosao", "explosao_64.png")
    caminho = os.path.join(SAIDA, "explosao", "explosao.ase")
    nomes = ["fumaca", "particulas", "brilho", "centro"]
    gravar_ase(caminho, nomes, [[cam[f][i] for f in range(8)] for i in range(4)], 70)
    print(conferir_ase(caminho, quadros))


# ======================================================================
# 5) POWER-UP coração-estrela (16x16, 4 quadros)
# ======================================================================
def powerup(f):
    img = nova(16, 16)
    d = ImageDraw.Draw(img)
    c = 7.5
    r_ext = [7, 7.5, 7, 6.5][f]
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5 + f * 0.08
        r = r_ext if i % 2 == 0 else r_ext * 0.48
        pts.append((c + math.cos(ang) * r, c + 0.5 + math.sin(ang) * r))
    d.polygon(pts, fill=Y, outline=YD)
    # coração no meio
    d.polygon([(5, 7), (7.5, 10), (10, 7), (9, 6), (7.5, 7), (6, 6)], fill=PKD)
    brilhos = [(1, 1), (14, 2), (13, 14), (2, 13)]
    d.point([brilhos[f]], fill=W)
    return img


def gerar_powerup():
    q = [powerup(f) for f in range(4)]
    salvar(folha(q), "originais_1x", "powerup_16.png")
    salvar(folha([ampliar(x) for x in q]), "powerup", "powerup.png")


# ======================================================================
# 6) PERSONAGEM "MEL" (vista de lado, 32x32): parado 4, andando 8, pulando 4, atacando 6
# ======================================================================
def mel(corpo_dy=0, pernas=(0, 0), pernas_dy=(0, 0), braco="baixo", olho=True, estica=0,
        flash=0):
    img = nova(32, 32)
    d = ImageDraw.Draw(img)
    y = corpo_dy
    # mochila
    d.rectangle([8, 17 + y, 11, 23 + y], fill=PKD, outline=K)
    # pernas (botas pretas)
    for i, (dx, dy) in enumerate(zip(pernas, pernas_dy)):
        x0 = (13 if i == 0 else 17) + dx
        cor = LID if i == 0 else LI
        d.rectangle([x0, 24 + y + dy - estica, x0 + 2, 28 + y + dy], fill=cor, outline=K)
        d.rectangle([x0 - (0 if i else 0), 28 + y + dy, x0 + 3, 29 + y + dy], fill=K)
    # corpo (macacão lilás com cinto branco)
    d.rounded_rectangle([11, 16 + y - estica, 21, 25 + y], radius=2, fill=LI, outline=K)
    d.line([(12, 21 + y), (20, 21 + y)], fill=W)
    d.point([(18, 19 + y)], fill=PK)  # botão
    # capacete rosa com visor
    d.ellipse([8, 2 + y - estica, 23, 17 + y - estica], fill=PK, outline=K)
    d.rounded_rectangle([15, 7 + y - estica, 22, 13 + y - estica], radius=2, fill=CY, outline=K)
    if olho:
        d.rectangle([18, 9 + y - estica, 19, 11 + y - estica], fill=K)
        d.point([(18, 9 + y - estica)], fill=W)
    else:
        d.line([(17, 10 + y - estica), (20, 10 + y - estica)], fill=K)
    d.point([(16, 8 + y - estica)], fill=W)
    # laço preto no capacete
    by = 2 + y - estica
    d.polygon([(10, by + 1), (7, by - 2), (6, by + 3)], fill=K)
    d.polygon([(11, by + 1), (14, by - 2), (14, by + 3)], fill=K)
    # braço + varinha-estrela
    ombro = (17, 18 + y - estica)
    if braco == "baixo":
        mao = (19, 22 + y)
    elif braco == "cima":
        mao = (21, 12 + y - estica)
    elif braco == "tras":
        mao = (12, 20 + y)
    elif braco == "frente":
        mao = (23, 18 + y)
    else:  # "estendido"
        mao = (25, 17 + y)
    d.line([ombro, mao], fill=K, width=3)
    d.line([ombro, mao], fill=LI, width=1)
    if braco in ("frente", "estendido"):
        ex, ey = mao[0] + 3, mao[1] - 1
        r = 2 + flash
        d.polygon([(ex, ey - r), (ex + r * 0.4, ey - r * 0.3), (ex + r, ey), (ex + r * 0.4, ey + r * 0.3),
                   (ex, ey + r), (ex - r * 0.4, ey + r * 0.3), (ex - r, ey), (ex - r * 0.4, ey - r * 0.3)],
                  fill=Y, outline=YD)
        if flash >= 2:
            d.point([(ex + r + 2, ey - 2), (ex + r + 3, ey + 1), (ex + 1, ey - r - 2)], fill=W)
    else:
        d.point([(mao[0] + 1, mao[1] - 1), (mao[0] + 2, mao[1] - 2)], fill=Y)
    return img


def gerar_personagem():
    parado = [mel(0), mel(0), mel(1), mel(1, olho=False)]
    andando = []
    for i in range(8):
        a = math.sin(i / 8 * 2 * math.pi)
        andando.append(mel(corpo_dy=-1 if i % 4 in (1, 2) else 0,
                           pernas=(round(a * 2), round(-a * 2)),
                           pernas_dy=(0 if a >= 0 else -1, 0 if a < 0 else -1),
                           braco="baixo"))
    pulando = [mel(2, pernas_dy=(-1, -1)),                # agacha
               mel(-2, braco="cima", estica=1),             # impulso
               mel(-4, pernas_dy=(-2, -2), braco="cima"),   # no ar (pernas encolhidas)
               mel(1, pernas_dy=(-1, -1))]                  # pouso
    atacando = [mel(0, braco="tras"), mel(0, braco="tras", pernas=(-1, 1)),
                mel(0, braco="frente", pernas=(-1, 1)), mel(0, braco="estendido", pernas=(-1, 1), flash=1),
                mel(0, braco="estendido", pernas=(-1, 1), flash=2), mel(0, braco="frente")]
    animacoes = [parado, andando, pulando, atacando]
    # spritesheet: 8 colunas x 4 linhas, quadros de 64x64 (grade 32 ampliada 2x)
    s = nova(64 * 8, 64 * 4)
    for lin, quadros in enumerate(animacoes):
        for col, q in enumerate(quadros):
            s.paste(ampliar(q), (col * 64, lin * 64))
    salvar(s, "personagem", "personagem-spritesheet.png")
    salvar(folha([ampliar(q) for q in andando[::2]]), "personagem", "personagem_4frames.png")
    salvar(ampliar(parado[0]), "personagem", "atirador.png")
    # .ase do personagem: uma camada por animação não faz sentido; grava 1 camada com os 22 quadros
    todos = [ampliar(q) for a in animacoes for q in a]
    caminho = os.path.join(SAIDA, "personagem", "personagem_mel.ase")
    gravar_ase(caminho, ["personagem"], [todos], 110)
    print(conferir_ase(caminho, todos))


# ======================================================================
# 7) CARRO (64x32, 8 quadros) - camadas: carro, rodas, detalhes
# ======================================================================
def roda(d, cx, cy, ang):
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=K)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GRL)
    for i in range(4):  # 4 raios: girar 90 graus repete o desenho
        a = ang + i * math.pi / 2
        d.line([(cx, cy), (cx + math.cos(a) * 4, cy + math.sin(a) * 4)], fill=GRD)
    d.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=PK)


def carro_camadas(f):
    carro, rodas, det = nova(64, 32), nova(64, 32), nova(64, 32)
    pulo = 1 if f % 4 in (1, 2) else 0
    d = ImageDraw.Draw(carro)
    d.rounded_rectangle([4, 14 - pulo, 60, 25 - pulo], radius=4, fill=PK, outline=K)   # lataria
    d.polygon([(16, 14 - pulo), (22, 5 - pulo), (42, 5 - pulo), (49, 14 - pulo)], fill=PK, outline=K)  # teto
    dd = ImageDraw.Draw(det)
    dd.polygon([(19, 13 - pulo), (23, 7 - pulo), (31, 7 - pulo), (31, 13 - pulo)], fill=CY, outline=K)
    dd.polygon([(34, 13 - pulo), (34, 7 - pulo), (41, 7 - pulo), (46, 13 - pulo)], fill=CY, outline=K)
    dd.line([(6, 18 - pulo), (58, 18 - pulo)], fill=PKL)
    dd.rectangle([56, 16 - pulo, 59, 18 - pulo], fill=Y)        # farol
    dd.rectangle([4, 16 - pulo, 6, 18 - pulo], fill=PKD)        # lanterna
    dd.polygon([(28, 4 - pulo), (25, 1 - pulo), (25, 6 - pulo)], fill=K)  # laço no teto
    dd.polygon([(29, 4 - pulo), (32, 1 - pulo), (32, 6 - pulo)], fill=K)
    if f % 2 == 0:  # fumacinha do escapamento
        dd.ellipse([0, 20 - f % 4, 3, 23 - f % 4], fill=LIL)
    dr = ImageDraw.Draw(rodas)
    ang = f * (math.pi / 2) / 8   # 8 quadros = 1/4 de volta (os raios se repetem)
    roda(dr, 16, 25, ang)
    roda(dr, 48, 25, ang)
    return [carro, rodas, det]


def gerar_carro():
    cam = [carro_camadas(f) for f in range(8)]
    quadros = [juntar(c) for c in cam]
    salvar(folha(quadros), "carro", "carro_rodas.png")
    salvar(folha([ampliar(q) for q in quadros]), "carro", "carro_rodas_2x.png")
    rodas = [nova(16, 16) for _ in range(8)]
    for f in range(8):
        roda(ImageDraw.Draw(rodas[f]), 8, 8, f * (math.pi / 2) / 8)
    salvar(folha(rodas), "carro", "rodas_frames.png")
    caminho = os.path.join(SAIDA, "carro", "carro_rodas.ase")
    gravar_ase(caminho, ["carro", "rodas", "detalhes"], [[cam[f][i] for f in range(8)] for i in range(3)], 80)
    print(conferir_ase(caminho, quadros))


# ======================================================================
# 8) ASTEROIDE (48x48) para a aula 3
# ======================================================================
def gerar_asteroide():
    rnd = random.Random(7)
    img = nova(24, 24)
    d = ImageDraw.Draw(img)
    pts = []
    for i in range(11):
        a = i / 11 * 2 * math.pi
        r = 10 + rnd.uniform(-2, 1.5)
        pts.append((12 + math.cos(a) * r, 12 + math.sin(a) * r))
    d.polygon(pts, fill=GR, outline=K)
    for x, y, r in [(9, 9, 2), (15, 13, 3), (10, 16, 1)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=GRD, outline=K)
    d.point([(8, 7), (14, 6)], fill=GRL)
    salvar(ampliar(img), "inimigos", "asteroide.png")


# ======================================================================
# 9) CENÁRIOS: 3 camadas de fundo (480x640, emendam na vertical) + cenário da aula 6
# ======================================================================
def gerar_fundos():
    L, A = 480, 640
    rnd = random.Random(42)
    # camada 1: céu escuro com estrelinhas (opaco)
    ceu = Image.new("RGBA", (L, A))
    dc = ImageDraw.Draw(ceu)
    for yy in range(A):
        t = 0.5 - 0.5 * math.cos(yy / A * 2 * math.pi)  # degradê que emenda no topo e no fim
        cor = tuple(int(a + (b - a) * t) for a, b in zip((38, 28, 52), (58, 38, 86))) + (255,)
        dc.line([(0, yy), (L, yy)], fill=cor)
    for _ in range(260):
        x, y = rnd.randrange(L), rnd.randrange(A)
        cor = rnd.choice([W, PKL, LIL, Y])
        if rnd.random() < 0.15:
            dc.rectangle([x, y, x + 1, y + 1], fill=cor)
        else:
            dc.point([(x, y)], fill=cor)
    salvar(ceu, "cenario", "fundo_estrelas.png")

    # camada 2: nebulosa rosa/lilás (transparente, pixelada em blocos de 4)
    neb = nova(L // 4, A // 4)
    dn = ImageDraw.Draw(neb)
    for _ in range(8):
        x, y = rnd.randrange(L // 4), rnd.randrange(A // 4)
        r = rnd.randrange(10, 22)
        cor = rnd.choice([(255, 143, 192), (201, 167, 255), (150, 110, 230)])
        for dy in (-A // 4, 0, A // 4):  # repete em cima e embaixo para emendar
            for k, alfa in [(1.0, 18), (0.75, 22), (0.5, 26)]:
                rr = r * k
                camada = nova(L // 4, A // 4)
                ImageDraw.Draw(camada).ellipse([x - rr * 2.2, y + dy - rr * 0.8, x + rr * 2.2, y + dy + rr * 0.8],
                                               fill=cor + (alfa,))
                neb = Image.alpha_composite(neb, camada)
    salvar(ampliar(neb, 4), "cenario", "fundo_nebulosa.png")

    # camada 3: planetinhas e balas flutuando (transparente, mais rápida)
    doces = nova(L // 2, A // 2)
    dd = ImageDraw.Draw(doces)
    posicoes = [(40, 40), (180, 110), (90, 200), (200, 270), (30, 290)]
    for i, (x, y) in enumerate(posicoes):
        if i % 2 == 0:  # bala embrulhada
            cor = [PK, LI, Y][i % 3]
            dd.polygon([(x - 9, y - 4), (x - 5, y), (x - 9, y + 4)], fill=cor, outline=K)
            dd.polygon([(x + 9, y - 4), (x + 5, y), (x + 9, y + 4)], fill=cor, outline=K)
            dd.ellipse([x - 5, y - 4, x + 5, y + 4], fill=cor, outline=K)
            dd.line([(x - 2, y - 2), (x + 1, y + 2)], fill=W)
        else:  # planetinha com anel
            dd.arc([x - 12, y - 3, x + 12, y + 4], 180, 360, fill=Y)
            dd.ellipse([x - 7, y - 7, x + 7, y + 7], fill=LI if i == 1 else PKL, outline=K)
            dd.arc([x - 12, y - 3, x + 12, y + 4], 0, 180, fill=Y)
            dd.point([(x - 3, y - 3)], fill=W)
    salvar(ampliar(doces), "cenario", "fundo_doces.png")

    # fundo único (aula 8): as três camadas juntas
    tudo = Image.alpha_composite(Image.alpha_composite(ceu, Image.open(os.path.join(SAIDA, "cenario", "fundo_nebulosa.png"))),
                                 Image.open(os.path.join(SAIDA, "cenario", "fundo_doces.png")))
    salvar(tudo, "cenario", "fundo.png")

    # cenário da aula 6 (480x270): chão de bala, morrinhos e céu
    cen = Image.new("RGBA", (240, 135), (58, 38, 86, 255))
    dc = ImageDraw.Draw(cen)
    for yy in range(135):
        t = yy / 135
        dc.line([(0, yy), (240, yy)], fill=(int(58 + 150 * t), int(38 + 80 * t), int(86 + 100 * t), 255))
    for _ in range(40):
        dc.point([(rnd.randrange(240), rnd.randrange(70))], fill=rnd.choice([W, PKL, Y]))
    dc.arc([160, 22, 206, 34], 180, 360, fill=Y)
    dc.ellipse([170, 14, 196, 40], fill=PKL, outline=K)
    dc.arc([160, 22, 206, 34], 0, 180, fill=Y)
    for x, r, cor in [(30, 40, LID), (110, 55, LI), (200, 45, LID)]:
        dc.ellipse([x - r, 100 - r * 0.6, x + r, 100 + r * 0.6], fill=cor, outline=K)
    dc.rectangle([0, 104, 240, 135], fill=PK)
    dc.line([(0, 104), (240, 104)], fill=K)
    for x in range(0, 240, 16):
        dc.rectangle([x, 106, x + 7, 109], fill=PKL)
        dc.rectangle([x + 8, 116, x + 15, 119], fill=PKD)
    salvar(ampliar(cen), "cenario", "cenario.png")


# ======================================================================
# 10) LOGOTIPO "Nebulosa Doce"
# ======================================================================
def gerar_logo():
    fonte = ImageFont.truetype("C:/Windows/Fonts/seguibl.ttf", 22)
    linhas = ["NEBULOSA", "DOCE"]
    img = nova(130, 62)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"  # sem suavização, para ficar com cara de pixel
    for i, txt in enumerate(linhas):
        w = d.textlength(txt, font=fonte)
        x, y = (130 - w) / 2, 4 + i * 27
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                d.text((x + dx, y + dy), txt, font=fonte, fill=K)
        d.text((x, y), txt, font=fonte, fill=PK if i == 0 else LI)
        d.text((x, y - 1), txt, font=fonte, fill=PKL if i == 0 else LIL)
        d.text((x, y), txt, font=fonte, fill=PK if i == 0 else LI)
    # lacinho preto em cima do "O" de DOCE
    d.polygon([(64, 30), (58, 26), (58, 33)], fill=K)
    d.polygon([(66, 30), (72, 26), (72, 33)], fill=K)
    d.point([(59, 28), (71, 28)], fill=PKL)
    salvar(ampliar(img, 3), "interface", "logo.png")


if __name__ == "__main__":
    gerar_nave()
    gerar_inimigos()
    gerar_laser()
    gerar_explosao()
    gerar_powerup()
    gerar_personagem()
    gerar_carro()
    gerar_asteroide()
    gerar_fundos()
    gerar_logo()
    print("Sprites gerados em", SAIDA)
