# Nebulosa Doce

Jogo de nave 2D para navegador, feito com **HTML5, CSS3, JavaScript e Canvas 2D** no projeto de extensão **GameDev Web**, da UNISUAM, com o professor Rodrigo Braga Tere, em 2026.

> Nuvens de tempestade rabugentas invadiram a Nebulosa Doce e querem apagar as estrelas. Pilote a nave **Pipoca**, derrube as nuvens com lasers de coração e pegue o **coração-estrela** para atirar em dobro durante 10 segundos.

## Como jogar

Para jogar no computador, abra `index.html` no navegador (Chrome, Edge ou Firefox). Não precisa instalar nada.

| Tecla | Ação |
|---|---|
| ← ↑ → ↓ (ou W A S D) | mover a nave |
| Espaço | atirar |
| Enter ou P | pausar e continuar |
| H | mostrar e esconder as hitboxes |
| F | tela cheia |

- **Nuvem cinza:** 1 tiro, vale 10 pontos.
- **Nuvem roxa (de trovão):** 2 tiros, vale 20 pontos e desce em zigue-zague.
- **Batida em nuvem:** a nave perde 1 vida (são 3) e fica 2 s piscando, sem levar dano.
- **Coração-estrela:** disparo duplo por 10 s.
- **Nível:** a cada 20 s vivo o nível sobe, o céu muda de cor e tudo fica um pouco mais rápido.
- **Tela inteira:** o jogo ocupa a janela toda e se adapta ao formato da tela (deitado no computador, em pé no celular).
- **Ranking:** no fim da partida, se a pontuação entrar no Top 5, você digita o nome (até 10 letras). O ranking fica salvo no navegador (localStorage).

## Organização

```
01_Jogo_Final/
├── index.html      estrutura, canvas, telas (carregando, inicial, pausa, fim) e scripts
├── style.css       identidade visual, botões e responsividade
├── README.md
├── img/            sprites e fundos (originais, em alta definição)
├── snd/            trilha e efeitos (originais, gerados por código)
└── js/
    ├── game.js         integra tudo: carregamento, estados, níveis, geradores, início e fim
    ├── animacao.js     Game Loop com requestAnimationFrame
    ├── teclado.js      teclas pressionadas e disparos
    ├── colisor.js      hitboxes e colisão AABB
    ├── nave.js         jogador: movimento, limites, tiros, vidas e disparo duplo
    ├── tiro.js         projéteis
    ├── inimigo.js      nuvens (2 tipos)
    ├── fundo.js        céu por nível + camadas com parallax
    ├── spritesheet.js  recorte e animação dos quadros
    ├── explosao.js     explosões
    ├── painel.js       HUD: vidas, pontos, nível e tempo do power-up
    ├── powerup.js      coração-estrela (disparo duplo)
    ├── ranking.js      Top 5 no localStorage
    └── audio.js        trilha, efeitos e botão de som
```

A ordem dos `<script>` no `index.html` importa: as peças vêm primeiro e o `game.js` por último.

## Créditos

Todas as imagens e sons foram criados para este projeto, por scripts em Python que estão em `03_Materiais_Graficos/scripts_de_geracao`. Não há recursos de terceiros. A fonte Fredoka vem do Google Fonts (licença SIL Open Font License).
