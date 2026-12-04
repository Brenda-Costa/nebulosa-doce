var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');

var imagemNave = new Image();
imagemNave.src = 'nave.png';

var objetos = [
    new Bola(ctx, 100, 100, 22, '#e53935', 4, 3),
    new Bola(ctx, 300, 250, 30, '#1e88e5', -3, 2),
    new Bola(ctx, 500, 150, 18, '#43a047', 2, -5)
];

imagemNave.onload = function () {
    objetos.push(new NaveImagem(ctx, imagemNave, 260, 60, 3, 2));
    requestAnimationFrame(gameLoop);
};

function atualizar() {
    for (var i = 0; i < objetos.length; i++) {
        objetos[i].atualizar();
    }
}

function desenhar() {
    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    for (var i = 0; i < objetos.length; i++) {
        objetos[i].desenhar();
    }
}

function gameLoop() {
    atualizar();
    desenhar();
    requestAnimationFrame(gameLoop);
}
