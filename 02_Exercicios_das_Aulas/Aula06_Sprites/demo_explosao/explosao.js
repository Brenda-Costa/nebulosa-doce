var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

var img = new Image();
var explosoes = [];
var ultima = 0;

function Explosao(x, y) {
    this.x = x;
    this.y = y;
    this.sheet = new Spritesheet(ctx, img, 1, 8);
    this.sheet.intervalo = 80;
    this.terminou = false;
    this.voltas = 0;
}

img.onload = function () { requestAnimationFrame(loop); };
img.src = 'explosao.png';

canvas.addEventListener('click', function (evento) {
    var caixa = canvas.getBoundingClientRect();
    var escala = canvas.width / caixa.width;
    explosoes.push(new Explosao((evento.clientX - caixa.left) * escala - 48, (evento.clientY - caixa.top) * escala - 48));
});

function loop(agora) {
    if (agora - ultima > 900) {
        explosoes.push(new Explosao(40 + Math.random() * 300, 40 + Math.random() * 180));
        ultima = agora;
    }
    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    for (var i = 0; i < explosoes.length; i++) {
        var e = explosoes[i];
        var antes = e.sheet.coluna;
        e.sheet.proximoQuadro();
        if (antes === 7 && e.sheet.coluna === 0) e.terminou = true;
        if (!e.terminou) e.sheet.desenhar(e.x, e.y, 3);
    }
    explosoes = explosoes.filter(function (e) { return !e.terminou; });

    ctx.drawImage(img, 112, 312, 256, 32);
    requestAnimationFrame(loop);
}
