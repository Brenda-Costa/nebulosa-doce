var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
var teclado = new Teclado(document);
var imagem = new Image();
var heroi;

imagem.onload = function () {
    heroi = new Heroi(ctx, teclado, imagem);
    requestAnimationFrame(loop);
};
imagem.src = 'nave.png';

function loop() {
    heroi.atualizar();

    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    heroi.desenhar();

    ctx.fillStyle = '#ffcde2';
    ctx.font = '14px monospace';
    ctx.fillText('x = ' + heroi.x + '   y = ' + heroi.y, 10, 20);

    requestAnimationFrame(loop);
}
