function Fundo(contexto, imagem, velocidade) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.velocidade = velocidade;
    this.posicaoEmenda = 0;
}

Fundo.prototype = {
    atualizar: function () {
        this.posicaoEmenda += this.velocidade;
        if (this.posicaoEmenda > this.imagem.height) this.posicaoEmenda = 0;
    },

    desenhar: function () {
        var img = this.imagem;

        this.contexto.drawImage(img, 0, this.posicaoEmenda - img.height);

        this.contexto.drawImage(img, 0, this.posicaoEmenda);
    }
};
