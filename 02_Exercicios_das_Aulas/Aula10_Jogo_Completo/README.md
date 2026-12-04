# Aula 10 · Interface, regras e jogo completo

Na Aula 10 o professor mostrou o projeto completo "GameDev Space Shooter". A nossa versão é o jogo **Nebulosa Doce**, que está em `../../01_Jogo_Final/`, com identidade visual, personagens e sons próprios.

## Recursos do projeto do professor e como ficaram no nosso jogo

| Recurso do jogo do professor | No Nebulosa Doce | Arquivo |
|---|---|---|
| Canvas 500 x 500 | Canvas que ocupa a tela inteira; a área do jogo se adapta ao formato da tela | `index.html`, `game.js` |
| Tela de carregamento com barra | Sim, conta imagens e sons | `game.js` (`carregarTudo`) |
| Tela inicial e botão Jogar | Sim, com história, instruções e Top 5 | `index.html` |
| Nave nos eixos X e Y | Sim (setas ou W A S D) | `nave.js` |
| Disparo com Espaço | Sim | `nave.js`, `tiro.js` |
| Pausa com Enter | Sim (Enter ou P) | `game.js` |
| Três vidas | Sim | `nave.js`, `painel.js` |
| 10 pontos por inimigo | Nuvem cinza 10 pontos; nuvem roxa (2 tiros) 20 pontos | `inimigo.js` |
| Inimigos em posições aleatórias e velocidades diferentes | Sim | `game.js` (`criarInimigo`) |
| Explosão animada | Sim (8 quadros) | `explosao.js` |
| Fundo com 3 camadas (parallax) | 4 camadas + céu que muda de cor por nível | `fundo.js` |
| Trilha sonora | Música pop original, gerada por código | `audio.js`, `snd/trilha.wav` |
| Game Over e reinício | Sim | `game.js` |
| Ranking dos 5 melhores no localStorage | Sim, nome com até 10 caracteres | `ranking.js` |

## Melhorias propostas por nós (não são exigências do professor)

- O jogo fica mais rápido a cada segundo de sobrevivência, e a cada 20 s sobe um nível, com céu de outra cor (noite, aurora, pôr do sol, céu de algodão, arco-íris...).
- Indicador do tempo restante do Power-Up.
- Botão para ligar e desligar o som (a escolha fica salva).
- O jogo ocupa a tela inteira, no computador e no celular, e tem botão de tela cheia (tecla F). O canvas desenha na resolução real do monitor, para a imagem ficar nítida.
- A tecla H mostra as hitboxes.
