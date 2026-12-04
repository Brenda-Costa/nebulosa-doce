var LARGURA_JOGO = 480;
var ALTURA_JOGO = 640;

var canvas = document.getElementById('canvas');
var contexto = canvas.getContext('2d');

var palco = document.getElementById('palco');
var moldura = document.getElementById('moldura');

function ajustarTamanho() {
    var outros = 0;
    var pagina = palco.parentNode;
    for (var i = 0; i < pagina.children.length; i++) {
        var filho = pagina.children[i];
        if (filho !== palco) outros += filho.offsetHeight + 10;
    }
    var k = Math.min((window.innerWidth - 24) / 488, (window.innerHeight - outros - 24) / 648);
    k = Math.max(0.4, k);
    moldura.style.transform = 'scale(' + k + ')';
    palco.style.width = Math.round(480 * k + 8) + 'px';
    palco.style.height = Math.round(640 * k + 8) + 'px';
}
ajustarTamanho();

function ajustarResolucao() {
    var caixa = canvas.getBoundingClientRect();
    var dpr = window.devicePixelRatio || 1;
    canvas.width = Math.max(LARGURA_JOGO, Math.round(caixa.width * dpr));
    canvas.height = Math.round(canvas.width * ALTURA_JOGO / LARGURA_JOGO);
    var escala = canvas.width / LARGURA_JOGO;
    contexto.setTransform(escala, 0, 0, escala, 0, 0);
    contexto.imageSmoothingEnabled = true;
    contexto.imageSmoothingQuality = 'high';
}
ajustarResolucao();

var teclado = new Teclado(document);
var animacao = new Animacao(contexto);
var colisor = new Colisor();

var ARQUIVOS_IMAGEM = {
    estrelas: 'img/fundo_estrelas.png',
    nuvens: 'img/fundo_nuvens.png',
    arcoiris: 'img/fundo_arcoiris.png',
    doces: 'img/fundo_doces.png',
    nave: 'img/nave_hd.png',
    nuvem: 'img/nuvem_hd.png',
    trovao: 'img/nuvem_trovao_hd.png',
    laser: 'img/laser_hd.png',
    explosao: 'img/explosao_hd.png',
    powerup: 'img/powerup_hd.png',
    vida: 'img/vida_hd.png'
};
var ARQUIVOS_SOM = {
    trilha: 'snd/trilha.wav',
    tiro: 'snd/tiro.wav',
    explosao: 'snd/explosao.wav',
    powerup: 'snd/powerup.wav',
    dano: 'snd/dano.wav',
    clique: 'snd/clique.wav',
    gameover: 'snd/gameover.wav'
};

var telas = {
    carregando: document.getElementById('telaCarregando'),
    inicial: document.getElementById('telaInicial'),
    pausa: document.getElementById('telaPausa'),
    fim: document.getElementById('telaFim')
};
var barraProgresso = document.getElementById('barraProgresso');
var textoProgresso = document.getElementById('textoProgresso');
var botaoSom = document.getElementById('btnSom');
var botaoPausar = document.getElementById('btnPausar');
var formRanking = document.getElementById('formRanking');
var campoNome = document.getElementById('nomeJogador');
var mensagemRanking = document.getElementById('msgRanking');

