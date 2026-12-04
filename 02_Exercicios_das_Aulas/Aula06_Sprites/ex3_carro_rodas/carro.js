var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

var img = new Image();
var sheet;
var x = -192;
var faixas = 0;
img.onload = function () {
    sheet = new Spritesheet(ctx, img, 1, 8);
    sheet.intervalo = 60;
    requestAnimationFrame(loop);
};
img.src = 'carro_rodas.png';

function loop() {
    x += 2;
    if (x > canvas.width) x = -192;
    faixas = (faixas + 2) % 40;

    ctx.fillStyle = '#c9a7ff';
    ctx.fillRect(0, 0, canvas.width, 150);
    ctx.fillStyle = '#5a4870';
    ctx.fillRect(0, 150, canvas.width, 90);
    ctx.fillStyle = '#ffe478';
    for (var fx = -faixas; fx < canvas.width; fx += 40) ctx.fillRect(fx, 212, 20, 4);

    sheet.proximoQuadro();
    sheet.desenhar(x, 102, 3);

    ctx.fillStyle = '#2b2233';
    ctx.font = '14px monospace';
    ctx.fillText('quadro ' + (sheet.coluna + 1) + ' de 8', 10, 20);
    requestAnimationFrame(loop);
}
