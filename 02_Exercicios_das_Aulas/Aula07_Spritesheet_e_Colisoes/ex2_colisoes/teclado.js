var SETA_ESQUERDA = 37;
var SETA_ACIMA = 38;
var SETA_DIREITA = 39;
var SETA_ABAIXO = 40;
var ESPACO = 32;

function Teclado(elemento) {
    this.pressionadas = [];
    this.disparadas = [];
    this.funcoesDisparo = [];
    var teclado = this;

    elemento.addEventListener('keydown', function (evento) {
        var tecla = evento.keyCode;
        if (tecla >= 32 && tecla <= 40) evento.preventDefault();
        teclado.pressionadas[tecla] = true;
        if (teclado.funcoesDisparo[tecla] && !teclado.disparadas[tecla]) {
            teclado.disparadas[tecla] = true;
            teclado.funcoesDisparo[tecla]();
        }
    });

    elemento.addEventListener('keyup', function (evento) {
        teclado.pressionadas[evento.keyCode] = false;
        teclado.disparadas[evento.keyCode] = false;
    });
}

Teclado.prototype = {
    pressionada: function (tecla) {
        return this.pressionadas[tecla] === true;
    },
    disparou: function (tecla, funcao) {
        this.funcoesDisparo[tecla] = funcao;
    }
};
