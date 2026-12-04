var CHAVE_RANKING = 'nebulosaDoce_ranking';
var TAMANHO_RANKING = 5;

var Ranking = {
    carregar: function () {
        try {
            var lista = JSON.parse(localStorage.getItem(CHAVE_RANKING));
            if (!Array.isArray(lista)) return [];

            return lista.filter(function (r) {
                return r && typeof r.nome === 'string' && typeof r.pontos === 'number';
            }).slice(0, TAMANHO_RANKING);
        } catch (erro) {
            return [];
        }
    },

    limparNome: function (nome) {
        var limpo = String(nome || '')
            .replace(/[<>&"'`]/g, '')
            .replace(/\s+/g, ' ')
            .trim()
            .slice(0, 10);
        return limpo || 'Jogador';
    },

    entraNoRanking: function (pontos) {
        if (pontos <= 0) return false;
        var lista = this.carregar();
        return lista.length < TAMANHO_RANKING || pontos > lista[lista.length - 1].pontos;
    },

    adicionar: function (nome, pontos) {
        var lista = this.carregar();
        lista.push({ nome: this.limparNome(nome), pontos: pontos, data: new Date().toLocaleDateString('pt-BR') });

        lista.sort(function (a, b) { return b.pontos - a.pontos; });
        lista = lista.slice(0, TAMANHO_RANKING);
        localStorage.setItem(CHAVE_RANKING, JSON.stringify(lista));
        return lista;
    },

    mostrar: function (elementoLista) {
        var lista = this.carregar();
        elementoLista.innerHTML = '';
        if (lista.length === 0) {
            var vazio = document.createElement('li');
            vazio.className = 'vazio';
            vazio.textContent = 'Ninguém jogou ainda. Seja a primeira pessoa!';
            elementoLista.appendChild(vazio);
            return;
        }
        lista.forEach(function (registro, i) {
            var item = document.createElement('li');
            var posicao = document.createElement('span');
            var nome = document.createElement('span');
            var pontos = document.createElement('span');
            posicao.className = 'posicao';
            nome.className = 'nome';
            pontos.className = 'pontos';
            posicao.textContent = (i + 1) + 'º';
            nome.textContent = registro.nome;
            pontos.textContent = registro.pontos;
            item.appendChild(posicao);
            item.appendChild(nome);
            item.appendChild(pontos);
            elementoLista.appendChild(item);
        });
    }
};
