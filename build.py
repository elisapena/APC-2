"""Gera o site "Professores em Ação" a partir de Python.

Uso:  python build.py
Saída: pasta site/ (é ela que o GitHub Pages publica).

Os exercícios vêm do arquivo exercicios.json (ao lado deste script).
"""
import json
import shutil
from html import escape
from pathlib import Path

RAIZ = Path(__file__).parent
SAIDA = RAIZ / "site"

# ---------------------------------------------------------------
# DADOS (é aqui que você edita o conteúdo do site)
# ---------------------------------------------------------------

# Menu "Conteúdos": (texto, arquivo). None = link "#"
MENU = [
    ("Introdução", "painel.html"),
    ("Variáveis", "variaveis.html"),
    ("Algoritmos", "algoritmos.html"),
    ("Strings", None),
    ("Iteração", None),
    ("Função", None),
    ("Condicionais", None),
    ("Listas e Tuplas", None),
    ("Dicionários", None),
    ("Recursividade", None),
]

# Áreas da caixa "Área específica" (na ordem em que aparecem)
AREAS = [
    "Português", "Filosofia",
    "História", "Artes",
    "Matemática", "Música",
    "Biologia", "Química",
    "Geografia", "Física",
]

# Usado só se o exercicios.json não for encontrado
EXERCICIOS = ["Exercício 1", "Exercício 2", "Exercício 3"]


def carregar_exercicios():
    """Lê exercicios.json: {conteudo: {area: [{titulo, enunciado, dica, resposta}]}}"""
    caminho = RAIZ / "exercicios.json"
    if not caminho.exists():
        print("Aviso: exercicios.json não encontrado; usando exercícios de exemplo.")
        return {}
    return json.loads(caminho.read_text(encoding="utf-8"))


EXERCICIOS_DADOS = carregar_exercicios()

# Correção por IA. O navegador manda a resposta para CORRECAO_URL (um Cloudflare Worker,
# veja corrigir.js), e o Worker é quem fala com a API da Anthropic. A chave da API
# NUNCA vai para o site. Se o Worker estiver em outro endereço, troque a URL aqui
# (ex.: "https://corretor.seu-usuario.workers.dev/api/corrigir").
# Coloque False para esconder a caixa de resposta e o botão.
CORRECAO_IA = True
CORRECAO_URL = "/api/corrigir"


def json_seguro(obj):
    """JSON para colocar dentro de <script> (o '<' é escapado para não fechar a tag)."""
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")


# Cada página: arquivo -> dados
#   exercicios:        mostra a coluna de exercícios
#   exercicios_chave:  qual parte do exercicios.json esta página usa
#   msg_areas:         mostra "Exemplos adaptados para: ..." (vem da escolha feita no painel)
#   progresso:         mostra o cartão "Continue de onde parou" + progresso geral
PAGINAS = {
    "painel.html": {
        "titulo": "Introdução",
        "exercicios": False,
        "msg_areas": False,
        "progresso": False,  # o cartão agora fica na tela inicial (index); mude para True para mostrar aqui também
        "paragrafos": [
            "Bem-vindo! Aqui você aprende lógica de programação com exemplos da sua área de ensino.",
            "Programar é dar instruções claras a um computador, passo a passo, "
            "como num plano de aula bem detalhado.",
            "Escolha um conteúdo no menu para começar e use os exercícios ao lado para praticar.",
        ],
    },
    "variaveis.html": {
        "titulo": "Variáveis",
        "exercicios": True,
        "exercicios_chave": "variaveis",
        "msg_areas": True,
        "paragrafos": [
            "Uma variável guarda um valor com um nome, por exemplo <code>nota = 8.5</code>.",
            "Depois, você usa o nome em vez de repetir o valor. "
            "Se a nota mudar, basta alterar em um só lugar.",
            'Exemplo: <code>aluno = "Ana"</code> e <code>faltas = 3</code>.',
        ],
    },
    "algoritmos.html": {
        "titulo": "Algoritmos",
        "exercicios": True,
        "exercicios_chave": "algoritmos",
        "msg_areas": True,
        "paragrafos": [
            "Um algoritmo é uma sequência de passos para resolver um problema.",
            "Exemplo: para calcular a média, some as notas e divida pela quantidade.",
        ],
    },
}

# Conteúdos que contam para o progresso (a Introdução é só boas-vindas, não conta).
# Os que ainda não têm página (arquivo None) aparecem como pontos cinza.
CONTEUDOS_PROGRESSO = [
    {"nome": nome, "arquivo": destino}
    for nome, destino in MENU
    if destino != "painel.html"
]

