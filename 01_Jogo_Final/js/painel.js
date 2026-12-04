function Painel(contexto, nave, imagemVida) {
    this.contexto = contexto;
    this.nave = nave;
    this.imagemVida = imagemVida;
}

Painel.prototype = {
    atualizar: function () {},

    desenhar: function (ctx) {
        var largura = LARGURA_JOGO;

        ctx.save();
        ctx.fillStyle = 'rgba(43, 34, 51, 0.75)';
        ctx.fillRect(0, 0, largura, 40);

        for (var i = 0; i < this.nave.vidas; i++) {
            ctx.drawImage(this.imagemVida, 8 + i * 30, 7, 26, 26);
        }

        ctx.font = '700 18px Fredoka, "Trebuchet MS", sans-serif';
        ctx.textBaseline = 'middle';
        ctx.fillStyle = '#ffffff';
        ctx.textAlign = 'right';
        ctx.fillText('PONTOS ' + String(jogo.pontos).padStart(5, '0'), largura - 10, 21);
        ctx.textAlign = 'center';
        ctx.fillStyle = '#c9a7ff';
        ctx.fillText('NÍVEL ' + jogo.nivel, largura / 2 - 10, 21);

        if (this.nave.duploRestante > 0) {
            var fracao = this.nave.duploRestante / DURACAO_DUPLO;
            var x = 10, y = 50, w = 150, h = 14;
            ctx.fillStyle = 'rgba(43, 34, 51, 0.75)';
            ctx.fillRect(x - 4, y - 4, w + 92, h + 8);
            ctx.fillStyle = '#5a4870';
            ctx.fillRect(x, y, w, h);
            ctx.fillStyle = '#ffe478';
            ctx.fillRect(x, y, w * fracao, h);
            ctx.strokeStyle = '#ff8fc0';
            ctx.lineWidth = 2;
            ctx.strokeRect(x, y, w, h);
            ctx.font = '700 14px Fredoka, "Trebuchet MS", sans-serif';
            ctx.textAlign = 'left';
            ctx.fillStyle = '#ffe478';
            ctx.fillText('DUPLO ' + this.nave.duploRestante.toFixed(1).replace('.', ',') + ' s',
                         x + w + 8, y + h / 2 + 1);
        }

        if (jogo.avisoNivel > 0) {
            var tema = TEMAS_CEU[(jogo.nivel - 1) % TEMAS_CEU.length];
            ctx.globalAlpha = Math.min(1, jogo.avisoNivel);
            ctx.textAlign = 'center';
            ctx.lineWidth = 6;
            ctx.strokeStyle = '#2b2233';
            ctx.font = '700 34px Fredoka, "Trebuchet MS", sans-serif';
            ctx.strokeText('Nível ' + jogo.nivel, largura / 2, ALTURA_JOGO * 0.39);
            ctx.fillStyle = '#ffffff';
            ctx.fillText('Nível ' + jogo.nivel, largura / 2, ALTURA_JOGO * 0.39);
            ctx.font = '700 22px Fredoka, "Trebuchet MS", sans-serif';
            ctx.strokeText(tema.nome, largura / 2, ALTURA_JOGO * 0.39 + 36);
            ctx.fillStyle = '#ff8fc0';
            ctx.fillText(tema.nome, largura / 2, ALTURA_JOGO * 0.39 + 36);
            ctx.globalAlpha = 1;
        }
        ctx.restore();
    }
};
