function Tiro(contexto, x, y, velocidadeX) {
    this.contexto = contexto;
    this.x = x;
    this.y = y;
    this.raio = 5;
    this.velocidadeX = velocidadeX;
}

Tiro.prototype = {
    atualizar: function () {
        this.x += this.velocidadeX;
    },
    foraDaTela: function () {
        return this.x < -10 || this.x > this.contexto.canvas.width + 10;
    },
    desenhar: function () {
        var ctx = this.contexto;
        ctx.fillStyle = '#ffe478';
        ctx.beginPath();
        ctx.arc(this.x, this.y, this.raio, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(this.x - 1, this.y - 1, 2, 2);
    }
};
