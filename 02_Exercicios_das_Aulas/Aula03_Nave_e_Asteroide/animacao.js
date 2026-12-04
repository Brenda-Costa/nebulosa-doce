var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');

var imgNave = new Image();
var imgAsteroide = new Image();
var carregadas = 0;

var nave = { x: 0, y: 160, velocidade: 3, largura: 64, altura: 64 };

var asteroide = { x: 420, y: 0, velocidade: 2, largura: 48, altura: 48 };

function aoCarregar() {
    carregadas++;
    if (carregadas === 2) {
        requestAnimationFrame(animar);
    }
}

imgNave.onload = aoCarregar;
imgAsteroide.onload = aoCarregar;
imgNave.src = 'nave.png';
imgAsteroide.src = 'asteroide.png';

function animar() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    nave.x += nave.velocidade;
    asteroide.y += asteroide.velocidade;

    if (nave.x <= 0 || nave.x + nave.largura >= canvas.width) {
        nave.velocidade = -nave.velocidade;
    }
    if (asteroide.y <= 0 || asteroide.y + asteroide.altura >= canvas.height) {
        asteroide.velocidade = -asteroide.velocidade;
    }

    ctx.drawImage(imgNave, nave.x, nave.y, nave.largura, nave.altura);
    ctx.drawImage(imgAsteroide, asteroide.x, asteroide.y, asteroide.largura, asteroide.altura);

    ctx.fillStyle = '#ffcde2';
    ctx.font = '14px monospace';
    ctx.fillText('nave x = ' + Math.round(nave.x) + '   asteroide y = ' + Math.round(asteroide.y), 10, 20);

    requestAnimationFrame(animar);
}
