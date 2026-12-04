var DENSIDADE = 2;

function Spritesheet(contexto, imagem, linhas, colunas) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.linhas = linhas;
    this.colunas = colunas;
    this.intervalo = 100;
    this.linha = 0;
    this.coluna = 0;
    this.tempoAcumulado = 0;
    this.fimDoCiclo = null;

    this.largura = imagem.width / colunas / DENSIDADE;
    this.altura = imagem.height / linhas / DENSIDADE;
}

Spritesheet.prototype = {
    proximoQuadro: function (tempo) {
        this.tempoAcumulado += tempo * 1000;
        if (this.tempoAcumulado < this.intervalo) return;
        this.tempoAcumulado = 0;

        if (this.coluna < this.colunas - 1) {
            this.coluna++;
        } else {
            this.coluna = 0;
            if (this.fimDoCiclo) this.fimDoCiclo();
        }
    },

    desenhar: function (x, y) {
        var largura = this.imagem.width / this.colunas;
        var altura = this.imagem.height / this.linhas;

        this.contexto.drawImage(
            this.imagem,
            largura * this.coluna, altura * this.linha, largura, altura,
            x, y, this.largura, this.altura
        );
    }
};