# ---------------------------------------------------------------
# CSS DO CARTÃO DE PROGRESSO (vira o arquivo site/progresso.css)
# Usa as mesmas cores do login.css; se o style.css já definir
# --verde, --azul etc., ele aproveita as suas.
# ---------------------------------------------------------------

CSS_PROGRESSO = """/* Professores em Ação — progresso.css
   Cartão "Continue de onde parou" + progresso geral. */

.progresso {
  max-width: 34rem;
  margin-top: 2.25rem;
  padding: 1.5rem 1.75rem 1.75rem;
  border: 1.5px dotted var(--verde, #1a6b3c);
  background: transparent;
}

.progresso__titulo {
  margin: 0;
  font-family: var(--fonte-manuscrita, "Caveat", "Segoe Print", cursive);
  font-weight: 500;
  font-size: 2.25rem;
  line-height: 1;
  color: var(--verde, #1a6b3c);
}

.progresso__onde {
  margin: 0.6rem 0 1.1rem;
  font-weight: 600;
  color: var(--azul, #0b2a9a);
}

.progresso__botao {
  display: inline-block;
  padding: 0.7rem 1.75rem;
  border-radius: 14px;
  background: var(--verde, #1a6b3c);
  color: #fff;
  font-weight: 600;
  text-decoration: none;
  transition: background 0.15s;
}

.progresso__botao:hover {
  background: var(--verde-escuro, #124d2b);
}

.progresso__botao:focus-visible {
  outline: 3px solid var(--azul, #0b2a9a);
  outline-offset: 3px;
}

/* Um ponto por conteúdo: cinza = falta, verde = visto, anel = onde parou */
.progresso__pontos {
  display: flex;
  flex-wrap: wrap;
  gap: 0.7rem;
  margin: 1.75rem 0 1.25rem;
}

.ponto {
  width: 1.1rem;
  height: 1.1rem;
  border-radius: 50%;
  background: var(--desenho, #c3cdc6);
}

.ponto--feito {
  background: var(--verde, #1a6b3c);
}

.ponto--atual {
  box-shadow: 0 0 0 3px var(--fundo, #e8e9e8), 0 0 0 5px var(--verde, #1a6b3c);
}

.progresso__rotulo {
  margin: 0 0 0.35rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--azul, #0b2a9a);
}

.progresso__barra {
  height: 0.5rem;
  border-radius: 999px;
  background: var(--desenho, #c3cdc6);
  overflow: hidden;
}

.progresso__barra span {
  display: block;
  width: 0;
  height: 100%;
  background: var(--verde, #1a6b3c);
  transition: width 0.4s;
}

.progresso__texto {
  margin: 0.5rem 0 0;
  font-size: 0.9rem;
}

.progresso__texto + .progresso__texto {
  margin-top: 0.15rem;
}

/* Na tela inicial o cartão ocupa o lugar do antigo formulário de login */
.login .progresso {
  position: relative;
  z-index: 1;
  max-width: none;
  margin-top: 0;
  padding: 2.25rem 2.5rem;
}

@media (max-width: 820px) {
  .login .progresso {
    padding: 2rem 1.5rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .progresso__botao,
  .progresso__barra span {
    transition: none;
  }
}
"""

# ---------------------------------------------------------------
# CSS DOS EXERCÍCIOS (vira o arquivo site/exercicios.css)
# ---------------------------------------------------------------