var jogo = {
    estado: 'carregando',
    imagens: {},
    audio: new ControleSom(),
    pontos: 0,
    nivel: 1,
    tempoVivo: 0,
    velocidadeJogo: 1,
    nave: null,
    ceu: null,
    fundos: [],
    avisoNivel: 0,
    tempoInimigo: 0,
    tempoPowerUp: 0,
    tempoFim: 0,
    rankingSalvo: false,

    carregarTudo: function () {
        var total = Object.keys(ARQUIVOS_IMAGEM).length + Object.keys(ARQUIVOS_SOM).length;
        var carregados = 0;
        var self = this;

        function umCarregado() {
            carregados++;
            var pct = Math.round(carregados / total * 100);
            barraProgresso.style.width = pct + '%';
            textoProgresso.textContent = pct + '%';
            if (carregados === total) {
                setTimeout(function () { self.mostrarMenu(); }, 400);
            }
        }

        Object.keys(ARQUIVOS_IMAGEM).forEach(function (nome) {
            var img = new Image();
            img.onload = umCarregado;
            img.onerror = function () {
                textoProgresso.textContent = 'Erro ao carregar ' + ARQUIVOS_IMAGEM[nome];
            };
            img.src = ARQUIVOS_IMAGEM[nome];
            self.imagens[nome] = img;
        });
        Object.keys(ARQUIVOS_SOM).forEach(function (nome) {
            self.audio.carregar(nome, ARQUIVOS_SOM[nome], umCarregado);
        });
    },

    mostrarTela: function (nome) {
        Object.keys(telas).forEach(function (t) {
            telas[t].hidden = (t !== nome);
        });
    },

    mostrarMenu: function () {
        animacao.desligar();
        this.audio.pausarTrilha();
        this.estado = 'menu';
        Ranking.mostrar(document.getElementById('rankingInicial'));
        this.mostrarTela('inicial');
        this.desenharCapa();
        botaoPausar.disabled = true;
        document.getElementById('btnJogar').focus();
    },

    desenharCapa: function () {
        var ceu = new Ceu(contexto, {
            estrelas: new Fundo(contexto, this.imagens.estrelas, 0),
            nuvens: new Fundo(contexto, this.imagens.nuvens, 0),
            arcoiris: new Fundo(contexto, this.imagens.arcoiris, 0)
        });
        ceu.desenhar(contexto);
        ceu.camadas.estrelas.desenhar(contexto);
        ceu.camadas.nuvens.desenhar(contexto);
        new Fundo(contexto, this.imagens.doces, 0).desenhar(contexto);
    },

    iniciarPartida: function () {
        animacao.desligar();
        animacao.limpar();
        colisor.limpar();

        this.pontos = 0;
        this.nivel = 1;
        this.tempoVivo = 0;
        this.velocidadeJogo = 1;
        this.avisoNivel = 2.5;
        this.tempoInimigo = 1.5;
        this.tempoPowerUp = 12;
        this.tempoFim = 0;
        this.rankingSalvo = false;

        var camadas = {
            estrelas: new Fundo(contexto, this.imagens.estrelas, 20),
            nuvens: new Fundo(contexto, this.imagens.nuvens, 45),
            arcoiris: new Fundo(contexto, this.imagens.arcoiris, 70),
            doces: new Fundo(contexto, this.imagens.doces, 120)
        };
        this.ceu = new Ceu(contexto, camadas);
        this.fundos = [camadas.estrelas, camadas.nuvens, camadas.arcoiris, camadas.doces];
        animacao.novoSprite(this.ceu);
        for (var i = 0; i < this.fundos.length; i++) {
            animacao.novoSprite(this.fundos[i]);
        }

        this.nave = new Nave(contexto, teclado, this.imagens.nave);
        animacao.novoSprite(this.nave);
        colisor.novoSprite(this.nave);

        animacao.novoSprite(colisor);
        animacao.novoSprite(new Painel(contexto, this.nave, this.imagens.vida));

        animacao.novoProcessamento(colisor);
        animacao.novoProcessamento(this);

        this.estado = 'jogando';
        this.mostrarTela(null);
        botaoPausar.disabled = false;
        botaoPausar.textContent = 'Pausar (Enter)';
        canvas.focus();
        this.audio.iniciarTrilha();
        animacao.ligar();
    },

    processar: function (tempo) {
        if (this.estado === 'terminando') {
            this.tempoFim -= tempo;
            if (this.tempoFim <= 0) this.mostrarFim();
            return;
        }

        this.tempoVivo += tempo;
        this.velocidadeJogo = Math.min(2.4, 1 + this.tempoVivo * 0.012);
        for (var i = 0; i < this.fundos.length; i++) {
            this.fundos[i].velocidade = this.fundos[i].velocidadeBase * this.velocidadeJogo;
        }

        var novoNivel = 1 + Math.floor(this.tempoVivo / 20);
        if (novoNivel !== this.nivel) {
            this.nivel = novoNivel;
            this.ceu.mudarTema(this.nivel);
            this.avisoNivel = 2.5;
        }
        if (this.avisoNivel > 0) this.avisoNivel -= tempo;

        this.tempoInimigo -= tempo;
        if (this.tempoInimigo <= 0) {
            this.criarInimigo();
            this.tempoInimigo = Math.max(0.3, 1.2 / this.velocidadeJogo);
        }

        this.tempoPowerUp -= tempo;
        if (this.tempoPowerUp <= 0) {
            this.criarPowerUp();
            this.tempoPowerUp = 20 + Math.random() * 6;
        }
    },

    criarInimigo: function () {
        var tipo = Math.random() < Math.min(0.4, 0.06 * this.nivel) ? 'trovao' : 'nuvem';
        var img = tipo === 'trovao' ? this.imagens.trovao : this.imagens.nuvem;
        var largura = img.width / 4 / DENSIDADE;
        var x = Math.random() * (LARGURA_JOGO - largura);

        var velocidade = (100 + Math.random() * 80) * this.velocidadeJogo;
        var inimigo = new Inimigo(contexto, img, tipo, x, velocidade);
        this.adicionarObjeto(inimigo);
    },

    criarPowerUp: function () {
        this.adicionarObjeto(new PowerUp(contexto, this.imagens.powerup));
    },

    adicionarTiro: function (tiro) {
        this.adicionarObjeto(tiro);
    },

    criarExplosao: function (cx, cy) {
        this.inserirAntesDaNave(new Explosao(contexto, this.imagens.explosao, cx, cy));
    },

    adicionarObjeto: function (objeto) {
        this.inserirAntesDaNave(objeto);
        colisor.novoSprite(objeto);
    },

    inserirAntesDaNave: function (objeto) {
        var pos = animacao.sprites.indexOf(this.nave);
        if (pos < 0) animacao.novoSprite(objeto);
        else animacao.sprites.splice(pos, 0, objeto);
    },

    excluir: function (objeto) {
        animacao.excluirSprite(objeto);
        colisor.excluirSprite(objeto);
    },

    adicionarPontos: function (pontos) {
        if (this.estado !== 'jogando') return;
        this.pontos += pontos;
    },

    alternarPausa: function () {
        if (this.estado === 'jogando') {
            this.estado = 'pausado';
            animacao.desligar();
            this.audio.pausarTrilha();
            this.mostrarTela('pausa');
            botaoPausar.textContent = 'Continuar (Enter)';
            document.getElementById('btnContinuar').focus();
        } else if (this.estado === 'pausado') {
            this.estado = 'jogando';
            this.mostrarTela(null);
            botaoPausar.textContent = 'Pausar (Enter)';
            this.audio.continuarTrilha();
            canvas.focus();
            animacao.ligar();
        }
    },

    fimDeJogo: function () {
        if (this.estado !== 'jogando') return;
        this.estado = 'terminando';
        this.tempoFim = 1.2;
        this.excluir(this.nave);
        this.audio.pausarTrilha();
        this.audio.tocar('gameover');
    },

    mostrarFim: function () {
        animacao.desligar();
        this.estado = 'fim';
        botaoPausar.disabled = true;
        document.getElementById('pontosFinais').textContent = this.pontos;

        var entra = Ranking.entraNoRanking(this.pontos);
        formRanking.hidden = !entra;
        mensagemRanking.textContent = entra
            ? 'Você entrou no Top 5! Escreva seu nome:'
            : (this.pontos > 0 ? 'Não foi dessa vez para o Top 5. Tente de novo!' : 'Derrube as nuvens para fazer pontos!');
        campoNome.value = '';
        Ranking.mostrar(document.getElementById('rankingFim'));
        this.mostrarTela('fim');
        if (entra) campoNome.focus();
        else document.getElementById('btnJogarNovamente').focus();
    },

    salvarRanking: function () {
        if (this.rankingSalvo) return;
        this.rankingSalvo = true;
        var nome = Ranking.limparNome(campoNome.value);
        Ranking.adicionar(nome, this.pontos);
        formRanking.hidden = true;
        mensagemRanking.textContent = 'Pontuação salva, ' + nome + '!';
        Ranking.mostrar(document.getElementById('rankingFim'));

        campoNome.blur();
    },

    atualizarBotaoSom: function () {
        botaoSom.textContent = this.audio.mudo ? '🔇 Som: desligado' : '🔊 Som: ligado';
        botaoSom.setAttribute('aria-pressed', String(!this.audio.mudo));
    }
};

