function PowerUp(contexto, imagem) {
    this.contexto = contexto;
    this.sheet = new Spritesheet(contexto, imagem, 1, 4);
    this.sheet.intervalo = 120;
    this.largura = this.sheet.largura;
    this.altura = this.sheet.altura;
    var largTela = LARGURA_JOGO;
    this.xCentro = 60 + Math.random() * (largTela - 120 - this.largura);
    this.x = this.xCentro;
    this.y = -this.altura;
    this.velocidade = 110;
    this.tempoVivo = 0;
    this.destruido = false;
    this.corHitbox = '#ffe478';
}

PowerUp.prototype = {
    atualizar: function (tempo) {
        this.tempoVivo += tempo;
        this.y += this.velocidade * tempo;
        this.x = this.xCentro + Math.sin(this.tempoVivo * 3) * 30;
        this.sheet.proximoQuadro(tempo);
        if (this.y > ALTURA_JOGO) {
            jogo.excluir(this);
        }
    },

    desenhar: function (ctx) {
        ctx.save();
        ctx.globalAlpha = 0.3 + Math.sin(this.tempoVivo * 8) * 0.15;
        ctx.fillStyle = '#ffe478';
        ctx.beginPath();
        ctx.arc(this.x + this.largura / 2, this.y + this.altura / 2, 22, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
        this.sheet.desenhar(this.x, this.y);
    },

    retangulosColisao: function () {
        return [{ x: this.x + 4, y: this.y + 4, largura: this.largura - 8, altura: this.altura - 8 }];
    },

    colidiuCom: function (outro) {
        if (outro instanceof Nave && !this.destruido && !outro.destruido) {
            this.destruido = true;
            outro.ativarDuplo();
            jogo.excluir(this);
        }
    }
};