CSS_EXERCICIOS = """/* Professores em Ação — exercicios.css
   Lista de exercícios na lateral e janela de cada exercício. */

.exercicios__area {
  margin: 0 0 0.75rem;
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--azul, #0b2a9a);
}

.exercicios__lista li.feito a::after {
  content: " \\2713";
  color: var(--verde, #1a6b3c);
  font-weight: 600;
}

.exercicios__resumo {
  margin: 0.75rem 0 0;
  font-size: 0.85rem;
}

.exercicios__trocar {
  margin-top: 0.75rem;
  padding: 0;
  border: 0;
  background: none;
  color: var(--azul, #0b2a9a);
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: underline;
  cursor: pointer;
}

.dialogo--exercicio {
  width: min(40rem, calc(100% - 2rem));
}

.exercicio__area {
  margin: 0 0 0.25rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--azul, #0b2a9a);
}

.exercicio__enunciado {
  margin: 0.75rem 0 1rem;
}

.exercicio__bloco {
  margin: 0 0 1rem;
  padding: 0.75rem 1rem;
  border-left: 3px solid var(--verde, #1a6b3c);
  background: rgba(26, 107, 60, 0.06);
}

.exercicio__bloco[hidden] {
  display: none;
}

.exercicio__bloco p {
  margin: 0.25rem 0 0;
}

.exercicio__codigo {
  margin: 0.5rem 0 0;
  padding: 0.75rem 1rem;
  overflow-x: auto;
  border-radius: 8px;
  background: rgba(0, 0, 0, 0.06);
  font: 0.9rem/1.5 ui-monospace, "Cascadia Mono", Consolas, monospace;
  white-space: pre;
}

.exercicio__acoes {
  flex-wrap: wrap;
}

/* Caixa de resposta e correção por IA */
.exercicio__rotulo {
  display: block;
  margin: 0 0 0.35rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--azul, #0b2a9a);
}

.exercicio__campo {
  display: block;
  box-sizing: border-box;
  width: 100%;
  min-height: 9rem;
  margin: 0 0 0.75rem;
  padding: 0.75rem 1rem;
  border: 1.5px solid var(--verde, #1a6b3c);
  border-radius: 8px;
  background: #fff;
  color: var(--tinta, #15211a);
  font: 0.95rem/1.5 ui-monospace, "Cascadia Mono", Consolas, monospace;
  resize: vertical;
}

.exercicio__campo:focus-visible {
  outline: 3px solid var(--azul, #0b2a9a);
  outline-offset: 2px;
}

.exercicio__feedback {
  margin: 0 0 1rem;
  padding: 0.75rem 1rem;
  border-left: 3px solid var(--azul, #0b2a9a);
  background: rgba(11, 42, 154, 0.06);
  white-space: pre-wrap;
}

.exercicio__feedback[hidden] {
  display: none;
}

.exercicio__feedback--ok {
  border-left-color: var(--verde, #1a6b3c);
  background: rgba(26, 107, 60, 0.1);
}

.exercicio__feedback--ok::before {
  content: "\\2713  ";
  font-weight: 700;
  color: var(--verde, #1a6b3c);
}

.exercicio__feedback--revisar {
  border-left-color: #b26a00;
  background: rgba(178, 106, 0, 0.08);
}

.exercicio__feedback--erro {
  border-left-color: #a12a2a;
  background: rgba(161, 42, 42, 0.08);
}
"""

# ---------------------------------------------------------------
# TRECHOS DE JAVASCRIPT (o navegador ainda precisa deles)
# ---------------------------------------------------------------

# Mostra a mensagem com as áreas escolhidas
SCRIPT_MSG_AREAS = """<script>
    try {
      var areas = JSON.parse(localStorage.getItem("areas") || "[]");
      if (areas.length) {
        var p = document.getElementById("areas-escolhidas");
        p.textContent = "Exemplos adaptados para: " + areas.join(", ") + ".";
        p.hidden = false;
      }
    } catch (e) {}
  </script>"""

# Abre a caixa de áreas (menu "Variáveis" ou botão "Trocar área") e guarda a escolha.
# data-abrir-areas="variaveis.html" -> depois vai para essa página
# data-abrir-areas="aqui"           -> depois recarrega a página atual
SCRIPT_DIALOGO = """<script>
    var dialogo = document.getElementById("dialogo-area");
    var destinoAreas = "variaveis.html";

    document.querySelectorAll("[data-abrir-areas]").forEach(function (botao) {
      botao.addEventListener("click", function () {
        destinoAreas = botao.getAttribute("data-abrir-areas");
        var salvas = [];
        try { salvas = JSON.parse(localStorage.getItem("areas") || "[]"); } catch (e) {}
        dialogo.querySelectorAll("input[type=checkbox]").forEach(function (c) {
          c.checked = salvas.indexOf(c.value) !== -1;
        });
        dialogo.returnValue = "";
        dialogo.showModal();
      });
    });

    dialogo.addEventListener("close", function () {
      if (dialogo.returnValue !== "continuar") return;
      var areas = Array.from(dialogo.querySelectorAll("input:checked")).map(function (i) { return i.value; });
      try { localStorage.setItem("areas", JSON.stringify(areas)); } catch (e) {}
      if (destinoAreas === "aqui") {
        window.location.reload();
      } else {
        window.location.href = destinoAreas;
      }
    });
  </script>"""

# Em TODAS as páginas: registra que a pessoa abriu este conteúdo.
# (__ARQUIVO__ é trocado pelo nome da página na hora de gerar)
SCRIPT_REGISTRO = """<script>
    try {
      var ARQUIVO = "__ARQUIVO__";
      if (ARQUIVO !== "painel.html") {
        var visitados = JSON.parse(localStorage.getItem("visitados") || "[]");
        if (visitados.indexOf(ARQUIVO) === -1) visitados.push(ARQUIVO);
        localStorage.setItem("visitados", JSON.stringify(visitados));
        localStorage.setItem("ultimo", ARQUIVO);
      }
    } catch (e) {}
  </script>"""

