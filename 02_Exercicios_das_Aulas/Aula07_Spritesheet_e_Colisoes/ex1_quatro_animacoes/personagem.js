var PARADO = 0, ANDANDO = 1, PULANDO = 2, ATACANDO = 3;
var QUADROS = [4, 8, 4, 6];
var INTERVALOS = [180, 90, 120, 70];
var CHAO = 168;

function Personagem(contexto, teclado, imagem) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.sheet = new Spritesheet(contexto, imagem, 4, 8, QUADROS);
    this.sheet.mudarAnimacao(PARADO, INTERVALOS[PARADO]);
    this.x = 280;
    this.y = CHAO;
    this.velocidadeY = 0;
    this.olhandoEsquerda = false;
    this.atacando = false;
    var p = this;

    this.sheet.fimDoCiclo = function () {
        if (p.sheet.linha === ATACANDO) p.atacando = false;
    };
}

Personagem.prototype = {
    atacar: function () {
        if (this.atacando || this.y < CHAO) return;
        this.atacando = true;
        this.sheet.linha = -1;
        this.sheet.mudarAnimacao(ATACANDO, INTERVALOS[ATACANDO]);
    },

    atualizar: function () {
        var t = this.teclado;
        var andando = false;
        if (!this.atacando) {
            if (t.pressionada(SETA_ESQUERDA)) { this.x -= 3; this.olhandoEsquerda = true; andando = true; }
            if (t.pressionada(SETA_DIREITA)) { this.x += 3; this.olhandoEsquerda = false; andando = true; }
            if (t.pressionada(SETA_ACIMA) && this.y >= CHAO) this.velocidadeY = -9;
        }
        this.x = Math.max(0, Math.min(this.x, this.contexto.canvas.width - 64));

        this.velocidadeY += 0.5;
        this.y += this.velocidadeY;
        if (this.y >= CHAO) { this.y = CHAO; this.velocidadeY = 0; }

        if (this.atacando) this.sheet.mudarAnimacao(ATACANDO, INTERVALOS[ATACANDO]);
        else if (this.y < CHAO) this.sheet.mudarAnimacao(PULANDO, INTERVALOS[PULANDO]);
        else if (andando) this.sheet.mudarAnimacao(ANDANDO, INTERVALOS[ANDANDO]);
        else this.sheet.mudarAnimacao(PARADO, INTERVALOS[PARADO]);

        this.sheet.proximoQuadro();
    },

    desenhar: function () {
        this.sheet.desenhar(this.x, this.y, this.olhandoEsquerda);
    }
};
