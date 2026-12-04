function Spritesheet(contexto, imagem, linhas, colunas) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.linhas = linhas;
    this.colunas = colunas;
    this.intervalo = 100;
    this.linha = 0;
    this.coluna = 0;
    this.ultimoTempo = 0;
    this.larguraQuadro = imagem.width / colunas;
    this.alturaQuadro = imagem.height / linhas;
}

Spritesheet.prototype = {
    proximoQuadro: function () {
        var agora = Date.now();
        if (this.ultimoTempo === 0) this.ultimoTempo = agora;
        if (agora - this.ultimoTempo < this.intervalo) return;
        this.coluna = (this.coluna + 1) % this.colunas;
        this.ultimoTempo = agora;
    },

    desenhar: function (x, y, escala) {
        escala = escala || 1;
        this.contexto.drawImage(
            this.imagem,
            this.larguraQuadro * this.coluna, this.alturaQuadro * this.linha,
            this.larguraQuadro, this.alturaQuadro,
            x, y, this.larguraQuadro * escala, this.alturaQuadro * escala
        );
    }
};