# Nas páginas com exercícios: lista os exercícios da(s) área(s) escolhida(s),
# abre cada um numa janela (enunciado, dica, resposta) e guarda o que foi feito.
SCRIPT_EXERCICIOS = """<script>
    (function () {
      var CHAVE = "__CHAVE__";
      var ARQUIVO = "__ARQUIVO__";
      var DADOS = __EXERCICIOS__;
      var URL_CORRECAO = __CORRECAO_URL__;
      var COM_IA = __CORRECAO_IA__;

      function ler(nome, padrao) {
        try {
          var valor = JSON.parse(localStorage.getItem(nome));
          return valor === null ? padrao : valor;
        } catch (e) { return padrao; }
      }
      function gravar(nome, valor) {
        try { localStorage.setItem(nome, JSON.stringify(valor)); } catch (e) {}
      }

      var salvas = ler("areas", []);
      if (!Array.isArray(salvas)) salvas = [];
      var areas = salvas.filter(function (a) { return DADOS[a]; });

      var feitos = ler("exercicios_feitos", []);
      if (!Array.isArray(feitos)) feitos = [];

      var atual = null;

      var lista = document.getElementById("exercicios-lista");
      var infoArea = document.getElementById("exercicios-area");
      var resumo = document.getElementById("exercicios-resumo");
      var dlg = document.getElementById("dialogo-exercicio");
      var blocoDica = document.getElementById("ex-dica");
      var blocoResposta = document.getElementById("ex-resposta");
      var btnDica = document.getElementById("ex-dica-btn");
      var btnResposta = document.getElementById("ex-resposta-btn");
      var btnFeito = document.getElementById("ex-feito-btn");

      function idDe(area, i) { return CHAVE + "|" + area + "|" + i; }
      function ehFeito(id) { return feitos.indexOf(id) !== -1; }

      function desenhar() {
        lista.textContent = "";
        if (!areas.length) {
          infoArea.textContent = "Escolha sua área para ver os exercícios.";
          resumo.textContent = "";
          return;
        }
        infoArea.textContent = "Área: " + areas.join(", ");
        var total = 0;
        var ok = 0;
        areas.forEach(function (area) {
          DADOS[area].forEach(function (ex, i) {
            var id = idDe(area, i);
            var li = document.createElement("li");
            var link = document.createElement("a");
            link.href = "#";
            link.textContent = (areas.length > 1 ? area + " · " : "") + ex.titulo;
            link.addEventListener("click", function (e) {
              e.preventDefault();
              abrir(area, i);
            });
            if (ehFeito(id)) { li.classList.add("feito"); ok++; }
            total++;
            li.appendChild(link);
            lista.appendChild(li);
          });
        });
        resumo.textContent = ok + " de " + total + " exercícios feitos";
      }

      function atualizarBotaoFeito() {
        btnFeito.textContent = ehFeito(atual.id) ? "Feito \\u2713 (desmarcar)" : "Marcar como feito";
      }

      function abrir(area, i) {
        var ex = DADOS[area][i];
        atual = { id: idDe(area, i), area: area, ex: ex };

        document.getElementById("ex-area").textContent = area;
        document.getElementById("ex-titulo").textContent = ex.titulo;
        document.getElementById("ex-enunciado").textContent = ex.enunciado;
        document.getElementById("ex-dica-texto").textContent = ex.dica;
        document.getElementById("ex-resposta-texto").textContent = ex.resposta;

        blocoDica.hidden = true;
        blocoResposta.hidden = true;
        btnDica.textContent = "Ver dica";
        btnResposta.textContent = "Ver resposta";
        atualizarBotaoFeito();

        // Caixa de resposta: volta o rascunho que a pessoa já tinha escrito
        if (COM_IA && campoCodigo) {
          var rascunhos = ler("rascunhos", {});
          campoCodigo.value = (rascunhos && typeof rascunhos[atual.id] === "string") ? rascunhos[atual.id] : "";
          mostrarFeedback("", "");
        }

        // Guarda onde a pessoa parou (aparece no cartão da tela inicial)
        gravar("ultimo_exercicio", { arquivo: ARQUIVO, titulo: ex.titulo });
        dlg.showModal();
      }

      btnDica.addEventListener("click", function () {
        blocoDica.hidden = !blocoDica.hidden;
        btnDica.textContent = blocoDica.hidden ? "Ver dica" : "Esconder dica";
      });

      btnResposta.addEventListener("click", function () {
        blocoResposta.hidden = !blocoResposta.hidden;
        btnResposta.textContent = blocoResposta.hidden ? "Ver resposta" : "Esconder resposta";
      });

      btnFeito.addEventListener("click", function () {
        var pos = feitos.indexOf(atual.id);
        if (pos === -1) { feitos.push(atual.id); } else { feitos.splice(pos, 1); }
        gravar("exercicios_feitos", feitos);
        atualizarBotaoFeito();
        desenhar();
      });

      // ---- Correção por IA ----
      var campoCodigo = document.getElementById("ex-codigo");
      var btnCorrigir = document.getElementById("ex-corrigir-btn");
      var caixaFeedback = document.getElementById("ex-feedback");

      function mostrarFeedback(texto, tipo) {
        if (!caixaFeedback) return;
        caixaFeedback.textContent = texto;
        caixaFeedback.className = "exercicio__feedback" + (tipo ? " exercicio__feedback--" + tipo : "");
        caixaFeedback.hidden = !texto;
      }

      function marcarFeito(id) {
        if (feitos.indexOf(id) === -1) {
          feitos.push(id);
          gravar("exercicios_feitos", feitos);
        }
        desenhar();
        if (atual && atual.id === id) atualizarBotaoFeito();
      }

      if (COM_IA && campoCodigo && btnCorrigir && caixaFeedback) {
        // Guarda o que a pessoa vai digitando (não perde se fechar a janela)
        campoCodigo.addEventListener("input", function () {
          if (!atual) return;
          var rascunhos = ler("rascunhos", {});
          if (!rascunhos || typeof rascunhos !== "object" || Array.isArray(rascunhos)) rascunhos = {};
          rascunhos[atual.id] = campoCodigo.value;
          gravar("rascunhos", rascunhos);
        });

        btnCorrigir.addEventListener("click", function () {
          var codigo = campoCodigo.value.trim();
          if (!codigo) {
            mostrarFeedback("Escreva seu código na caixa acima antes de corrigir.", "revisar");
            return;
          }

          var pedido = atual;
          btnCorrigir.disabled = true;
          btnCorrigir.textContent = "Corrigindo...";
          mostrarFeedback("A IA está lendo o seu código...", "");

          var controle = new AbortController();
          var limite = setTimeout(function () { controle.abort(); }, 30000);

          fetch(URL_CORRECAO, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              conteudo: CHAVE,
              area: pedido.area,
              titulo: pedido.ex.titulo,
              enunciado: pedido.ex.enunciado,
              referencia: pedido.ex.resposta,
              codigo: codigo
            }),
            signal: controle.signal
          })
            .then(function (res) {
              return res.json().then(
                function (dados) { return { ok: res.ok, status: res.status, dados: dados }; },
                function () { return { ok: false, status: res.status, dados: null }; }
              );
            })
            .then(function (r) {
              var bom = r.ok && r.dados && typeof r.dados.feedback === "string";
              if (bom && r.dados.correto === true) marcarFeito(pedido.id);
              if (!atual || atual.id !== pedido.id) return;  // trocou de exercício enquanto esperava

              if (bom) {
                mostrarFeedback(r.dados.feedback, r.dados.correto === true ? "ok" : "revisar");
              } else if (r.status === 404 || r.status === 405) {
                mostrarFeedback("A correção por IA ainda não está ativada neste site.", "erro");
              } else if (r.status === 429) {
                mostrarFeedback("Muitos pedidos agora. Espere um pouco e tente de novo.", "erro");
              } else {
                var motivo = r.dados && typeof r.dados.erro === "string" ? r.dados.erro : "";
                mostrarFeedback(motivo || "Não foi possível corrigir agora. Tente de novo em instantes.", "erro");
              }
            })
            .catch(function (erro) {
              if (!atual || atual.id !== pedido.id) return;
              if (erro && erro.name === "AbortError") {
                mostrarFeedback("A correção demorou demais. Tente de novo.", "erro");
              } else {
                mostrarFeedback("Sem conexão com o corretor. Verifique sua internet e tente de novo.", "erro");
              }
            })
            .finally(function () {
              clearTimeout(limite);
              btnCorrigir.disabled = false;
              btnCorrigir.textContent = "Corrigir com IA";
            });
        });
      }

      desenhar();
    })();
  </script>"""

