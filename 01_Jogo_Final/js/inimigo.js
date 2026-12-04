function Inimigo(contexto, imagem, tipo, x, velocidade) {
    this.contexto = contexto;
    this.sheet = new Spritesheet(contexto, imagem, 1, 4);
    this.sheet.intervalo = 150;
    this.largura = this.sheet.largura;
    this.altura = this.sheet.altura;
    this.tipo = tipo;
    this.x = x;
    this.xInicial = x;
    this.y = -this.altura;
    this.velocidade = velocidade;
    this.vida = tipo === 'trovao' ? 2 : 1;
    this.pontos = tipo === 'trovao' ? 20 : 10;
    this.tempoVivo = Math.random() * 6;
    this.piscar = 0;
    this.destruido = false;
    this.corHitbox = '#ff4d6d';
}

Inimigo.prototype = {
    atualizar: function (tempo) {
        this.tempoVivo += tempo;
        this.y += this.velocidade * tempo;

        if (this.tipo === 'trovao') {
            var largTela = LARGURA_JOGO;
            this.x = this.xInicial + Math.sin(this.tempoVivo * 2.5) * 50;
            this.x = Math.max(0, Math.min(this.x, largTela - this.largura));
        }

        this.sheet.proximoQuadro(tempo);
        if (this.piscar > 0) this.piscar -= tempo;

        if (this.y > ALTURA_JOGO) {
            jogo.excluir(this);
        }
    },

    desenhar: function (ctx) {
        if (this.piscar > 0) ctx.globalAlpha = 0.5;
        this.sheet.desenhar(this.x, this.y);
        ctx.globalAlpha = 1;
    },

    retangulosColisao: function () {
        return [{ x: this.x + 8, y: this.y + 8, largura: this.largura - 16, altura: this.altura - 14 }];
    },

    colidiuCom: function (outro) {
        if (outro instanceof Tiro && !outro.destruido && !this.destruido) {
            outro.destruido = true;
            jogo.excluir(outro);
            this.vida--;
            if (this.vida <= 0) {
                this.destruir(true);
            } else {
                this.piscar = 0.15;
            }
        }
    },

    destruir: function (darPontos) {
        if (this.destruido) return;
        this.destruido = true;
        jogo.excluir(this);
        jogo.criarExplosao(this.x + this.largura / 2, this.y + this.altura / 2);
        if (darPontos) jogo.adicionarPontos(this.pontos);
    }
};
