var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

var imgCenario = new Image();
var imgPersonagem = new Image();
var carregadas = 0;
var sheet;
var x = -64;

function pronto() {
    carregadas++;
    if (carregadas < 2) return;
    sheet = new Spritesheet(ctx, imgPersonagem, 1, 4);
    sheet.intervalo = 140;
    requestAnimationFrame(loop);
}
imgCenario.onload = pronto;
imgPersonagem.onload = pronto;
imgCenario.src = 'cenario.png';
imgPersonagem.src = 'personagem_4frames.png';

function loop() {
    x += 1.5;
    if (x > canvas.width) x = -64;

    ctx.drawImage(imgCenario, 0, 0);
    sheet.proximoQuadro();
    sheet.desenhar(x, 152);

    ctx.fillStyle = '#ffffff';
    ctx.font = '14px monospace';
    ctx.fillText('quadro ' + (sheet.coluna + 1) + ' de 4', 10, 20);
    requestAnimationFrame(loop);
}
