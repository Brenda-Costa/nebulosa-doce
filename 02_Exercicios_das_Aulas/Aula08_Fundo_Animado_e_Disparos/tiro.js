function Tiro(contexto, nave, imagem, animacao) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.animacao = animacao;
    this.x = nave.x + nave.largura / 2 - 8;
    this.y = nave.y - 24;
    this.velocidade = 9;
    this.quadro = 0;
}

Tiro.prototype = {
    atualizar: function () {
        this.y -= this.velocidade;
        this.quadro = (this.quadro + 1) % 4;
        if (this.y < -32) this.animacao.excluirSprite(this);
    },

    desenhar: function () {
        this.contexto.drawImage(this.imagem, this.quadro * 16, 0, 16, 32, this.x, this.y, 16, 32);
    }
};
