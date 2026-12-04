var DURACAO_DUPLO = 10;

function Nave(contexto, teclado, imagem) {
    this.contexto = contexto;
    this.teclado = teclado;
    this.imagem = imagem;
    this.sheet = new Spritesheet(contexto, imagem, 1, 4);
    this.sheet.intervalo = 90;
    this.largura = this.sheet.largura;
    this.altura = this.sheet.altura;
    this.x = LARGURA_JOGO / 2 - this.largura / 2;
    this.y = ALTURA_JOGO - this.altura - 30;
    this.velocidade = 280 * Math.sqrt(Math.max(1, LARGURA_JOGO / 480));
    this.vidas = 3;
    this.invencivel = 1.5;
    this.duploRestante = 0;
    this.tempoBrilho = 0;
    this.destruido = false;
    this.corHitbox = '#00ff88';
}

Nave.prototype = {
    atualizar: function (tempo) {
        var t = this.teclado;
        var passo = this.velocidade * tempo;

        if (t.pressionada(SETA_ESQUERDA) || t.pressionada(65)) this.x -= passo;
        if (t.pressionada(SETA_DIREITA) || t.pressionada(68)) this.x += passo;
        if (t.pressionada(SETA_ACIMA) || t.pressionada(87)) this.y -= passo;
        if (t.pressionada(SETA_ABAIXO) || t.pressionada(83)) this.y += passo;

        this.x = Math.max(0, Math.min(this.x, LARGURA_JOGO - this.largura));
        this.y = Math.max(40, Math.min(this.y, ALTURA_JOGO - this.altura));

        this.sheet.proximoQuadro(tempo);
        this.tempoBrilho += tempo;
        if (this.invencivel > 0) this.invencivel -= tempo;

        if (this.duploRestante > 0) {
            this.duploRestante -= tempo;
            if (this.duploRestante <= 0) {
                this.duploRestante = 0;
            }
        }
    },

    desenhar: function (ctx) {
        if (this.duploRestante > 0) {
            var pulso = Math.sin(this.tempoBrilho * 10) * 4;
            var cx = this.x + this.largura / 2;
            var cy = this.y + this.altura / 2;
            ctx.save();
            ctx.globalAlpha = 0.35;
            ctx.fillStyle = '#ffe478';
            ctx.beginPath();
            ctx.arc(cx, cy, 40 + pulso, 0, Math.PI * 2);
            ctx.fill();
            ctx.globalAlpha = 0.9;
            ctx.strokeStyle = '#ff8fc0';
            ctx.lineWidth = 3;
            ctx.beginPath();
            ctx.arc(cx, cy, 36 + pulso, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
        }

        if (this.invencivel > 0 && Math.floor(this.invencivel * 10) % 2 === 0) return;

        this.sheet.desenhar(this.x, this.y);
    },

    atirar: function () {
        var imgTiro = jogo.imagens.laser;
        if (this.duploRestante > 0) {
            jogo.adicionarTiro(new Tiro(this.contexto, this, imgTiro, -18));
            jogo.adicionarTiro(new Tiro(this.contexto, this, imgTiro, 18));
        } else {
            jogo.adicionarTiro(new Tiro(this.contexto, this, imgTiro, 0));
        }
        jogo.audio.tocar('tiro');
    },

    ativarDuplo: function () {
        this.duploRestante = DURACAO_DUPLO;
        jogo.audio.tocar('powerup');
    },

    retangulosColisao: function () {
        return [
            { x: this.x + 16, y: this.y + 12, largura: 32, altura: 36 },
            { x: this.x + 6, y: this.y + 32, largura: 52, altura: 16 }
        ];
    },

    colidiuCom: function (outro) {
        if (outro instanceof Inimigo && this.invencivel <= 0 && !this.destruido) {
            outro.destruir(false);
            this.perderVida();
        }
    },

    perderVida: function () {
        this.vidas--;
        jogo.audio.tocar('dano');
        if (this.vidas <= 0) {
            this.destruido = true;
            jogo.criarExplosao(this.x + this.largura / 2, this.y + this.altura / 2);
            jogo.fimDeJogo();
        } else {
            this.invencivel = 2;
        }
    }
};
