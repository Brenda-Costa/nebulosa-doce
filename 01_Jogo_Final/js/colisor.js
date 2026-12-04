function Colisor() {
    this.sprites = [];
    this.mostrarHitboxes = false;
}

Colisor.prototype = {
    novoSprite: function (sprite) {
        this.sprites.push(sprite);
    },

    excluirSprite: function (sprite) {
        var i = this.sprites.indexOf(sprite);
        if (i >= 0) this.sprites.splice(i, 1);
    },

    limpar: function () {
        this.sprites = [];
    },

    processar: function () {
        var lista = this.sprites.slice();
        for (var i = 0; i < lista.length; i++) {
            for (var j = i + 1; j < lista.length; j++) {
                this.testarColisao(lista[i], lista[j]);
            }
        }
    },

    testarColisao: function (sprite1, sprite2) {
        if (sprite1.destruido || sprite2.destruido) return;

        var rets1 = sprite1.retangulosColisao();
        var rets2 = sprite2.retangulosColisao();

        for (var a = 0; a < rets1.length; a++) {
            for (var b = 0; b < rets2.length; b++) {
                if (this.retangulosColidem(rets1[a], rets2[b])) {
                    sprite1.colidiuCom(sprite2);
                    sprite2.colidiuCom(sprite1);
                    return;
                }
            }
        }
    },

    retangulosColidem: function (r1, r2) {
        return r1.x < r2.x + r2.largura &&
               r1.x + r1.largura > r2.x &&
               r1.y < r2.y + r2.altura &&
               r1.y + r1.altura > r2.y;
    },

    atualizar: function () {},

    desenhar: function (ctx) {
        if (!this.mostrarHitboxes) return;
        ctx.save();
        ctx.lineWidth = 2;
        for (var i = 0; i < this.sprites.length; i++) {
            var rets = this.sprites[i].retangulosColisao();
            ctx.strokeStyle = this.sprites[i].corHitbox || '#00ff88';
            for (var r = 0; r < rets.length; r++) {
                ctx.strokeRect(rets[r].x, rets[r].y, rets[r].largura, rets[r].altura);
            }
        }
        ctx.restore();
    }
};
