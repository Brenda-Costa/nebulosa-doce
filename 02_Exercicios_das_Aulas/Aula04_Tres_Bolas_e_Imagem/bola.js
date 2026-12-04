function Bola(contexto, x, y, raio, cor, velocidadeX, velocidadeY) {
    this.contexto = contexto;
    this.x = x;
    this.y = y;
    this.raio = raio;
    this.cor = cor;
    this.velocidadeX = velocidadeX;
    this.velocidadeY = velocidadeY;
}

Bola.prototype = {
    atualizar: function () {
        var canvas = this.contexto.canvas;

        if (this.x - this.raio <= 0 || this.x + this.raio >= canvas.width) {
            this.velocidadeX = -this.velocidadeX;
        }
        if (this.y - this.raio <= 0 || this.y + this.raio >= canvas.height) {
            this.velocidadeY = -this.velocidadeY;
        }
        this.x += this.velocidadeX;
        this.y += this.velocidadeY;
    },

    desenhar: function () {
        var ctx = this.contexto;
        ctx.save();
        ctx.fillStyle = this.cor;
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.raio, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    }
};

function NaveImagem(contexto, imagem, x, y, velocidadeX, velocidadeY) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.x = x;
    this.y = y;
    this.velocidadeX = velocidadeX;
    this.velocidadeY = velocidadeY;
}

NaveImagem.prototype = {
    atualizar: function () {
        var canvas = this.contexto.canvas;

        if (this.x <= 0 || this.x + this.imagem.width >= canvas.width) {
            this.velocidadeX = -this.velocidadeX;
        }
        if (this.y <= 0 || this.y + this.imagem.height >= canvas.height) {
            this.velocidadeY = -this.velocidadeY;
        }
        this.x += this.velocidadeX;
        this.y += this.velocidadeY;
    },

    desenhar: function () {
        this.contexto.drawImage(this.imagem, this.x, this.y);
    }
};
