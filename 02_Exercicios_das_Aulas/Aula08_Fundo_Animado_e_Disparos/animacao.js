function Animacao(contexto) {
    this.contexto = contexto;
    this.sprites = [];
    this.spritesExcluir = [];
    this.ligado = false;
}

Animacao.prototype = {
    novoSprite: function (sprite) { this.sprites.push(sprite); },
    excluirSprite: function (sprite) { this.spritesExcluir.push(sprite); },

    ligar: function () {
        if (this.ligado) return;
        this.ligado = true;
        this.proximoFrame();
    },

    proximoFrame: function () {
        if (!this.ligado) return;
        var i;
        for (i = 0; i < this.sprites.length; i++) this.sprites[i].atualizar();
        for (i = 0; i < this.sprites.length; i++) this.sprites[i].desenhar();

        for (i = 0; i < this.spritesExcluir.length; i++) {
            var pos = this.sprites.indexOf(this.spritesExcluir[i]);
            if (pos >= 0) this.sprites.splice(pos, 1);
        }
        this.spritesExcluir = [];

        var tiros = this.sprites.filter(function (s) { return s instanceof Tiro; }).length;
        this.contexto.fillStyle = '#ffffff';
        this.contexto.font = '14px monospace';
        this.contexto.fillText('tiros na tela: ' + tiros, 10, 20);

        var animacao = this;
        requestAnimationFrame(function () { animacao.proximoFrame(); });
    }
};
