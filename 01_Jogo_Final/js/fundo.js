var TEMAS_CEU = [
    { nome: 'Noite Doce',     topo: [36, 26, 56],    base: [74, 44, 110],   estrelas: 1,    nuvens: 0.5, arcoiris: 0 },
    { nome: 'Aurora Rosa',    topo: [46, 31, 82],    base: [224, 103, 159], estrelas: 0.8,  nuvens: 0.6, arcoiris: 0 },
    { nome: 'Pôr do Sol',     topo: [255, 126, 157], base: [255, 208, 138], estrelas: 0.2,  nuvens: 0.8, arcoiris: 0.35 },
    { nome: 'Céu de Algodão', topo: [124, 200, 255], base: [255, 214, 236], estrelas: 0,    nuvens: 1,   arcoiris: 0.6 },
    { nome: 'Arco-Íris',      topo: [159, 224, 255], base: [255, 244, 194], estrelas: 0,    nuvens: 0.9, arcoiris: 1 },
    { nome: 'Lavanda',        topo: [184, 156, 255], base: [255, 194, 226], estrelas: 0.25, nuvens: 0.8, arcoiris: 0.7 },
    { nome: 'Tempestade',     topo: [42, 33, 71],    base: [109, 79, 168],  estrelas: 0.4,  nuvens: 0.7, arcoiris: 0 },
    { nome: 'Galáxia',        topo: [14, 10, 31],    base: [75, 35, 128],   estrelas: 1,    nuvens: 0.5, arcoiris: 0.25 }
];

function Fundo(contexto, imagem, velocidade) {
    this.contexto = contexto;
    this.imagem = imagem;
    this.velocidadeBase = velocidade;
    this.velocidade = velocidade;
    this.altura = imagem.height / DENSIDADE;
    this.posicaoEmenda = 0;
    this.opacidade = 1;
}

Fundo.prototype = {
    escala: function () {
        return Math.max(1, LARGURA_JOGO / (this.imagem.width / DENSIDADE));
    },

    atualizar: function (tempo) {
        var alturaTela = this.altura * this.escala();
        this.posicaoEmenda += this.velocidade * tempo;
        while (this.posicaoEmenda >= alturaTela) {
            this.posicaoEmenda -= alturaTela;
        }
    },

    desenhar: function (ctx) {
        if (this.opacidade <= 0.01) return;
        var esc = this.escala();
        var w = this.imagem.width / DENSIDADE * esc;
        var h = this.altura * esc;
        var x = (LARGURA_JOGO - w) / 2;
        var y = this.posicaoEmenda % h;
        ctx.globalAlpha = this.opacidade;

        ctx.drawImage(this.imagem, x, y - h, w, h);
        ctx.drawImage(this.imagem, x, y, w, h);
        ctx.globalAlpha = 1;
    }
};

function Ceu(contexto, camadas) {
    this.contexto = contexto;
    this.camadas = camadas;
    this.tema = TEMAS_CEU[0];

    this.atual = {
        topo: this.tema.topo.slice(),
        base: this.tema.base.slice(),
        estrelas: this.tema.estrelas,
        nuvens: this.tema.nuvens,
        arcoiris: this.tema.arcoiris
    };
    this.aplicarOpacidades();
}

Ceu.prototype = {
    mudarTema: function (nivel) {
        this.tema = TEMAS_CEU[(nivel - 1) % TEMAS_CEU.length];
    },

    aproximar: function (valor, alvo, tempo) {
        return valor + (alvo - valor) * Math.min(1, tempo * 1.2);
    },

    atualizar: function (tempo) {
        for (var i = 0; i < 3; i++) {
            this.atual.topo[i] = this.aproximar(this.atual.topo[i], this.tema.topo[i], tempo);
            this.atual.base[i] = this.aproximar(this.atual.base[i], this.tema.base[i], tempo);
        }
        this.atual.estrelas = this.aproximar(this.atual.estrelas, this.tema.estrelas, tempo);
        this.atual.nuvens = this.aproximar(this.atual.nuvens, this.tema.nuvens, tempo);
        this.atual.arcoiris = this.aproximar(this.atual.arcoiris, this.tema.arcoiris, tempo);
        this.aplicarOpacidades();
    },

    aplicarOpacidades: function () {
        this.camadas.estrelas.opacidade = this.atual.estrelas;
        this.camadas.nuvens.opacidade = this.atual.nuvens;
        this.camadas.arcoiris.opacidade = this.atual.arcoiris;
    },

    desenhar: function (ctx) {
        function cor(c) {
            return 'rgb(' + Math.round(c[0]) + ',' + Math.round(c[1]) + ',' + Math.round(c[2]) + ')';
        }
        var degrade = ctx.createLinearGradient(0, 0, 0, ALTURA_JOGO);
        degrade.addColorStop(0, cor(this.atual.topo));
        degrade.addColorStop(1, cor(this.atual.base));
        ctx.fillStyle = degrade;
        ctx.fillRect(0, 0, LARGURA_JOGO, ALTURA_JOGO);
    }
};
