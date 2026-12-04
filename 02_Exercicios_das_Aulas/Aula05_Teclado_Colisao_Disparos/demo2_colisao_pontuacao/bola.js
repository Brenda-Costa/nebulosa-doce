function Bola(contexto, x, y, raio) {
    this.contexto = contexto;
    this.x = x;
    this.y = y;
    this.raio = raio;
    this.velocidadeX = 3;
    this.velocidadeY = 4;
}

Bola.prototype = {
    atualizar: function () {
        var canvas = this.contexto.canvas;
        this.x += this.velocidadeX;
        this.y += this.velocidadeY;
        if (this.x - this.raio < 0 || this.x + this.raio > canvas.width) this.velocidadeX = -this.velocidadeX;
        if (this.y - this.raio < 0) this.velocidadeY = -this.velocidadeY;
    },
    desenhar: function () {
        var ctx = this.contexto;
        ctx.fillStyle = '#ff8fc0';
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.raio, 0, Math.PI * 2);
        ctx.fill();
    }
};

function Plataforma(contexto, teclado) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.largura = 110;
    this.altura = 16;
    this.x = (contexto.canvas.width - this.largura) / 2;
    this.y = contexto.canvas.height - 40;
    this.velocidade = 7;
}

Plataforma.prototype = {
    atualizar: function () {
        if (this.teclado.pressionada(SETA_ESQUERDA)) this.x -= this.velocidade;
        if (this.teclado.pressionada(SETA_DIREITA)) this.x += this.velocidade;
        this.x = Math.max(0, Math.min(this.x, this.contexto.canvas.width - this.largura));
    },
    desenhar: function () {
        this.contexto.fillStyle = '#c9a7ff';
        this.contexto.fillRect(this.x, this.y, this.largura, this.altura);
    }
};
