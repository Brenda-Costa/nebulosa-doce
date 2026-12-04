function Heroi(contexto, teclado, imagem) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.imagem = imagem;
    this.x = 288;
    this.y = 168;
    this.velocidade = 4;
}

Heroi.prototype = {
    atualizar: function () {
        var t = this.teclado;
        if (t.pressionada(SETA_ESQUERDA) || t.pressionada(65)) this.x -= this.velocidade;
        if (t.pressionada(SETA_DIREITA) || t.pressionada(68)) this.x += this.velocidade;
        if (t.pressionada(SETA_ACIMA) || t.pressionada(87)) this.y -= this.velocidade;
        if (t.pressionada(SETA_ABAIXO) || t.pressionada(83)) this.y += this.velocidade;

        var canvas = this.contexto.canvas;
        if (this.x < 0) this.x = 0;
        if (this.y < 0) this.y = 0;
        if (this.x > canvas.width - this.imagem.width) this.x = canvas.width - this.imagem.width;
        if (this.y > canvas.height - this.imagem.height) this.y = canvas.height - this.imagem.height;
    },

    desenhar: function () {
        this.contexto.drawImage(this.imagem, this.x, this.y);
    }
};
