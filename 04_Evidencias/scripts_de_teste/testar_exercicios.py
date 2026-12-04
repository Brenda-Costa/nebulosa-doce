# -*- coding: utf-8 -*-
"""
Abre cada exercício das aulas no Microsoft Edge (sem janela), interage com
teclas de verdade quando o exercício pede, confere se não há erros no console
e salva as capturas em 04_Evidencias/exercicios/.

Uso: com o servidor local ligado na pasta do projeto (python -m http.server 8790),
     rode: python testar_exercicios.py
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Navegador  # noqa: E402

BASE = "http://127.0.0.1:8790/02_Exercicios_das_Aulas/"
PASTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exercicios")
resultados = []


def registrar(item, observado, ok):
    resultados.append({"exercicio": item, "observado": observado, "situacao": "Aprovado" if ok else "Reprovado"})
    print(("OK   " if ok else "FALHA"), item, "->", observado)


def main():
    os.makedirs(PASTA, exist_ok=True)
    n = Navegador(1100, 820)

    def foto(nome, seletor="canvas"):
        n.print(os.path.join(PASTA, nome), seletor=seletor)

    def abrir(caminho, espera=1.2):
        n.abrir(BASE + caminho, espera)

    def segurar(tecla, seg):
        n.tecla(tecla, "keyDown")
        time.sleep(seg)
        n.tecla(tecla, "keyUp")

    try:
        # ---------- Aula 1 ----------
        abrir("Aula01_Primeira_Pagina/index.html")
        foto("aula01_primeira_pagina.png", "body")
        n.clicar("button[type=submit]")
        time.sleep(0.2)
        erros = n.js("[document.getElementById('erroNome').textContent, document.getElementById('erroDificuldade').textContent]")
        foto("aula01_validacao_campos_vazios.png", ".painel")
        n.clicar("#nome")
        n.digitar("Pipoca")
        n.js("document.getElementById('dificuldade').value = 'normal'; true")
        n.clicar("button[type=submit]")
        time.sleep(0.3)
        msg = n.js("document.getElementById('mensagem').textContent")
        foto("aula01_formulario_enviado.png", "body")
        registrar("Aula 1 - página e formulário", f"erros com campos vazios: {erros}; depois: '{msg}'",
                  all(erros) and "Pipoca" in msg)

        # ---------- Aula 2 ----------
        abrir("Aula02_Bandeira_do_Brasil/bandeira-brasil.html")
        foto("aula02_bandeira_do_brasil.png")
        cores = n.js("""(function(){var c=document.getElementById('bandeira').getContext('2d');
            function px(x,y){var d=c.getImageData(x,y,1,1).data;return [d[0],d[1],d[2]];}
            return {canto: px(5,5), losango: px(350,70), circulo: px(300,300), faixa: px(200,250)};})()""")
        registrar("Aula 2 - bandeira (cores conferidas por pixel)", json.dumps(cores),
                  cores["canto"] == [0, 156, 59] and cores["losango"] == [255, 223, 0] and cores["circulo"] == [0, 39, 118])

        # ---------- Aula 3 ----------
        abrir("Aula03_Nave_e_Asteroide/exercicio01.html", 0.5)
        p1 = n.js("[nave.x, asteroide.y]")
        foto("aula03_posicao_1.png")
        time.sleep(1.5)
        p2 = n.js("[nave.x, asteroide.y]")
        foto("aula03_posicao_2.png")
        n.js("nave.x = 575; nave.velocidade = 3; asteroide.y = 350; asteroide.velocidade = 2; true")
        time.sleep(0.3)
        v = n.js("[nave.velocidade, asteroide.velocidade]")
        registrar("Aula 3 - nave e asteroide", f"posições {p1} -> {p2}; perto da borda as velocidades viraram {v}",
                  p1 != p2 and v[0] < 0 and v[1] < 0)

        # ---------- Aula 4 ----------
        abrir("Aula04_Tres_Bolas_e_Imagem/exercicio-canvas.html", 0.5)
        o1 = n.js("objetos.map(function(o){return [Math.round(o.x), Math.round(o.y)];})")
        foto("aula04_momento_1.png")
        time.sleep(1.2)
        o2 = n.js("objetos.map(function(o){return [Math.round(o.x), Math.round(o.y)];})")
        foto("aula04_momento_2.png")
        time.sleep(5)
        dentro = n.js("""objetos.every(function(o){ var w = o.raio ? o.raio : 0;
            var lw = o.imagem ? o.imagem.width : 0, lh = o.imagem ? o.imagem.height : 0;
            return o.x - w >= -6 && o.y - w >= -6 && o.x + (o.raio||lw) <= 646 && o.y + (o.raio||lh) <= 426; })""")
        registrar("Aula 4 - três bolas e nave", f"{len(o1)} objetos; mudaram de posição: {o1 != o2}; continuam dentro do canvas após 6 s: {dentro}",
                  len(o1) == 4 and o1 != o2 and dentro)

        # ---------- Aula 5 ----------
        abrir("Aula05_Teclado_Colisao_Disparos/demo1_personagem_controlavel/animacao-controlada.html", 0.6)
        a = n.js("[heroi.x, heroi.y]")
        segurar("ArrowRight", 0.5)
        segurar("ArrowUp", 0.4)
        b = n.js("[heroi.x, heroi.y]")
        foto("aula05_demo1_personagem_movido.png")
        segurar("ArrowLeft", 3)
        c = n.js("heroi.x")
        registrar("Aula 5 - demo 1 personagem controlável", f"{a} -> {b}; segurando ← até a borda: x = {c}",
                  b[0] > a[0] and b[1] < a[1] and c == 0)

        abrir("Aula05_Teclado_Colisao_Disparos/demo2_colisao_pontuacao/colisao-ponto.html", 0.3)
        n.js("plataforma.x = bola.x - 55; true")
        pontos = 0
        fim = time.time() + 8
        while time.time() < fim and pontos < 2:
            n.js("plataforma.x = Math.max(0, Math.min(bola.x - 55, 530)); true")  # segue a bola (simula o jogador)
            pontos = n.js("pontos")
            time.sleep(0.03)
        foto("aula05_demo2_colisao_pontuacao.png")
        registrar("Aula 5 - demo 2 colisão e pontuação", f"pontos depois das batidas na plataforma: {pontos}", pontos >= 2)

        abrir("Aula05_Teclado_Colisao_Disparos/demo3_heroi_atirador/teclado-atirador.html", 0.5)
        n.apertar(" ")
        time.sleep(0.05)
        dir1 = n.js("[heroi.direcao, animacao.tiros.length, animacao.tiros.length ? animacao.tiros[0].velocidadeX : 0]")
        foto("aula05_demo3_atirando_direita.png")
        segurar("ArrowLeft", 0.1)
        n.js("heroi.x = 400; true")   # volta para o meio, para o tiro não sair da tela na hora
        n.apertar(" ")
        time.sleep(0.05)
        dir2 = n.js("[heroi.direcao, animacao.tiros[animacao.tiros.length-1].velocidadeX]")
        foto("aula05_demo3_atirando_esquerda.png")
        time.sleep(2)
        restantes = n.js("animacao.tiros.length")
        registrar("Aula 5 - demo 3 herói atirador",
                  f"olhando p/ direita: tiro com velocidade {dir1[2]}; virou p/ esquerda: tiro com velocidade {dir2[1]}; tiros após 2 s: {restantes}",
                  dir1[0] == 1 and dir1[2] > 0 and dir2[0] == -1 and dir2[1] < 0 and restantes == 0)

        # ---------- Aula 6 ----------
        for pasta, nome, var in [("ex1_personagem_e_cenario", "aula06_ex1_personagem_cenario", "sheet"),
                                 ("ex2_nave_animada", "aula06_ex2_nave_animada", "sheet"),
                                 ("ex3_carro_rodas", "aula06_ex3_carro_rodas", "sheet")]:
            abrir(f"Aula06_Sprites/{pasta}/index.html", 0.4)
            q1 = n.js(f"{var}.coluna")
            foto(nome + "_a.png")
            time.sleep(0.35)
            q2 = n.js(f"{var}.coluna")
            foto(nome + "_b.png")
            registrar(f"Aula 6 - {pasta}", f"quadro {q1} -> {q2}", q1 != q2)
        abrir("Aula06_Sprites/demo_laser/index.html", 1.4)
        n.js("ultimoTiro = 0; true")   # força um disparo no próximo quadro
        time.sleep(0.12)
        nl = n.js("lasers.length")
        q = n.js("lasers.map(function(l){return l.sheet.coluna;})")
        foto("aula06_demo_laser.png")
        registrar("Aula 6 - demo laser", f"{nl} laser(s) subindo; quadro atual da animação: {q}", nl >= 1)
        abrir("Aula06_Sprites/demo_explosao/index.html", 1.5)
        n.cmd("Input.dispatchMouseEvent", type="mousePressed", x=400, y=300, button="left", clickCount=1)
        n.cmd("Input.dispatchMouseEvent", type="mouseReleased", x=400, y=300, button="left", clickCount=1)
        time.sleep(0.25)
        ne = n.js("explosoes.length")
        foto("aula06_demo_explosao.png")
        registrar("Aula 6 - demo explosão", f"{ne} explosões animando (automáticas + clique)", ne >= 1)

        # ---------- Aula 7 ----------
        abrir("Aula07_Spritesheet_e_Colisoes/ex1_quatro_animacoes/teste-spritesheet.html", 1)
        foto("aula07_ex1_vitrine_e_parado.png")
        estados = {"parado": n.js("mel.sheet.linha")}
        n.tecla("ArrowRight", "keyDown")
        time.sleep(0.3)
        estados["andando"] = n.js("mel.sheet.linha")
        foto("aula07_ex1_andando.png")
        n.tecla("ArrowRight", "keyUp")
        time.sleep(0.2)
        n.apertar("ArrowUp")
        time.sleep(0.06)
        estados["pulando"] = n.js("mel.sheet.linha")
        foto("aula07_ex1_pulando.png")
        time.sleep(0.8)
        n.apertar(" ")
        time.sleep(0.15)
        estados["atacando"] = n.js("mel.sheet.linha")
        time.sleep(0.12)
        foto("aula07_ex1_atacando.png")
        registrar("Aula 7 - 4 animações", f"linha da spritesheet usada em cada estado: {estados}",
                  estados == {"parado": 0, "andando": 1, "pulando": 2, "atacando": 3})

        abrir("Aula07_Spritesheet_e_Colisoes/ex2_colisoes/teste-colisao.html", 0.8)
        n.js("nuvens[0].x = 400; nuvens[0].y = 120; nuvens[0].velocidade = 0; nuvens[1].velocidade = 0; nuvens[1].x = 500; nuvens[1].y = 330; mel.x = 60; mel.y = 120; true")
        time.sleep(0.2)
        foto("aula07_ex2_hitboxes_sem_colisao.png")
        n.js("mel.vidas = 3; true")
        v0 = n.js("mel.vidas")
        n.tecla("ArrowRight", "keyDown")
        for _ in range(100):           # anda até a primeira colisão e para na hora
            if n.js("mel.vidas") < v0:
                break
            time.sleep(0.01)
        n.tecla("ArrowRight", "keyUp")
        foto("aula07_ex2_colisao_detectada.png")
        v1 = n.js("mel.vidas")
        registrar("Aula 7 - colisão AABB", f"vidas {v0} -> {v1} ao encostar na nuvem", v1 == v0 - 1)
        n.js("mel.vidas = 3; mel.x = 100; mel.y = 300; mel.invencivel = 0; estrela.x = 170; estrela.y = 320; true")
        p0 = n.js("pontos")
        segurar("ArrowRight", 0.15)
        p1 = n.js("pontos")
        registrar("Aula 7 - coleta de item", f"pontos {p0} -> {p1}", p1 == p0 + 10)

        # ---------- Aula 8 ----------
        abrir("Aula08_Fundo_Animado_e_Disparos/teste-tiros.html", 0.6)
        f0 = n.js("animacao.sprites[0].posicaoEmenda")
        segurar("ArrowUp", 0.5)
        segurar("ArrowLeft", 0.4)
        n.js("animacao.sprites[1].y = 560; true")
        for _ in range(3):
            n.apertar(" ", 0.02)
            time.sleep(0.03)
        tiros = n.js("animacao.sprites.filter(function(s){return s instanceof Tiro;}).length")
        foto("aula08_fundo_animado_disparos.png")
        f1 = n.js("animacao.sprites[0].posicaoEmenda")
        time.sleep(2)
        tiros2 = n.js("animacao.sprites.filter(function(s){return s instanceof Tiro;}).length")
        registrar("Aula 8 - fundo, nave e disparos",
                  f"emenda do fundo {f0:.0f} -> {f1:.0f}; tiros na tela {tiros}, 2 s depois {tiros2}",
                  f1 != f0 and tiros >= 1 and tiros2 == 0)

        erros = n.erros_console()
        registrar("Console (todos os exercícios)", "nenhum erro" if not erros else "; ".join(erros[:3]), not erros)
    finally:
        n.fechar()
    with open(os.path.join(os.path.dirname(PASTA), "resultados_exercicios.json"), "w", encoding="utf-8") as arq:
        json.dump({"data": time.strftime("%d/%m/%Y %H:%M"), "testes": resultados}, arq, ensure_ascii=False, indent=2)
    print(f"\n{sum(r['situacao'] == 'Aprovado' for r in resultados)}/{len(resultados)} aprovados")


if __name__ == "__main__":
    main()
