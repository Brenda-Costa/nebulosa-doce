var SETA_ESQUERDA = 37;
var SETA_ACIMA = 38;
var SETA_DIREITA = 39;
var SETA_ABAIXO = 40;
var ESPACO = 32;
var ENTER = 13;
var TECLA_P = 80;
var TECLA_H = 72;
var TECLA_F = 70;

function Teclado(elemento) {
    this.elemento = elemento;
    this.pressionadas = [];
    this.disparadas = [];
    this.funcoesDisparo = [];

    var teclado = this;

    elemento.addEventListener('keydown', function (evento) {
        var tecla = evento.keyCode;
        var alvo = evento.target.tagName;

        if (alvo === 'INPUT') return;

        if (alvo === 'BUTTON' && (tecla === ENTER || tecla === ESPACO)) return;

        if ([ESPACO, ENTER, SETA_ESQUERDA, SETA_ACIMA, SETA_DIREITA, SETA_ABAIXO].indexOf(tecla) >= 0) {
            evento.preventDefault();
        }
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

    window.addEventListener('blur', function () {
        teclado.pressionadas = [];
        teclado.disparadas = [];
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