# Só na tela inicial: desenha os pontos, a barra e o botão "Continuar"
SCRIPT_PROGRESSO = """<script>
    (function () {
      var CONTEUDOS = __CONTEUDOS__;

      function ler(nome, padrao) {
        try {
          var valor = JSON.parse(localStorage.getItem(nome));
          return valor === null ? padrao : valor;
        } catch (e) { return padrao; }
      }

      var visitados = ler("visitados", []);
      var feitosEx = ler("exercicios_feitos", []);
      var ultimoEx = ler("ultimo_exercicio", null);
      var ultimo = null;
      try { ultimo = localStorage.getItem("ultimo"); } catch (e) {}

      function visto(c) { return c.arquivo && visitados.indexOf(c.arquivo) !== -1; }

      var feitos = CONTEUDOS.filter(visto).length;
      var total = CONTEUDOS.length;
      var pct = Math.round((feitos / total) * 100);

      // Pontos: um por conteúdo
      var pontos = document.getElementById("progresso-pontos");
      CONTEUDOS.forEach(function (c) {
        var ponto = document.createElement("span");
        ponto.className = "ponto";
        ponto.title = c.nome;
        if (visto(c)) ponto.classList.add("ponto--feito");
        if (c.arquivo && c.arquivo === ultimo) ponto.classList.add("ponto--atual");
        pontos.appendChild(ponto);
      });

      // Barra e textos do progresso geral
      document.getElementById("progresso-barra").style.width = pct + "%";
      document.getElementById("progresso-barra-caixa").setAttribute("aria-valuenow", pct);
      document.getElementById("progresso-texto").textContent =
        feitos + " de " + total + " conteúdos (" + pct + "%)";

      var nEx = Array.isArray(feitosEx) ? feitosEx.length : 0;
      document.getElementById("progresso-exercicios").textContent =
        nEx === 0 ? "Nenhum exercício feito ainda"
                  : nEx + (nEx === 1 ? " exercício feito" : " exercícios feitos");

      // Continue de onde parou
      var botao = document.getElementById("progresso-botao");
      var onde = document.getElementById("progresso-onde");
      var atual = CONTEUDOS.filter(function (c) { return c.arquivo && c.arquivo === ultimo; })[0];

      if (atual) {
        onde.textContent = atual.nome;
        if (ultimoEx && ultimoEx.arquivo === atual.arquivo) {
          onde.textContent += " \\u00b7 " + ultimoEx.titulo;
        }
        botao.textContent = "Continuar";
        botao.href = atual.arquivo;
      } else {
        onde.textContent = "Você ainda não começou. Que tal pelo primeiro conteúdo?";
        botao.textContent = "Começar";
        // Primeira vez: se a página tem a caixa de áreas, abre ela;
        // senão (tela inicial), o botão segue o link normalmente.
        var abrirAreas = document.getElementById("abrir-areas");
        if (abrirAreas) {
          botao.addEventListener("click", function (e) {
            e.preventDefault();
            abrirAreas.click();
          });
        }
      }
    })();
  </script>"""

