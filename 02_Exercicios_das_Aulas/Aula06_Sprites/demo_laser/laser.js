var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

var imgLaser = new Image();
var imgNave = new Image();
var lasers = [];
var ultimoTiro = 0;
var carregadas = 0;

function pronto() { if (++carregadas === 2) requestAnimationFrame(loop); }
imgLaser.onload = pronto;
imgNave.onload = pronto;
imgLaser.src = 'laser.png';
imgNave.src = 'nave.png';

function Laser(x, y) {
    this.x = x;
    this.y = y;
    this.sheet = new Spritesheet(ctx, imgLaser, 1, 4);
    this.sheet.intervalo = 70;
}

function loop(agora) {
    if (agora - ultimoTiro > 500) {
        lasers.push(new Laser(224, 250));
        ultimoTiro = agora;
    }
    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    for (var i = 0; i < lasers.length; i++) {
        lasers[i].y -= 4;
        lasers[i].sheet.proximoQuadro();
        lasers[i].sheet.desenhar(lasers[i].x, lasers[i].y, 2);
    }
    lasers = lasers.filter(function (l) { return l.y > -64; });

    ctx.drawImage(imgNave, 208, 286);

    ctx.drawImage(imgLaser, 10, 280, 128, 64);
    requestAnimationFrame(loop);
}
