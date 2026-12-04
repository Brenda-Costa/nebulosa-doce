var DIRECAO_ESQUERDA = -1;
var DIRECAO_DIREITA = 1;

function Heroi(contexto, teclado, imagem, animacao) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.imagem = imagem;
    this.animacao = animacao;
    this.x = 280;
    this.y = 200;
    this.velocidade = 4;
    this.direcao = DIRECAO_DIREITA;
}

Heroi.prototype = {
    atualizar: function () {
        if (this.teclado.pressionada(SETA_ESQUERDA)) {
            this.direcao = DIRECAO_ESQUERDA;
            this.x -= this.velocidade;
        } else if (this.teclado.pressionada(SETA_DIREITA)) {
            this.direcao = DIRECAO_DIREITA;
            this.x += this.velocidade;
        }
        var limite = this.contexto.canvas.width - this.imagem.width;
        this.x = Math.max(0, Math.min(this.x, limite));
    },

    desenhar: function () {
        var ctx = this.contexto;
        if (this.direcao === DIRECAO_DIREITA) {
            ctx.drawImage(this.imagem, this.x, this.y);
        } else {
            ctx.save();
            ctx.translate(this.x + this.imagem.width, this.y);
            ctx.scale(-1, 1);
            ctx.drawImage(this.imagem, 0, 0);
            ctx.restore();
        }
    },

    atirar: function () {
        var xTiro = this.direcao === DIRECAO_DIREITA ? this.x + this.imagem.width - 4 : this.x + 4;
        var tiro = new Tiro(this.contexto, xTiro, this.y + 36, this.direcao * 9);
        this.animacao.tiros.push(tiro);
    }
};