teclado.disparou(ESPACO, function () {
    if (jogo.estado === 'jogando' && !jogo.nave.destruido) jogo.nave.atirar();
});
teclado.disparou(ENTER, function () {
    if (jogo.estado === 'jogando' || jogo.estado === 'pausado') jogo.alternarPausa();
});
teclado.disparou(TECLA_P, function () {
    if (jogo.estado === 'jogando' || jogo.estado === 'pausado') jogo.alternarPausa();
});
teclado.disparou(TECLA_H, function () {
    colisor.mostrarHitboxes = !colisor.mostrarHitboxes;
});

function clique(id, funcao) {
    document.getElementById(id).addEventListener('click', function (evento) {
        jogo.audio.tocar('clique');
        funcao(evento);
        this.blur();
    });
}
clique('btnJogar', function () { jogo.iniciarPartida(); });
clique('btnContinuar', function () { jogo.alternarPausa(); });
clique('btnSairPausa', function () { jogo.mostrarMenu(); });
clique('btnJogarNovamente', function () { jogo.iniciarPartida(); });
clique('btnMenu', function () { jogo.mostrarMenu(); });
clique('btnPausar', function () { jogo.alternarPausa(); });
clique('btnSom', function () {
    jogo.audio.alternarMudo(jogo.estado === 'jogando');
    jogo.atualizarBotaoSom();
});

formRanking.addEventListener('submit', function (evento) {
    evento.preventDefault();
    jogo.salvarRanking();
});

document.addEventListener('visibilitychange', function () {
    if (document.hidden && jogo.estado === 'jogando') jogo.alternarPausa();
});

function alternarTelaCheia() {
    if (document.fullscreenElement) {
        document.exitFullscreen();
    } else if (document.documentElement.requestFullscreen) {
        document.documentElement.requestFullscreen();
    }
}
clique('btnTelaCheia', alternarTelaCheia);
teclado.disparou(TECLA_F, function () {
    if (document.activeElement && document.activeElement.tagName === 'INPUT') return;
    alternarTelaCheia();
});

window.addEventListener('resize', function () {
    ajustarTamanho();
    ajustarResolucao();
    if (jogo.estado === 'menu') jogo.desenharCapa();
    if (jogo.estado === 'pausado' || jogo.estado === 'fim') {
        for (var i = 0; i < animacao.sprites.length; i++) animacao.sprites[i].desenhar(contexto);
    }
});

jogo.atualizarBotaoSom();
jogo.carregarTudo();
