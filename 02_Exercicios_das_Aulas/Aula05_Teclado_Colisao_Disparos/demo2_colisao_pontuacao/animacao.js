var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
var teclado = new Teclado(document);
var bola = new Bola(ctx, 320, 80, 12);
var plataforma = new Plataforma(ctx, teclado);
var pontos = 0;
var recorde = 0;

function bolaTocaPlataforma() {
    return bola.velocidadeY > 0 &&
           bola.y + bola.raio >= plataforma.y &&
           bola.y + bola.raio <= plataforma.y + plataforma.altura + bola.velocidadeY &&
           bola.x + bola.raio >= plataforma.x &&
           bola.x - bola.raio <= plataforma.x + plataforma.largura;
}

function loop() {
    plataforma.atualizar();
    bola.atualizar();

    if (bolaTocaPlataforma()) {
        bola.velocidadeY = -bola.velocidadeY;
        pontos++;
        if (pontos > recorde) recorde = pontos;
    }

    if (bola.y - bola.raio > canvas.height) {
        pontos = 0;
        bola.x = 320;
        bola.y = 80;
        bola.velocidadeY = 4;
    }

    ctx.fillStyle = '#2b2233';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    plataforma.desenhar();
    bola.desenhar();
    ctx.fillStyle = '#ffffff';
    ctx.font = 'bold 22px Trebuchet MS';
    ctx.fillText('Pontos: ' + pontos + '   Recorde: ' + recorde, 14, 32);

    requestAnimationFrame(loop);
}
requestAnimationFrame(loop);
