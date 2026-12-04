var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

var img = new Image();
var sheet;
img.onload = function () {
    sheet = new Spritesheet(ctx, img, 1, 4);
    sheet.intervalo = 120;
    requestAnimationFrame(loop);
};
img.src = 'nave_frames.png';

function loop() {
    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    sheet.proximoQuadro();
    sheet.desenhar(144, 10, 3);

    ctx.drawImage(img, 112, 222, 256, 64);
    ctx.strokeStyle = '#ffe478';
    ctx.lineWidth = 2;
    ctx.strokeRect(112 + sheet.coluna * 64, 222, 64, 64);
    ctx.fillStyle = '#ffffff';
    ctx.font = '14px monospace';
    ctx.fillText('quadro ' + (sheet.coluna + 1) + ' de 4', 10, 20);
    requestAnimationFrame(loop);
}
