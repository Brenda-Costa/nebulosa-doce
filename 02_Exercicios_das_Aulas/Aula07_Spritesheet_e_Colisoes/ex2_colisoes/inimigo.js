function Inimigo(contexto, imagem, x, y, velocidade) {
    this.contexto = contexto;
    this.sheet = new Spritesheet(contexto, imagem, 1, 4, [4]);
    this.sheet.intervalo = 150;
    this.x = x;
    this.y = y;
    this.velocidade = velocidade;
}

Inimigo.prototype = {
    atualizar: function () {
        this.x += this.velocidade;
        if (this.x < 0 || this.x > this.contexto.canvas.width - 64) this.velocidade = -this.velocidade;
        this.sheet.proximoQuadro();
    },
    desenhar: function () {
        this.sheet.desenhar(this.x, this.y);
    },

    hitbox: function () {
        return { x: this.x + 8, y: this.y + 8, largura: 48, altura: 34 };
    }
};
