# Aula 9 · Power-Up de disparo duplo (integrado ao jogo final)

O exercício principal da Aula 9 foi feito **direto no jogo final**, para não duplicar código.
Para ver funcionando, abra `../../01_Jogo_Final/index.html` e jogue: o coração-estrela aparece aos 12 s e depois a cada 20 a 26 s.

## Requisitos pedidos pelo professor e onde estão

| # | Requisito | Onde está no código |
|---|---|---|
| 1 | Novo sprite para o Power-Up | `01_Jogo_Final/img/powerup_hd.png` (versão pixel art: `03_Materiais_Graficos/powerup/powerup.png`) |
| 2 | Classe PowerUp | `01_Jogo_Final/js/powerup.js` (função construtora + prototype) |
| 3 | Movimentação do item | `PowerUp.prototype.atualizar`: desce e balança com `Math.sin` |
| 4 | Colisão nave x Power-Up | `PowerUp.prototype.colidiuCom` + `retangulosColisao` (usa o `colisor.js`) |
| 5 | Nave com disparo simples e duplo | `Nave.prototype.atirar` em `nave.js` |
| 6 | Dois projéteis ao mesmo tempo | `new Tiro(..., -18)` e `new Tiro(..., 18)`: o 4º parâmetro desloca o tiro para a esquerda ou a direita (`tiro.js`) |
| 7 | Controle da duração | `DURACAO_DUPLO = 10` e `duploRestante` em `nave.js` (diminui a cada quadro; na pausa, não diminui) |
| 8 | Efeito visual enquanto ativo | `Nave.prototype.desenhar`: anel amarelo e rosa pulsando em volta da nave |
| 9 | Volta ao disparo simples | quando `duploRestante` chega a 0, `atirar()` volta a criar 1 tiro |

**Melhoria proposta por nós** (não é exigência do professor): barra com o tempo restante, "DUPLO 7,3 s", em `painel.js`.

As evidências (antes da coleta, disparo duplo ativo e volta ao simples) estão em `04_Evidencias/jogo_final/05`, `06` e `07`.

Os desafios extras (vida extra, escudo e tiro rápido) são opcionais e não foram implementados.
