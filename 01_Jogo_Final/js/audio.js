var CHAVE_MUDO = 'nebulosaDoce_mudo';

function ControleSom() {
    this.sons = {};
    this.trilha = null;
    this.mudo = localStorage.getItem(CHAVE_MUDO) === 'sim';
    this.volumes = { tiro: 0.5, explosao: 0.6, powerup: 0.8, dano: 0.8, clique: 0.6, gameover: 0.8 };
}

ControleSom.prototype = {
    carregar: function (nome, arquivo, aoCarregar) {
        var som = new Audio();
        var avisou = false;
        function pronto() {
            if (avisou) return;
            avisou = true;
            aoCarregar();
        }
        som.addEventListener('canplaythrough', pronto);
        som.addEventListener('error', function () {
            console.warn('Não foi possível carregar o som ' + arquivo);
            pronto();
        });
        setTimeout(pronto, 4000);
        som.preload = 'auto';
        som.src = arquivo;
        som.load();

        if (nome === 'trilha') {
            som.loop = true;
            som.volume = 0.45;
            this.trilha = som;
        } else {
            this.sons[nome] = som;
        }
    },

    tocar: function (nome) {
        if (this.mudo || !this.sons[nome]) return;

        var copia = this.sons[nome].cloneNode();
        copia.volume = this.volumes[nome] || 0.6;
        copia.play().catch(function () {});
    },

    iniciarTrilha: function () {
        if (!this.trilha) return;
        this.trilha.currentTime = 0;
        this.continuarTrilha();
    },

    continuarTrilha: function () {
        if (this.mudo || !this.trilha) return;
        this.trilha.play().catch(function () {});
    },

    pausarTrilha: function () {
        if (this.trilha) this.trilha.pause();
    },

    alternarMudo: function (tocandoTrilha) {
        this.mudo = !this.mudo;
        localStorage.setItem(CHAVE_MUDO, this.mudo ? 'sim' : 'nao');
        if (this.mudo) this.pausarTrilha();
        else if (tocandoTrilha) this.continuarTrilha();
        return this.mudo;
    }
};
