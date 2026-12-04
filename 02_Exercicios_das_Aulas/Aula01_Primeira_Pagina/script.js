var canvas = document.getElementById('tela');
var ctx = canvas.getContext('2d');
var form = document.getElementById('formJogador');
var campoNome = document.getElementById('nome');
var campoDificuldade = document.getElementById('dificuldade');
var mensagem = document.getElementById('mensagem');
var somClique = new Audio('snd/clique.wav');
var nave = new Image();
nave.src = 'img/nave.png';

function desenharTela(texto) {
    ctx.fillStyle = '#3d2b56';
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = '#ffffff';
    for (var i = 0; i < 40; i++) {
        ctx.fillRect((i * 97) % canvas.width, (i * 53) % canvas.height, 2, 2);
    }

    if (nave.complete) {
        ctx.drawImage(nave, canvas.width / 2 - 32, 130);
    }

    ctx.fillStyle = '#ff8fc0';
    ctx.font = 'bold 26px Trebuchet MS';
    ctx.textAlign = 'center';
    ctx.fillText(texto, canvas.width / 2, 80);
}

nave.onload = function () {
    desenharTela('Bem-vinda(o) à Nebulosa Doce!');
};

form.addEventListener('submit', function (evento) {
    evento.preventDefault();

    var nome = campoNome.value.trim();
    var dificuldade = campoDificuldade.value;
    var valido = true;

    document.getElementById('erroNome').textContent = '';
    document.getElementById('erroDificuldade').textContent = '';

    if (nome.length < 2) {
        document.getElementById('erroNome').textContent = 'Digite um nome com pelo menos 2 letras.';
        valido = false;
    }
    if (dificuldade === '') {
        document.getElementById('erroDificuldade').textContent = 'Escolha uma dificuldade.';
        valido = false;
    }
    if (!valido) {
        mensagem.textContent = '';
        return;
    }

    somClique.play().catch(function () {});
    var textoDificuldade = campoDificuldade.options[campoDificuldade.selectedIndex].text;
    mensagem.textContent = 'Tudo pronto, ' + nome + '! Dificuldade: ' + textoDificuldade + '.';
    desenharTela('Boa sorte, ' + nome + '!');
});
