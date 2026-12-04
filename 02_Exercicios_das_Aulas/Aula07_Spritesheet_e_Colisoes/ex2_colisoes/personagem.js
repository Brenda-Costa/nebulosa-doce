function Personagem(contexto, teclado, imagem) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.sheet = new Spritesheet(contexto, imagem, 4, 8, [4, 8, 4, 6]);
    this.x = 60;
    this.y = 260;
    this.olhandoEsquerda = false;
    this.vidas = 3;
    this.invencivel = 0;
}

Personagem.prototype = {
    atualizar: function () {
        var t = this.teclado, andando = false;
        if (t.pressionada(SETA_ESQUERDA)) { this.x -= 3; this.olhandoEsquerda = true; andando = true; }
        if (t.pressionada(SETA_DIREITA)) { this.x += 3; this.olhandoEsquerda = false; andando = true; }
        if (t.pressionada(SETA_ACIMA)) { this.y -= 3; andando = true; }
        if (t.pressionada(SETA_ABAIXO)) { this.y += 3; andando = true; }
        var c = this.contexto.canvas;
        this.x = Math.max(0, Math.min(this.x, c.width - 64));
        this.y = Math.max(40, Math.min(this.y, c.height - 64));
        this.sheet.mudarAnimacao(andando ? 1 : 0, andando ? 90 : 180);
        this.sheet.proximoQuadro();
        if (this.invencivel > 0) this.invencivel--;
    },
    desenhar: function () {
        if (this.invencivel > 0 && Math.floor(this.invencivel / 5) % 2 === 0) return;
        this.sheet.desenhar(this.x, this.y, this.olhandoEsquerda);
    },
    hitbox: function () {
        return { x: this.x + 18, y: this.y + 6, largura: 30, altura: 54 };
    }
};