# ---------------------------------------------------------------
# FUNÇÕES QUE MONTAM O HTML
# ---------------------------------------------------------------


def menu_html(arquivo_atual):
    itens = []
    for nome, destino in MENU:
        nome = escape(nome)
        if destino == "variaveis.html" and arquivo_atual != "variaveis.html":
            # "Variáveis" abre a caixa de áreas em vez de ir direto
            itens.append(
                '          <li><button class="menu__item" type="button" id="abrir-areas" '
                f'data-abrir-areas="variaveis.html">{nome}</button></li>'
            )
            continue
        href = destino or "#"
        atual = ' aria-current="page"' if destino == arquivo_atual else ""
        itens.append(f'          <li><a class="menu__item" href="{href}"{atual}>{nome}</a></li>')
    return "\n".join(itens)


def exercicios_html(com_dados):
    if com_dados:
        # A lista é montada no navegador (depende da área escolhida)
        return """
      <aside class="exercicios" aria-label="Exercícios">
        <h2 class="exercicios__titulo">Exercícios</h2>
        <p class="exercicios__area" id="exercicios-area"></p>
        <ul class="exercicios__lista" id="exercicios-lista"></ul>
        <p class="exercicios__resumo" id="exercicios-resumo"></p>
        <button class="exercicios__trocar" type="button" data-abrir-areas="aqui">Escolher ou trocar área</button>
      </aside>
"""
    itens = "\n".join(f'          <li><a href="#">{escape(e)}</a></li>' for e in EXERCICIOS)
    return f"""
      <aside class="exercicios" aria-label="Exercícios">
        <h2 class="exercicios__titulo">Exercícios</h2>
        <ul class="exercicios__lista">
{itens}
        </ul>
      </aside>
"""


