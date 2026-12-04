function Tiro(contexto, nave, imagem, deslocamentoX) {
    this.contexto = contexto;
    this.sheet = new Spritesheet(contexto, imagem, 1, 4);
    this.sheet.intervalo = 70;
    this.largura = this.sheet.largura;
    this.altura = this.sheet.altura;

    this.x = nave.x + nave.largura / 2 - this.largura / 2 + (deslocamentoX || 0);
    this.y = nave.y - this.altura + 12;
    this.velocidade = 560;
    this.destruido = false;
    this.corHitbox = '#ffe478';
}

Tiro.prototype = {
    atualizar: function (tempo) {
        this.y -= this.velocidade * tempo;
        this.sheet.proximoQuadro(tempo);

        if (this.y < -this.altura) {
            jogo.excluir(this);
        }
    },

    desenhar: function () {
        this.sheet.desenhar(this.x, this.y);
    },

    retangulosColisao: function () {
        return [{ x: this.x + 4, y: this.y + 2, largura: 8, altura: 26 }];
    },

    colidiuCom: function () {
    }
};
