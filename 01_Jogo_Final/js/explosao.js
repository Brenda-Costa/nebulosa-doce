function Explosao(contexto, imagem, centroX, centroY) {
    this.contexto = contexto;
    this.sheet = new Spritesheet(contexto, imagem, 1, 8);
    this.sheet.intervalo = 60;
    this.largura = this.sheet.largura;
    this.altura = this.sheet.altura;

    this.x = centroX - this.largura / 2;
    this.y = centroY - this.altura / 2;

    var explosao = this;
    this.sheet.fimDoCiclo = function () {
        jogo.excluir(explosao);
    };
    jogo.audio.tocar('explosao');
}

Explosao.prototype = {
    atualizar: function (tempo) {
        this.sheet.proximoQuadro(tempo);
    },

    desenhar: function () {
        this.sheet.desenhar(this.x, this.y);
    }
};