def dialogo_exercicio_html():
    return """
  <!-- Janela de um exercício -->
  <dialog class="dialogo dialogo--exercicio" id="dialogo-exercicio" aria-labelledby="ex-titulo">
    <form method="dialog">
      <p class="exercicio__area" id="ex-area"></p>
      <h2 class="dialogo__titulo" id="ex-titulo"></h2>
      <p class="exercicio__enunciado" id="ex-enunciado"></p>

      <div class="exercicio__bloco" id="ex-dica" hidden>
        <strong>Dica</strong>
        <p id="ex-dica-texto"></p>
      </div>

      <div class="exercicio__bloco" id="ex-resposta" hidden>
        <strong>Resposta</strong>
        <pre class="exercicio__codigo"><code id="ex-resposta-texto"></code></pre>
      </div>

      <div class="dialogo__acoes exercicio__acoes">
        <button class="botao botao--secundario" type="button" id="ex-dica-btn">Ver dica</button>
        <button class="botao botao--secundario" type="button" id="ex-resposta-btn">Ver resposta</button>
        <button class="botao" type="button" id="ex-feito-btn">Marcar como feito</button>
        <button class="botao botao--secundario" value="fechar">Fechar</button>
      </div>
    </form>
  </dialog>
"""


def progresso_html(href_inicio="variaveis.html", nivel=3):
    # href_inicio: para onde o botão "Começar" leva quem ainda não começou
    # nivel: nível do título (h2 na tela inicial, h3 dentro de uma página)
    return f"""
        <section class="progresso" aria-labelledby="progresso-titulo">
          <h{nivel} class="progresso__titulo" id="progresso-titulo">Continue de onde parou</h{nivel}>
          <p class="progresso__onde" id="progresso-onde"></p>
          <a class="progresso__botao" id="progresso-botao" href="{href_inicio}">Continuar</a>

          <div class="progresso__pontos" id="progresso-pontos" aria-hidden="true"></div>

          <p class="progresso__rotulo">Progresso geral</p>
          <div class="progresso__barra" id="progresso-barra-caixa" role="progressbar"
               aria-label="Progresso geral" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0">
            <span id="progresso-barra"></span>
          </div>
          <p class="progresso__texto" id="progresso-texto"></p>
          <p class="progresso__texto" id="progresso-exercicios"></p>
        </section>
"""


def dialogo_html():
    opcoes = "\n".join(
        f'        <label class="opcao"><input type="checkbox" name="area" value="{escape(a)}"> {escape(a)}</label>'
        for a in AREAS
    )
    return f"""
  <!-- Seleção de área específica -->
  <dialog class="dialogo" id="dialogo-area">
    <form method="dialog">
      <h2 class="dialogo__titulo">Área específica</h2>
      <p class="dialogo__ajuda">Escolha sua área para ver exemplos adaptados.</p>
      <fieldset>
{opcoes}
      </fieldset>
      <div class="dialogo__acoes">
        <button class="botao botao--secundario" value="cancelar">Cancelar</button>
        <button class="botao" value="continuar">Continuar</button>
      </div>
    </form>
  </dialog>
"""


def pagina_html(arquivo, dados):
    titulo = dados["titulo"]
    paragrafos = "\n".join(f"          <p>{p}</p>" for p in dados["paragrafos"])
    msg = '          <p id="areas-escolhidas" hidden></p>\n' if dados["msg_areas"] else ""

    chave = dados.get("exercicios_chave")
    com_dados = bool(dados["exercicios"] and chave and chave in EXERCICIOS_DADOS)
    aside = exercicios_html(com_dados) if dados["exercicios"] else ""

    tem_progresso = dados.get("progresso", False)
    progresso = progresso_html() if tem_progresso else ""

    css_extra = ""
    if tem_progresso:
        css_extra += '\n  <link rel="stylesheet" href="progresso.css">'
    if com_dados:
        css_extra += '\n  <link rel="stylesheet" href="exercicios.css">'

    # A caixa de áreas existe em todas as páginas (menu "Variáveis" e botão "Trocar área")
    dialogos = dialogo_html()
    if com_dados:
        dialogos += dialogo_exercicio_html()

    scripts = [SCRIPT_REGISTRO.replace("__ARQUIVO__", arquivo), SCRIPT_DIALOGO]
    if dados["msg_areas"]:
        scripts.append(SCRIPT_MSG_AREAS)
    if com_dados:
        scripts.append(
            SCRIPT_EXERCICIOS
            .replace("__CHAVE__", chave)
            .replace("__ARQUIVO__", arquivo)
            .replace("__EXERCICIOS__", json_seguro(EXERCICIOS_DADOS[chave]))
        )
    if tem_progresso:
        conteudos = json.dumps(CONTEUDOS_PROGRESSO, ensure_ascii=False)
        scripts.append(SCRIPT_PROGRESSO.replace("__CONTEUDOS__", conteudos))
    scripts_html = "\n\n  ".join(scripts)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(titulo)} · Professores em Ação</title>
  <link rel="stylesheet" href="style.css">{css_extra}
