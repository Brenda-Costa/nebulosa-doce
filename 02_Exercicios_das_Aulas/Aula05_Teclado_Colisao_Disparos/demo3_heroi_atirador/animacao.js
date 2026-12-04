var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;
var teclado = new Teclado(document);
var animacao = { tiros: [] };
var imagem = new Image();
var heroi;

imagem.onload = function () {
    heroi = new Heroi(ctx, teclado, imagem, animacao);
    teclado.disparou(ESPACO, function () { heroi.atirar(); });
    requestAnimationFrame(loop);
};
imagem.src = 'atirador.png';

function loop() {
    heroi.atualizar();
    for (var i = 0; i < animacao.tiros.length; i++) animacao.tiros[i].atualizar();

    animacao.tiros = animacao.tiros.filter(function (t) { return !t.foraDaTela(); });

    ctx.fillStyle = '#3d2b56';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#ff8fc0';
    ctx.fillRect(0, 264, canvas.width, 36);

    heroi.desenhar();
    for (var j = 0; j < animacao.tiros.length; j++) animacao.tiros[j].desenhar();

    ctx.fillStyle = '#ffffff';
    ctx.font = '14px monospace';
    ctx.fillText('olhando para: ' + (heroi.direcao === 1 ? 'direita' : 'esquerda') +
                 '   tiros na tela: ' + animacao.tiros.length, 10, 20);
    requestAnimationFrame(loop);
}
