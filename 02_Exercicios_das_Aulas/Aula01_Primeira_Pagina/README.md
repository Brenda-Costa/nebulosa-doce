# Aula 1 · Primeira página do projeto

Primeira página do jogo **Nebulosa Doce**. Ela tem título (logotipo), área de exibição do jogo (Canvas), estilização, formulário de identificação do jogador (nome e dificuldade) e botão para iniciar.

## Como abrir

Dê dois cliques em `index.html` ou abra o arquivo no navegador.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `index.html` | Estrutura da página: cabeçalho, canvas e formulário |
| `style.css` | Cores, fontes, box model, layout flex e responsividade (`@media`) |
| `script.js` | Validação do formulário, eventos, mudança do DOM e desenho no Canvas |
| `img/` | Logotipo e nave (pixel art original) |
| `snd/` | Som de clique (gerado por código) |

## O que testar

1. Clicar em **Iniciar** com tudo vazio: aparecem as mensagens de erro embaixo dos campos, sem `alert`.
2. Preencher o nome, escolher a dificuldade e clicar em **Iniciar**: a mensagem aparece e o Canvas mostra "Boa sorte, nome!".
