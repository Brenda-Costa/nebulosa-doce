# -*- coding: utf-8 -*-
"""
Capturas de tela da estrutura de pastas (listagem de diretórios do servidor
local, aberta no Edge) e de trechos dos códigos (abertos num visualizador com
número de linha). Gera 04_Evidencias/estrutura_e_codigo/*.png

Uso: com o servidor local ligado na pasta do projeto (python -m http.server 8790),
     rode: python capturar_estrutura_e_codigo.py
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Navegador  # noqa: E402

BASE = "http://127.0.0.1:8790"
PASTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "estrutura_e_codigo")

PASTAS = [
    ("/", "01_estrutura_raiz.png"),
    ("/01_Jogo_Final/", "02_estrutura_jogo_final.png"),
    ("/01_Jogo_Final/js/", "03_estrutura_jogo_final_js.png"),
    ("/02_Exercicios_das_Aulas/", "04_estrutura_exercicios.png"),
    ("/03_Materiais_Graficos/", "05_estrutura_materiais.png"),
]

CODIGOS = [
    ("/01_Jogo_Final/index.html", 1, 50, "10_codigo_html_index.png"),
    ("/01_Jogo_Final/style.css", 1, 60, "11_codigo_css.png"),
    ("/01_Jogo_Final/js/animacao.js", 37, 94, "12_codigo_js_game_loop.png"),
    ("/01_Jogo_Final/js/colisor.js", 1, 68, "13_codigo_js_colisor_aabb.png"),
    ("/01_Jogo_Final/js/nave.js", 1, 57, "14_codigo_js_nave.png"),
    ("/01_Jogo_Final/js/nave.js", 57, 113, "15_codigo_js_nave_disparo_duplo.png"),
    ("/01_Jogo_Final/js/powerup.js", 1, 50, "16_codigo_js_powerup.png"),
    ("/01_Jogo_Final/js/fundo.js", 1, 49, "17_codigo_js_fundo_parallax.png"),
    ("/01_Jogo_Final/js/spritesheet.js", 1, 42, "18_codigo_js_spritesheet.png"),
    ("/01_Jogo_Final/js/ranking.js", 1, 60, "19_codigo_js_ranking.png"),
    ("/02_Exercicios_das_Aulas/Aula02_Bandeira_do_Brasil/bandeira-brasil.js", 1, 47, "20_codigo_aula02_bandeira.png"),
    ("/02_Exercicios_das_Aulas/Aula08_Fundo_Animado_e_Disparos/fundo.js", 1, 21, "21_codigo_aula08_fundo.png"),
    ("/01_Jogo_Final/js/game.js", 1, 35, "22_codigo_js_tela_inteira.png"),
]


def main():
    os.makedirs(PASTA, exist_ok=True)
    n = Navegador(1000, 900)
    try:
        # as pastas são capturadas no Explorador por capturar_pastas_explorer.ps1
        n.tamanho(1100, 900)
        for arq, de, ate, nome in CODIGOS:
            n.abrir(f"{BASE}/04_Evidencias/scripts_de_teste/ver_codigo.html?arquivo={arq}&de={de}&ate={ate}", 0.3)
            for _ in range(30):
                if n.js("document.body.getAttribute('data-pronto')") == "1":
                    break
                time.sleep(0.1)
            n.print(os.path.join(PASTA, nome), pagina_inteira=True)
            print(nome)
    finally:
        n.fechar()


if __name__ == "__main__":
    main()
