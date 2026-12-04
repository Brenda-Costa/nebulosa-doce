function Animacao(contexto) {
    this.contexto = contexto;
    this.sprites = [];
    this.processamentos = [];
    this.spritesExcluir = [];
    this.processamentosExcluir = [];
    this.ligado = false;
    this.idQuadro = null;
    this.ultimoCiclo = 0;
    this.decorrido = 0;
}

Animacao.prototype = {
    novoSprite: function (sprite) {
        this.sprites.push(sprite);
    },

    novoProcessamento: function (processamento) {
        this.processamentos.push(processamento);
    },

    excluirSprite: function (sprite) {
        this.spritesExcluir.push(sprite);
    },

    excluirProcessamento: function (processamento) {
        this.processamentosExcluir.push(processamento);
    },

    limpar: function () {
        this.sprites = [];
        this.processamentos = [];
        this.spritesExcluir = [];
        this.processamentosExcluir = [];
    },

    ligar: function () {
        if (this.ligado) return;
        this.ligado = true;
        this.ultimoCiclo = 0;
        var animacao = this;
        this.idQuadro = requestAnimationFrame(function (agora) {
            animacao.proximoFrame(agora);
        });
    },

    desligar: function () {
        this.ligado = false;
        cancelAnimationFrame(this.idQuadro);
    },

    proximoFrame: function (agora) {
        if (!this.ligado) return;

        if (this.ultimoCiclo === 0) this.ultimoCiclo = agora;
        this.decorrido = Math.min((agora - this.ultimoCiclo) / 1000, 0.05);
        this.ultimoCiclo = agora;

        var i;

        for (i = 0; i < this.sprites.length; i++) {
            this.sprites[i].atualizar(this.decorrido);
        }

        for (i = 0; i < this.processamentos.length; i++) {
            this.processamentos[i].processar(this.decorrido);
        }

        for (i = 0; i < this.sprites.length; i++) {
            this.sprites[i].desenhar(this.contexto);
        }

        this.processarExclusoes();

        var animacao = this;
        this.idQuadro = requestAnimationFrame(function (t) {
            animacao.proximoFrame(t);
        });
    },

    processarExclusoes: function () {
        var i, pos;
        for (i = 0; i < this.spritesExcluir.length; i++) {
            pos = this.sprites.indexOf(this.spritesExcluir[i]);
            if (pos >= 0) this.sprites.splice(pos, 1);
        }
        for (i = 0; i < this.processamentosExcluir.length; i++) {
            pos = this.processamentos.indexOf(this.processamentosExcluir[i]);
            if (pos >= 0) this.processamentos.splice(pos, 1);
        }
        this.spritesExcluir = [];
        this.processamentosExcluir = [];
    }
};
