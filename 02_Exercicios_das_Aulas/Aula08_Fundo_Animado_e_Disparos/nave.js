function Nave(contexto, teclado, imagem, imagemTiro, animacao) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.imagem = imagem;
    this.imagemTiro = imagemTiro;
    this.animacao = animacao;
    this.largura = 64;
    this.altura = 64;
    this.x = (contexto.canvas.width - this.largura) / 2;
    this.y = contexto.canvas.height - this.altura - 20;
    this.velocidade = 5;
    this.quadro = 0;
    this.contaQuadros = 0;
}

Nave.prototype = {
    atualizar: function () {
        var t = this.teclado;
        if (t.pressionada(SETA_ESQUERDA)) this.x -= this.velocidade;
        if (t.pressionada(SETA_DIREITA)) this.x += this.velocidade;
        if (t.pressionada(SETA_ACIMA)) this.y -= this.velocidade;
        if (t.pressionada(SETA_ABAIXO)) this.y += this.velocidade;
        var c = this.contexto.canvas;
        this.x = Math.max(0, Math.min(this.x, c.width - this.largura));
        this.y = Math.max(0, Math.min(this.y, c.height - this.altura));

        if (++this.contaQuadros % 6 === 0) this.quadro = (this.quadro + 1) % 4;
    },

    desenhar: function () {
        this.contexto.drawImage(this.imagem, this.quadro * 64, 0, 64, 64, this.x, this.y, 64, 64);
    },

    atirar: function () {
        this.animacao.novoSprite(new Tiro(this.contexto, this, this.imagemTiro, this.animacao));
    }
};
