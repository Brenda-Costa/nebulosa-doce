# -*- coding: utf-8 -*-
"""
Testes do jogo final "Nebulosa Doce", executados no Microsoft Edge (sem janela).

Cada teste aperta teclas/botões de verdade e confere o estado do jogo lendo as
variáveis do JavaScript. Em alguns testes uma nuvem ou um power-up é colocado
numa posição exata pelo script (como faríamos pelo console do navegador), para
o resultado não depender da sorte.

Gera: 04_Evidencias/jogo_final/*.png  e  04_Evidencias/resultados_testes.json
Uso: com um servidor local na pasta do projeto (python -m http.server 8790),
     rode: python testar_jogo_final.py
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cdp import Navegador  # noqa: E402

URL = "http://127.0.0.1:8790/01_Jogo_Final/index.html"
PASTA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "jogo_final")
resultados = []


def registrar(funcionalidade, procedimento, esperado, observado, ok):
    resultados.append({"funcionalidade": funcionalidade, "procedimento": procedimento,
                       "esperado": esperado, "observado": observado,
                       "situacao": "Aprovado" if ok else "Reprovado"})
    print(("OK   " if ok else "FALHA"), funcionalidade, "->", observado)


def foto(n, nome):
    # Nos testes em que a nave fica protegida (invencivel = 999), ela pisca.
    # Antes do print, ajusta o tempo de proteção para a nave estar visível.
    n.js("(function(){ if (typeof jogo !== 'undefined' && jogo.nave && jogo.nave.invencivel > 100) jogo.nave.invencivel = 999.19; return true; })()")
    return n.print(os.path.join(PASTA, nome), seletor="#moldura")


def segurar(n, tecla, segundos):
    n.tecla(tecla, "keyDown")
    time.sleep(segundos)
    n.tecla(tecla, "keyUp")


def contar(n, classe):
    return n.js(f"animacao.sprites.filter(function(s){{return s instanceof {classe};}}).length")


def nuvem_em(n, x, y, tipo="nuvem", vel=0):
    n.js(f"""(function(){{var img = jogo.imagens.{'trovao' if tipo == 'trovao' else 'nuvem'};
        var i = new Inimigo(contexto, img, '{tipo}', {x}, {vel}); i.y = {y}; jogo.adicionarObjeto(i); return true;}})()""")


def limpar_nuvens(n):
    n.js("animacao.sprites.filter(function(s){return s instanceof Inimigo || s instanceof Tiro;}).forEach(function(i){jogo.excluir(i);}); true")
    time.sleep(0.1)


def piloto_automatico(n, segundos, atirar=True):
    """Joga de verdade: lê onde estão as nuvens e move a nave pelas setas até ficar embaixo da mais baixa."""
    fim = time.time() + segundos
    segurando = None
    while time.time() < fim:
        alvo = n.js("""(function(){var ns = animacao.sprites.filter(function(s){return s instanceof Inimigo && s.y > 0;});
            if (!ns.length || jogo.estado !== 'jogando') return null;
            ns.sort(function(a,b){return b.y-a.y;});
            return [ns[0].x + ns[0].largura/2, jogo.nave.x + jogo.nave.largura/2];})()""")
        tecla = None
        if alvo:
            dif = alvo[0] - alvo[1]
            if dif < -12:
                tecla = "ArrowLeft"
            elif dif > 12:
                tecla = "ArrowRight"
        if tecla != segurando:
            if segurando:
                n.tecla(segurando, "keyUp")
            if tecla:
                n.tecla(tecla, "keyDown")
            segurando = tecla
        if atirar and alvo and abs(alvo[0] - alvo[1]) < 30:
            n.apertar(" ", 0.02)
        time.sleep(0.06)
    if segurando:
        n.tecla(segurando, "keyUp")


def main():
    os.makedirs(PASTA, exist_ok=True)
    n = Navegador(1280, 860)
    try:
        # ---------- 1. tela de carregamento (rede lenta simulada para dar tempo do print) ----------
        n.cmd("Network.enable")
        n.cmd("Network.setCacheDisabled", cacheDisabled=True)
        n.cmd("Network.emulateNetworkConditions", offline=False, latency=400,
              downloadThroughput=60 * 1024, uploadThroughput=60 * 1024)
        n.cmd("Page.navigate", url=URL)
        visto = None
        for _ in range(200):
            time.sleep(0.15)
            try:
                pct = n.js("document.getElementById('textoProgresso') ? document.getElementById('textoProgresso').textContent : ''")
            except Exception:
                continue
            if pct and pct not in ("0%", "100%"):
                time.sleep(0.3)
                foto(n, "01_tela_carregamento.png")
                visto = n.js("document.getElementById('textoProgresso').textContent")
                break
        n.cmd("Network.emulateNetworkConditions", offline=False, latency=0, downloadThroughput=-1, uploadThroughput=-1)
        for _ in range(150):
            if n.js("typeof jogo !== 'undefined' && jogo.estado") == "menu":
                break
            time.sleep(0.2)
        registrar("Tela de carregamento",
                  "Abrir o jogo com a rede lenta simulada e observar a barra",
                  "Barra e porcentagem sobem até 100% e o menu aparece",
                  f"Barra registrada em {visto}; depois estado = {n.js('jogo.estado')}",
                  visto is not None and n.js("jogo.estado") == "menu")

        # recarrega normal (sem rede lenta) e limpa o ranking para o teste
        n.js("localStorage.clear(); true")
        n.abrir(URL, 1.5)
        time.sleep(1)
        foto(n, "02_tela_inicial.png")
        visivel = n.js("!document.getElementById('telaInicial').hidden && !!document.getElementById('btnJogar')")
        registrar("Tela inicial", "Esperar o carregamento terminar",
                  "Logotipo, história, botão Jogar, instruções e Top 5 visíveis",
                  "Tela inicial visível com botão Jogar" if visivel else "Tela inicial não apareceu", visivel)

        # ---------- 2. iniciar ----------
        n.clicar("#btnJogar")
        time.sleep(0.4)
        e = n.js("[jogo.estado, jogo.nave.vidas, jogo.pontos, animacao.ligado]")
        registrar("Botão Jogar", "Clicar em Jogar",
                  "Partida começa com 3 vidas e 0 pontos",
                  f"estado={e[0]}, vidas={e[1]}, pontos={e[2]}, loop ligado={e[3]}",
                  e == ["jogando", 3, 0, True])

        # ---------- 3. movimento e limites ----------
        n.js("jogo.tempoInimigo = 999; jogo.tempoPowerUp = 999; jogo.nave.invencivel = 999; true")
        movimentos = {}
        for tecla in ("ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"):
            antes = n.js("[jogo.nave.x, jogo.nave.y]")
            segurar(n, tecla, 0.25)
            depois = n.js("[jogo.nave.x, jogo.nave.y]")
            movimentos[tecla] = [round(depois[0] - antes[0]), round(depois[1] - antes[1])]
        ok = (movimentos["ArrowLeft"][0] < 0 and movimentos["ArrowRight"][0] > 0
              and movimentos["ArrowUp"][1] < 0 and movimentos["ArrowDown"][1] > 0)
        registrar("Movimento nos 4 sentidos", "Segurar cada seta por 0,25 s",
                  "Esquerda/direita mudam o X; cima/baixo mudam o Y",
                  "deslocamentos (x, y): " + ", ".join(f"{k.replace('Arrow', '')} {v}" for k, v in movimentos.items()), ok)

        limites = {}
        for tecla, expr in (("ArrowLeft", "jogo.nave.x"), ("ArrowRight", "jogo.nave.x"),
                            ("ArrowUp", "jogo.nave.y"), ("ArrowDown", "jogo.nave.y")):
            segurar(n, tecla, 4.0)
            limites[tecla] = round(n.js(expr))
        area = n.js("[LARGURA_JOGO, ALTURA_JOGO]")
        ok = limites == {"ArrowLeft": 0, "ArrowRight": area[0] - 64, "ArrowUp": 40, "ArrowDown": area[1] - 64}
        registrar("Limites da tela", "Segurar cada seta por 4 s até a borda",
                  f"Área do jogo nesta tela: {area[0]} x {area[1]}. x entre 0 e {area[0] - 64}; y entre 40 (abaixo do painel) e {area[1] - 64}",
                  f"esquerda x={limites['ArrowLeft']}, direita x={limites['ArrowRight']}, "
                  f"cima y={limites['ArrowUp']}, baixo y={limites['ArrowDown']}", ok)

        # ---------- 4. loop único (velocidade correta) ----------
        n.js("jogo.nave.x = 0; true")
        t0 = time.time()
        n.tecla("ArrowRight", "keyDown")
        x0 = n.js("jogo.nave.x")
        time.sleep(0.5)
        x1 = n.js("jogo.nave.x")
        dt = time.time() - t0
        n.tecla("ArrowRight", "keyUp")
        vel = (x1 - x0) / 0.5
        vel_esperada = n.js("jogo.nave.velocidade")
        registrar("Velocidade da nave (sem loop duplicado)",
                  "Segurar a seta direita por 0,5 s e medir quanto a nave andou",
                  f"Cerca de {vel_esperada:.0f} px/s, a velocidade definida para esta largura de tela (com dois loops seria o dobro)",
                  f"{vel:.0f} px/s", abs(vel - vel_esperada) <= vel_esperada * 0.18)

        # ---------- 5. tiro e remoção dos tiros ----------
        n.js("jogo.nave.x = 208; true")
        antes = contar(n, "Tiro")
        n.apertar(" ")
        time.sleep(0.05)
        depois = contar(n, "Tiro")
        time.sleep(1.6)
        fim = contar(n, "Tiro")
        registrar("Disparo pela barra de espaço", "Apertar Espaço uma vez",
                  "Sai 1 tiro; ao passar do topo da tela ele é removido",
                  f"tiros: antes {antes}, depois {depois}, 1,6 s depois {fim}",
                  depois == antes + 1 and fim == 0)

        segurar(n, " ", 0.6)
        tiros = contar(n, "Tiro")
        registrar("Um tiro por toque", "Segurar Espaço por 0,6 s",
                  "Só 1 tiro (não dispara sem parar)", f"{tiros} tiro(s) criados", tiros == 1)
        time.sleep(1.5)

        # ---------- 6. colisão tiro x nuvem e pontuação ----------
        limpar_nuvens(n)
        n.js("jogo.nave.y = 520; jogo.nave.x = 208; true")
        nuvem_em(n, 208, 200)
        pontos_antes = n.js("jogo.pontos")
        n.apertar(" ")
        time.sleep(0.15)
        n.js("colisor.mostrarHitboxes = true; true")
        foto(n, "03_hitboxes_tiro_chegando.png")
        time.sleep(0.6)
        e = n.js("[jogo.pontos, animacao.sprites.filter(function(s){return s instanceof Inimigo;}).length]")
        registrar("Colisão tiro x nuvem (AABB)", "Colocar uma nuvem cinza acima da nave e atirar",
                  "A nuvem explode e soma 10 pontos", f"pontos {pontos_antes} -> {e[0]}; nuvens na tela: {e[1]}",
                  e[0] == pontos_antes + 10 and e[1] == 0)

        # nuvem de trovão: 2 tiros
        limpar_nuvens(n)
        nuvem_em(n, 208, 400, "trovao")
        # no pico do zigue-zague (seno = 1) a nuvem quase não se move: a mira fica justa
        mirar = ("(function(){var i = animacao.sprites.filter(function(s){return s instanceof Inimigo;})[0];"
                 " if (i) { i.tempoVivo = Math.PI / 2 / 2.5; i.x = i.xInicial + 50; jogo.nave.x = i.x; } return true;})()")
        n.js(mirar)
        n.apertar(" ")
        time.sleep(0.4)
        meio = n.js("[jogo.pontos, animacao.sprites.filter(function(s){return s instanceof Inimigo;}).length]")
        n.js(mirar)
        n.apertar(" ")
        time.sleep(0.7)
        fim = n.js("[jogo.pontos, animacao.sprites.filter(function(s){return s instanceof Inimigo;}).length]")
        registrar("Nuvem de trovão (2 tiros)", "Colocar uma nuvem roxa acima da nave e atirar duas vezes",
                  "Continua no 1º tiro; explode no 2º e soma 20 pontos",
                  f"após 1º tiro: pontos {meio[0]}, nuvens {meio[1]}; após 2º: pontos {fim[0]}, nuvens {fim[1]}",
                  meio[1] == 1 and fim[1] == 0 and fim[0] == meio[0] + 20)

        # explosão aparece e some
        limpar_nuvens(n)
        n.js("jogo.nave.x = 208; true")
        nuvem_em(n, 208, 300)
        n.apertar(" ")
        time.sleep(0.32)
        explosoes = contar(n, "Explosao")
        foto(n, "04_explosao.png")
        time.sleep(0.8)
        explosoes_fim = contar(n, "Explosao")
        registrar("Animação de explosão", "Derrubar uma nuvem e observar",
                  "Explosão de 8 quadros aparece e é removida no fim",
                  f"explosões na tela: {explosoes} logo após o acerto, {explosoes_fim} 0,8 s depois",
                  explosoes >= 1 and explosoes_fim == 0)

        # ---------- 7. colisão nave x nuvem (vidas) ----------
        limpar_nuvens(n)
        n.js("colisor.mostrarHitboxes = false; jogo.nave.x = 208; jogo.nave.y = 520; jogo.nave.invencivel = 0; true")
        nuvem_em(n, 208, 515)
        time.sleep(0.3)
        e = n.js("[jogo.nave.vidas, Math.round(jogo.nave.invencivel*10)/10]")
        nuvem_em(n, 208, 515)
        time.sleep(0.3)
        e2 = n.js("jogo.nave.vidas")
        registrar("Colisão nave x nuvem e vidas", "Colocar uma nuvem em cima da nave; repetir logo em seguida",
                  "Perde 1 vida e fica 2 s piscando sem levar novo dano",
                  f"vidas 3 -> {e[0]}; invencível por {e[1]} s; segunda nuvem logo depois: vidas = {e2}",
                  e[0] == 2 and e2 == 2)
        time.sleep(2.2)

        # ---------- 8. nuvem que sai da tela é removida ----------
        limpar_nuvens(n)
        nuvem_em(n, 10, 630, vel=200)
        time.sleep(0.4)
        restantes = n.js("animacao.sprites.filter(function(s){return s instanceof Inimigo;}).length + '/' + colisor.sprites.filter(function(s){return s instanceof Inimigo;}).length")
        registrar("Remoção de nuvens fora da tela", "Criar nuvem no fim da tela descendo",
                  "Sai da animação e do colisor", f"nuvens (animação/colisor): {restantes}", restantes == "0/0")

        # ---------- 9. parallax ----------
        p0 = n.js("jogo.fundos.map(function(f){return f.posicaoEmenda;})")
        time.sleep(1)
        p1 = n.js("jogo.fundos.map(function(f){return f.posicaoEmenda;})")
        andou = [round((b - a) % 640) for a, b in zip(p0, p1)]
        registrar("Fundo com parallax", "Medir quanto cada camada do fundo andou em 1 s",
                  "4 camadas em velocidades diferentes (estrelas < nuvens < arco-íris < doces)",
                  f"camadas andaram {andou[0]}, {andou[1]}, {andou[2]} e {andou[3]} px",
                  andou[0] < andou[1] < andou[2] < andou[3])

        # ---------- 10. power-up ----------
        limpar_nuvens(n)
        n.js("jogo.nave.x = 208; jogo.nave.y = 520; jogo.nave.invencivel = 999; true")
        n.js("""(function(){var p = new PowerUp(contexto, jogo.imagens.powerup); p.xCentro = 224; p.y = 300;
                 p.velocidade = 0; jogo.adicionarObjeto(p); window._pu = p; return true;})()""")
        time.sleep(0.3)
        foto(n, "05_powerup_antes_da_coleta.png")
        n.js("window._pu.velocidade = 400; true")
        time.sleep(0.8)
        d = n.js("Math.round(jogo.nave.duploRestante*10)/10")
        n.apertar(" ")
        time.sleep(0.12)
        dois = contar(n, "Tiro")
        foto(n, "06_powerup_ativo_disparo_duplo.png")
        registrar("Coleta do power-up", "Deixar o coração-estrela cair sobre a nave",
                  "Disparo duplo ativo com 10 s e indicador na tela", f"tempo restante logo após coletar: {d} s",
                  9.0 <= d <= 10)
        registrar("Disparo duplo", "Apertar Espaço com o power-up ativo",
                  "Saem 2 tiros ao mesmo tempo", f"{dois} tiros na tela", dois == 2)

        # pausa não gasta o tempo do power-up
        time.sleep(1)
        n.apertar("Enter")
        time.sleep(0.2)
        a = n.js("[jogo.estado, jogo.nave.duploRestante, jogo.nave.x]")
        foto(n, "08_tela_pausa.png")
        time.sleep(2)
        b = n.js("[jogo.estado, jogo.nave.duploRestante, jogo.nave.x]")
        registrar("Pausa (Enter)", "Apertar Enter, esperar 2 s",
                  "Tela de pausa; nada se move e o tempo do power-up não diminui",
                  f"estado={a[0]}; tempo do power-up {a[1]:.2f} s -> {b[1]:.2f} s após 2 s",
                  a[0] == "pausado" and b[0] == "pausado" and abs(a[1] - b[1]) < 0.001)
        n.apertar("Enter")
        time.sleep(0.3)
        c = n.js("jogo.estado")
        registrar("Retomar a pausa", "Apertar Enter de novo", "Jogo volta a rodar", f"estado={c}", c == "jogando")

        # espera o fim do power-up (tempo real)
        resto = n.js("jogo.nave.duploRestante")
        time.sleep(resto + 0.4)
        fim = n.js("jogo.nave.duploRestante")
        time.sleep(0.8)
        n.apertar(" ")
        time.sleep(0.12)
        um = contar(n, "Tiro")
        foto(n, "07_retorno_disparo_simples.png")
        registrar("Fim do power-up após 10 s", "Esperar o tempo acabar e atirar",
                  "Volta ao disparo simples (1 tiro) e o indicador some",
                  f"tempo restante = {fim}; tiros após apertar Espaço: {um}", fim == 0 and um == 1)

        # ---------- 11. som ----------
        n.clicar("#btnSom")
        time.sleep(0.2)
        s = n.js("[jogo.audio.mudo, localStorage.getItem('nebulosaDoce_mudo'), jogo.audio.trilha.paused]")
        n.clicar("#btnSom")
        time.sleep(0.3)
        s2 = n.js("[jogo.audio.mudo, jogo.audio.trilha.paused]")
        registrar("Botão de som", "Clicar em Som duas vezes",
                  "Desliga (trilha pausa, preferência salva) e liga de novo",
                  f"1º clique: mudo={s[0]}, salvo='{s[1]}', trilha pausada={s[2]}; 2º clique: mudo={s2[0]}, trilha pausada={s2[1]}",
                  s == [True, "sim", True] and s2 == [False, False])
        trilha = n.js("[jogo.audio.trilha.duration, jogo.audio.trilha.loop]")
        registrar("Trilha sonora", "Verificar a trilha durante a partida", "Trilha carregada e em loop",
                  f"duração {trilha[0]:.1f} s, loop={trilha[1]}", trilha[0] > 15 and trilha[1] is True)

        # ---------- 12. jogo em execução de verdade (piloto pelas setas) ----------
        n.js("jogo.nave.invencivel = 0; jogo.nave.vidas = 9; jogo.tempoInimigo = 0.5; jogo.tempoPowerUp = 25; true")
        piloto_automatico(n, 12)
        e = n.js("[jogo.pontos, jogo.nave.vidas, jogo.nivel]")
        n.js("jogo.nave.vidas = 3; true")
        foto(n, "09_jogo_em_execucao.png")
        registrar("Partida jogada pelas setas e Espaço", "Jogar 12 s movendo a nave até as nuvens e atirando (o piloto automático bate nas nuvens, então a nave começa com vidas extras só neste teste)",
                  "Pontos sobem com os acertos; painel mostra vidas, pontos e nível",
                  f"pontos={e[0]}, vidas={e[1]}, nível={e[2]}", e[0] > 0)

        # velocidade sobe com o tempo vivo (nave protegida para os prints dos céus)
        n.js("jogo.nave.invencivel = 999; true")
        v0 = n.js("[jogo.tempoVivo, jogo.velocidadeJogo]")
        time.sleep(3)
        v1 = n.js("[jogo.tempoVivo, jogo.velocidadeJogo]")
        registrar("Velocidade aumenta com o tempo (melhoria nossa)", "Comparar a velocidade do jogo com 3 s de diferença",
                  "Multiplicador sobe 0,012 por segundo vivo",
                  f"aos {v0[0]:.1f} s: {v0[1]:.3f}x; aos {v1[0]:.1f} s: {v1[1]:.3f}x", v1[1] > v0[1])

        # céu muda a cada nível (o tempo vivo é adiantado pelo console para chegar ao nível 4)
        n.js("jogo.tempoVivo = 61; true")
        time.sleep(2.5)
        c = n.js("[jogo.nivel, jogo.ceu.tema.nome, jogo.ceu.atual.topo.map(Math.round), jogo.ceu.camadas.arcoiris.opacidade]")
        foto(n, "13_ceu_nivel4_arcoiris.png")
        registrar("Céu diferente a cada nível (melhoria nossa)", "Adiantar o tempo vivo para 61 s",
                  "Nível 4, céu 'Céu de Algodão' (azul) com arco-íris aparecendo",
                  f"nível={c[0]}, céu='{c[1]}', cor do topo={c[2]}, arco-íris={c[3]:.2f}",
                  c[0] == 4 and c[1] == "Céu de Algodão" and c[3] > 0.4)
        n.js("jogo.tempoVivo = 81; true")
        time.sleep(3)
        foto(n, "14_ceu_nivel5_arcoiris.png")
        n.js("jogo.tempoVivo = 41; true")
        time.sleep(3)
        foto(n, "15_ceu_nivel3_por_do_sol.png")

        # ---------- 13. game over ----------
        limpar_nuvens(n)
        n.js("jogo.tempoInimigo = 999; jogo.nave.vidas = 1; jogo.nave.invencivel = 0; true")
        nx = n.js("jogo.nave.x")
        ny = n.js("jogo.nave.y")
        nuvem_em(n, nx, ny - 10)
        time.sleep(0.4)
        meio = n.js("jogo.estado")
        time.sleep(1.4)
        e = n.js("[jogo.estado, document.getElementById('telaFim').hidden, animacao.ligado]")
        foto(n, "10_game_over.png")
        registrar("Game Over", "Perder a última vida",
                  "Explosão da nave e depois a tela de fim de jogo; o loop para",
                  f"logo após a batida: {meio}; depois: estado={e[0]}, tela visível={not e[1]}, loop ligado={e[2]}",
                  meio == "terminando" and e[0] == "fim" and e[1] is False and e[2] is False)

        # ---------- 14. ranking ----------
        pontos = n.js("jogo.pontos")
        n.clicar("#nomeJogador")
        n.digitar("<b>Ana</b>")
        n.apertar("Enter")
        time.sleep(0.2)
        n.apertar("Enter")
        time.sleep(0.2)
        r = n.js("JSON.parse(localStorage.getItem('nebulosaDoce_ranking'))")
        foto(n, "11_ranking.png")
        registrar("Ranking: salvar e tratar o nome", "Digitar '<b>Ana</b>' e apertar Enter 2 vezes",
                  "Salva 1 registro só, sem os símbolos < e > (o nome não vira código)",
                  f"registros: {len(r)}; nome salvo: '{r[0]['nome']}'; pontos: {r[0]['pontos']} (partida: {pontos})",
                  len(r) == 1 and r[0]["nome"] == "bAna/b" and r[0]["pontos"] == pontos)
        limpo = n.js("[Ranking.limparNome('   '), Ranking.limparNome('  Maria   Luiza Souza ')]")
        registrar("Nome vazio ou comprido", "Testar a limpeza do nome com '   ' e '  Maria   Luiza Souza '",
                  "Vazio vira 'Jogador'; espaços extras somem; corta em 10 caracteres",
                  f"'{limpo[0]}' e '{limpo[1]}'", limpo == ["Jogador", "Maria Luiz"])

        r5 = n.js("""(function(){[50, 900, 120, 30, 700, 10, 400].forEach(function(p, i){ Ranking.adicionar('Teste' + i, p); });
                 return Ranking.carregar().map(function(r){return r.pontos;});})()""")
        registrar("Ranking: só os 5 melhores", "Adicionar mais 7 pontuações pelo console",
                  "Lista com 5 registros, do maior para o menor", f"pontos guardados: {r5}",
                  len(r5) == 5 and r5 == sorted(r5, reverse=True))
        n.js("localStorage.setItem('nebulosaDoce_ranking', 'texto estragado'); true")
        estragado = n.js("Ranking.carregar().length")
        registrar("Ranking com dado inválido", "Gravar um texto inválido no localStorage e recarregar o ranking",
                  "O jogo não quebra; ranking começa vazio", f"registros lidos: {estragado}", estragado == 0)
        n.js(f"localStorage.setItem('nebulosaDoce_ranking', JSON.stringify({json.dumps(r[:1])})); true")

        # ---------- 15. reiniciar ----------
        n.clicar("#btnJogarNovamente")
        time.sleep(0.4)
        e = n.js("""[jogo.estado, jogo.pontos, jogo.nave.vidas, jogo.nave.duploRestante,
                    animacao.sprites.filter(function(s){return s instanceof Inimigo || s instanceof Tiro || s instanceof PowerUp;}).length,
                    animacao.processamentos.length]""")
        n.tecla("ArrowLeft", "keyDown")
        x0 = n.js("jogo.nave.x")
        time.sleep(0.5)
        x1 = n.js("jogo.nave.x")
        n.tecla("ArrowLeft", "keyUp")
        vel = (x0 - x1) / 0.5
        registrar("Reiniciar a partida", "Clicar em 'Jogar de novo' depois do Game Over",
                  "Pontos 0, 3 vidas, sem power-up, sem objetos da partida anterior e um loop só",
                  f"estado={e[0]}, pontos={e[1]}, vidas={e[2]}, duplo={e[3]}, objetos antigos={e[4]}, "
                  f"processamentos={e[5]}, velocidade={vel:.0f} px/s",
                  e[:5] == ["jogando", 0, 3, 0, 0] and e[5] == 2 and abs(vel - vel_esperada) <= vel_esperada * 0.18)
        n.apertar("p")
        time.sleep(0.2)
        pp = n.js("jogo.estado")
        n.apertar("p")
        registrar("Pausa pela tecla P", "Apertar P duas vezes", "Pausa e retoma", f"após 1º P: {pp}; após 2º: {n.js('jogo.estado')}",
                  pp == "pausado" and n.js("jogo.estado") == "jogando")

        # ---------- nitidez: canvas na resolução real da tela ----------
        res = n.js("[canvas.width, canvas.getBoundingClientRect().width, window.devicePixelRatio]")
        registrar("Renderização nítida (melhoria nossa)", "Comparar os pixels do canvas com o tamanho dele na tela",
                  "Canvas com a mesma quantidade de pixels que ocupa na tela (sem esticar)",
                  f"canvas {res[0]} px de largura; na tela {res[1]:.0f} px x densidade {res[2]}",
                  abs(res[0] - round(res[1] * res[2])) <= 1)

        # ---------- 16. sem erros no console ----------
        erros = n.erros_console()
        registrar("Console do navegador", "Ler os erros/avisos registrados durante todos os testes",
                  "Nenhum erro", "nenhum erro" if not erros else "; ".join(erros[:3]), not erros)

        # ---------- 17. telas menores ----------
        n.tamanho(390, 844)
        n.abrir(URL, 2)
        caixa = n.js("[document.getElementById('moldura').getBoundingClientRect().width, document.getElementById('moldura').getBoundingClientRect().height, LARGURA_JOGO, ALTURA_JOGO]")
        n.print(os.path.join(PASTA, "12_tela_celular.png"))
        registrar("Jogo na tela inteira, também no celular (melhoria nossa)", "Abrir com a tela de 390 x 844 px",
                  "O jogo ocupa a tela toda (390 x 844) e a área do jogo se adapta ao formato",
                  f"jogo ocupa {caixa[0]:.0f} x {caixa[1]:.0f} px; área do jogo {caixa[2]} x {caixa[3]}",
                  round(caixa[0]) == 390 and round(caixa[1]) == 844)
    finally:
        n.fechar()

    with open(os.path.join(os.path.dirname(PASTA), "resultados_testes.json"), "w", encoding="utf-8") as arq:
        json.dump({"data": time.strftime("%d/%m/%Y %H:%M"), "navegador": "Microsoft Edge (headless)",
                   "testes": resultados}, arq, ensure_ascii=False, indent=2)
    aprovados = sum(1 for r in resultados if r["situacao"] == "Aprovado")
    print(f"\n{aprovados}/{len(resultados)} testes aprovados")


if __name__ == "__main__":
    main()
