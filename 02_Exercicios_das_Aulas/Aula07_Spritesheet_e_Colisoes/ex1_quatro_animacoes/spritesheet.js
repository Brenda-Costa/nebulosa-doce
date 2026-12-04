function Spritesheet(contexto, imagem, linhas, colunas, quadrosPorLinha) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.linhas = linhas;
    this.colunas = colunas;
    this.quadrosPorLinha = quadrosPorLinha;
    this.larguraQuadro = imagem.width / colunas;
    this.alturaQuadro = imagem.height / linhas;
    this.linha = 0;
    this.coluna = 0;
    this.intervalo = 120;
    this.ultimoTempo = 0;
    this.fimDoCiclo = null;
}

Spritesheet.prototype = {
    mudarAnimacao: function (linha, intervalo) {
        if (this.linha === linha) return;
        this.linha = linha;
        this.coluna = 0;
        this.intervalo = intervalo || this.intervalo;
        this.ultimoTempo = Date.now();
    },

    proximoQuadro: function () {
        var agora = Date.now();
        if (this.ultimoTempo === 0) this.ultimoTempo = agora;
        if (agora - this.ultimoTempo < this.intervalo) return;
        this.ultimoTempo = agora;
        if (this.coluna < this.quadrosPorLinha[this.linha] - 1) {
            this.coluna++;
        } else {
            this.coluna = 0;
            if (this.fimDoCiclo) this.fimDoCiclo();
        }
    },

    desenhar: function (x, y, espelhar) {
        var ctx = this.contexto;
        var sx = this.larguraQuadro * this.coluna;
        var sy = this.alturaQuadro * this.linha;
        ctx.save();
        if (espelhar) {
            ctx.translate(x + this.larguraQuadro, y);
            ctx.scale(-1, 1);
            x = 0;
            y = 0;
        }
        ctx.drawImage(this.imagem, sx, sy, this.larguraQuadro, this.alturaQuadro,
                      x, y, this.larguraQuadro, this.alturaQuadro);
        ctx.restore();
    }
};