</head>
<body>
  <div class="app">

    <header class="topo">
      <h1 class="topo__titulo">Professores em Ação</h1>
      <nav class="topo__acoes" aria-label="Conta">
        <a href="index.html">Início</a>
        <a href="#">Perfil</a>
      </nav>
    </header>

    <div class="corpo">

      <nav class="menu" aria-label="Conteúdos">
        <h2 class="menu__titulo">Conteúdos</h2>
        <ul class="menu__lista">
{menu_html(arquivo)}
        </ul>
      </nav>

      <main class="conteudo">
        <h2 class="conteudo__titulo">{escape(titulo)}</h2>
        <div class="conteudo__texto">
{msg}{paragrafos}
        </div>
{progresso}      </main>
{aside}
    </div>
  </div>
{dialogos}
  {scripts_html}
</body>
</html>
"""


# Pontos (x, y) do desenho de fundo da tela de login
PONTOS_FUNDO = [
    (400, 90), (440, 90), (480, 90),
    (400, 150), (440, 150),
    (400, 210), (440, 210), (480, 210), (520, 210),
]

# Modelo da tela inicial. @@PONTOS@@, @@PROGRESSO@@ e @@SCRIPT@@ são trocados na hora de gerar.
MODELO_INDEX = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Professores em Ação</title>
  <link rel="stylesheet" href="login.css">
  <link rel="stylesheet" href="progresso.css">
</head>
<body>
  <main class="login">

    <section class="boas-vindas">
      <h1 class="boas-vindas__titulo">Welcome</h1>
      <p class="boas-vindas__nome">Professores em Ação</p>
    </section>

    <!-- Espaço do "desenho de fundo": troque este SVG por sua arte -->
    <svg class="fundo" viewBox="0 0 640 300" fill="none" stroke="currentColor"
         stroke-width="6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
      <path d="M90 60c-28 0-34 14-34 36v20c0 14-8 22-24 24 16 2 24 10 24 24v20c0 22 6 36 34 36"/>
      <path d="M250 60c28 0 34 14 34 36v20c0 14 8 22 24 24-16 2-24 10-24 24v20c0 22-6 36-34 36"/>
      <path d="M130 120l-18 30 18 30M210 120l18 30-18 30"/>
      <path d="M185 112l-20 76"/>
@@PONTOS@@
    </svg>

    <!-- Cartão de progresso (no lugar do antigo login) -->
@@PROGRESSO@@

  </main>
  @@SCRIPT@@
</body>
</html>
"""


def index_html():
    pontos = "\n".join(
        f'      <circle cx="{x}" cy="{y}" r="9" fill="currentColor" stroke="none"/>'
        for x, y in PONTOS_FUNDO
    )
    conteudos = json.dumps(CONTEUDOS_PROGRESSO, ensure_ascii=False)
    return (
        MODELO_INDEX
        .replace("@@PONTOS@@", pontos)
        .replace("@@PROGRESSO@@", progresso_html(href_inicio="painel.html", nivel=2))
        .replace("@@SCRIPT@@", SCRIPT_PROGRESSO.replace("__CONTEUDOS__", conteudos))
    )


def main():
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir()

    # Páginas geradas por Python
    for arquivo, dados in PAGINAS.items():
        (SAIDA / arquivo).write_text(pagina_html(arquivo, dados), encoding="utf-8")

    # Tela inicial
    (SAIDA / "index.html").write_text(index_html(), encoding="utf-8")

    # Estilos gerados por este script
    (SAIDA / "progresso.css").write_text(CSS_PROGRESSO, encoding="utf-8")
    (SAIDA / "exercicios.css").write_text(CSS_EXERCICIOS, encoding="utf-8")

    # Arquivos que continuam como estão (estilos)
    for nome in ["style.css", "login.css"]:
        origem = RAIZ / nome
        if origem.exists():
            shutil.copy(origem, SAIDA / nome)

    print("Site gerado em", SAIDA)


if __name__ == "__main__":
    main()
