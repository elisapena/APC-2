"""Gera o site "Professores em Ação" a partir de Python.

Uso:  python build.py
Saída: pasta site/ (é ela que o GitHub Pages publica).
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

# Menu "Conteúdos": (texto, arquivo)
# Clicar em qualquer conteúdo (menos Introdução) abre a caixa "Área específica"
MENU = [
    ("Introdução", "painel.html"),
    ("Variáveis", "variaveis.html"),
    ("Algoritmos", "algoritmos.html"),
    ("Strings", "strings.html"),
    ("Iteração", "iteracao.html"),
    ("Função", "funcao.html"),
    ("Condicionais", "condicionais.html"),
    ("Listas e Tuplas", "listas-tuplas.html"),
    ("Dicionários", "dicionarios.html"),
    ("Recursividade", "recursividade.html"),
]

# Áreas da caixa "Área específica" (na ordem em que aparecem)
AREAS = [
    "Português", "Filosofia",
    "História", "Artes",
    "Matemática", "Música",
    "Biologia", "Química",
    "Geografia", "Física",
]

EXERCICIOS = ["Exercício 1", "Exercício 2", "Exercício 3"]

# Endereço do servidor de IA (o worker.js publicado no Cloudflare), ex.: "https://meu-worker.meuusuario.workers.dev"
# Enquanto estiver vazio ("") o site funciona normalmente, só sem o campo "Sua resposta"
# e sem o botão "Gerar outro exercício".
API_URL = ""


def carregar_json(nome, descricao):
    """Lê um arquivo .json da raiz do repositório. Se não existir (ou não for {...}), devolve {}.

    exercicios.json: {"variaveis": {"Português": [ {titulo, enunciado, dica, resposta}, ... ], ...}, ...}
    exemplos.json:   {"variaveis": {"Português": ["texto com `código` entre crases", ...], ...}, ...}
    A chave do conteúdo é o nome do arquivo sem ".html" (ex.: "variaveis").
    """
    caminho = RAIZ / nome
    if not caminho.exists():
        print(f"Aviso: {nome} não encontrado; {descricao} não serão exibidos.")
        return {}
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if not isinstance(dados, dict):
        print(f"Aviso: {nome} não tem o formato esperado; {descricao} não serão exibidos.")
        return {}
    return dados


EXERCICIOS_DADOS = carregar_json("exercicios.json", "os exercícios")
EXEMPLOS_DADOS = carregar_json("exemplos.json", "os exemplos por área")

# Cada página: arquivo -> dados
#   exercicios: mostra a coluna de exercícios
#   msg_areas:  mostra "Exemplos adaptados para: ..." (vem da escolha feita no painel)
PAGINAS = {
    "painel.html": {
        "titulo": "Introdução",
        "exercicios": False,
        "msg_areas": False,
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
        "msg_areas": True,
        "paragrafos": [
            "Um algoritmo é uma sequência de passos para resolver um problema.",
            "Exemplo: para calcular a média, some as notas e divida pela quantidade.",
        ],
    },
    "strings.html": {
        "titulo": "Strings",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            'Uma string é um texto. Em Python, ela fica entre aspas, por exemplo <code>titulo = "Dom Casmurro"</code>.',
            "Dá para juntar textos com <code>+</code>, medir o tamanho com <code>len(titulo)</code> "
            "e trocar maiúsculas e minúsculas com <code>.upper()</code> e <code>.lower()</code>.",
            "Também dá para pegar um pedaço do texto: <code>titulo[0:3]</code> devolve as 3 primeiras letras.",
        ],
    },
    "funcao.html": {
        "titulo": "Função",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            "Uma função é um bloco de código com um nome: você escreve uma vez e usa quantas vezes quiser.",
            "Ela começa com <code>def</code>, recebe valores entre parênteses (os parâmetros) e devolve um resultado "
            "com <code>return</code>. Exemplo: <code>def dobro(n):</code> e, na linha de baixo, com recuo, "
            "<code>return n * 2</code>.",
            "Para usar a função, chame o nome com os valores: <code>dobro(5)</code> devolve 10.",
        ],
    },
    "iteracao.html": {
        "titulo": "Iteração",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            "Iteração é repetir um bloco de código. Em vez de escrever a mesma coisa várias vezes, "
            "você escreve uma vez e manda o computador repetir.",
            'O <code>for</code> repete uma quantidade conhecida de vezes: <code>for i in range(3):</code> e, '
            'na linha de baixo, com recuo, <code>print("Olá")</code> mostra "Olá" 3 vezes.',
            "O <code>while</code> repete enquanto uma condição for verdadeira, como <code>while contador &lt; 5:</code>. "
            "Um acumulador guarda um total que cresce a cada volta: <code>soma = soma + nota</code>.",
        ],
    },
    "condicionais.html": {
        "titulo": "Condicionais",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            "Condicionais permitem que o programa tome decisões: um trecho só é executado se uma condição for verdadeira.",
            'Exemplo: <code>if nota &gt;= 6:</code> e, na linha de baixo, com recuo, <code>print("Aprovado")</code>. '
            "Se a condição for falsa, o trecho é ignorado. Use <code>else:</code> para o caso contrário "
            "e <code>elif</code> para outras opções.",
            "Para comparar, use <code>==</code> (igual), <code>!=</code> (diferente), <code>&gt;</code>, <code>&lt;</code>, "
            "<code>&gt;=</code> e <code>&lt;=</code>. Para combinar condições, use <code>and</code>, "
            "<code>or</code> e <code>not</code>.",
        ],
    },
    "listas-tuplas.html": {
        "titulo": "Listas e Tuplas",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            "Uma lista guarda vários valores em uma só variável, em ordem: <code>notas = [7, 8.5, 6]</code>.",
            "Cada item tem uma posição (índice) que começa em 0: <code>notas[0]</code> é 7. "
            "Dá para acrescentar com <code>notas.append(9)</code>, contar com <code>len(notas)</code> "
            "e somar com <code>sum(notas)</code>.",
            "Uma tupla parece uma lista, mas usa parênteses e não muda depois de criada: <code>data = (7, 9, 1822)</code>.",
        ],
    },
    "dicionarios.html": {
        "titulo": "Dicionários",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            'Um dicionário guarda pares de chave e valor, como uma ficha: <code>aluno = {"nome": "Ana", "faltas": 3}</code>.',
            'Para ler um valor, use a chave: <code>aluno["nome"]</code> devolve "Ana". '
            'Para alterar ou criar, atribua: <code>aluno["faltas"] = 4</code>.',
            "Diferente da lista, você encontra o valor pelo nome da chave, e não pela posição. "
            "Dá para percorrer todos os pares com <code>aluno.items()</code>.",
        ],
    },
    "recursividade.html": {
        "titulo": "Recursividade",
        "exercicios": True,
        "msg_areas": True,
        "paragrafos": [
            "Recursividade é quando uma função chama a si mesma para resolver um problema em partes menores.",
            "Toda função recursiva precisa de um caso base (a parada) e de um caso recursivo (a chamada a si mesma). "
            "Sem o caso base, ela nunca para.",
            "Exemplo: o fatorial. <code>fatorial(4)</code> é <code>4 * fatorial(3)</code>, e assim por diante, "
            "até <code>fatorial(0)</code>, que devolve 1.",
        ],
    },
}

# Todo conteúdo do menu que ainda não tem texto ganha uma página provisória.
# Para escrever o texto de verdade, copie o modelo de "algoritmos.html" acima.
for _nome, _arquivo in MENU:
    if _arquivo not in PAGINAS:
        PAGINAS[_arquivo] = {
            "titulo": _nome,
            "exercicios": True,
            "msg_areas": True,
            "paragrafos": [f"O conteúdo de {escape(_nome)} será publicado em breve."],
        }

# ---------------------------------------------------------------
# TRECHOS DE JAVASCRIPT (o navegador ainda precisa deles)
# ---------------------------------------------------------------

# Mostra a mensagem com as áreas escolhidas
SCRIPT_MSG_AREAS = """<script>
    try {
      var areas = JSON.parse(sessionStorage.getItem("areas") || "[]");
      if (areas.length) {
        var p = document.getElementById("areas-escolhidas");
        p.textContent = "Exemplos adaptados para: " + areas.join(", ") + ".";
        p.hidden = false;
      }
    } catch (e) {}
  </script>"""

# Abre o diálogo ao clicar em um conteúdo, guarda as áreas e vai para a página escolhida
SCRIPT_DIALOGO = """<script>
    var dialogo = document.getElementById("dialogo-area");
    var destino = "";

    document.querySelectorAll("[data-destino]").forEach(function (botao) {
      botao.addEventListener("click", function () {
        destino = botao.dataset.destino;
        // marca de novo as áreas escolhidas antes
        var salvas = [];
        try { salvas = JSON.parse(sessionStorage.getItem("areas") || "[]"); } catch (e) {}
        dialogo.querySelectorAll("input").forEach(function (i) {
          i.checked = salvas.indexOf(i.value) !== -1;
        });
        dialogo.showModal();
      });
    });

    dialogo.addEventListener("close", function () {
      if (dialogo.returnValue !== "continuar") return;
      var areas = Array.from(dialogo.querySelectorAll("input:checked")).map(function (i) { return i.value; });
      try { sessionStorage.setItem("areas", JSON.stringify(areas)); } catch (e) {}
      window.location.href = destino;
    });
  </script>"""

# Mostra os exemplos de cada área escolhida (os trechos entre `crases` viram <code>)
SCRIPT_EXEMPLOS = """<script>
    (function () {
      var dadosEl = document.getElementById("dados-exemplos");
      var caixa = document.getElementById("exemplos-area");
      if (!dadosEl || !caixa) return;
      var dados = {};
      try { dados = JSON.parse(dadosEl.textContent); } catch (e) {}
      var areas = [];
      try { areas = JSON.parse(sessionStorage.getItem("areas") || "[]"); } catch (e) {}

      function paragrafo(texto) {
        var p = document.createElement("p");
        String(texto).split("`").forEach(function (parte, i) {
          if (i % 2 === 1) {
            var c = document.createElement("code");
            c.textContent = parte;
            p.appendChild(c);
          } else {
            p.appendChild(document.createTextNode(parte));
          }
        });
        return p;
      }

      areas.forEach(function (area) {
        var lista = dados[area];
        if (!Array.isArray(lista) || !lista.length) return;
        var bloco = document.createElement("div");
        bloco.className = "exemplo-area";
        var titulo = document.createElement("h3");
        titulo.className = "exemplo-area__titulo";
        titulo.textContent = "Exemplos para " + area;
        bloco.appendChild(titulo);
        lista.forEach(function (texto) { bloco.appendChild(paragrafo(texto)); });
        caixa.appendChild(bloco);
      });
      if (caixa.firstChild) caixa.hidden = false;
    })();
  </script>"""

# Ao clicar em "Exercício N", mostra o exercício N de cada área escolhida.
# Com API_URL configurada, cada exercício também tem "Sua resposta" (correção por IA) e "Gerar outro exercício".
SCRIPT_EXERCICIOS = """<script>
    (function () {
      var dadosEl = document.getElementById("dados-exercicios");
      var caixa = document.getElementById("exercicio-aberto");
      if (!dadosEl || !caixa) return;
      var dados = JSON.parse(dadosEl.textContent);
      var conteudo = caixa.dataset.conteudo;
      var tituloConteudo = caixa.dataset.titulo || conteudo;
      var apiUrl = window.API_URL || "";
      var VEREDITOS = { correta: "Correta", quase: "Quase lá", ajustar: "Precisa de ajustes" };

      function criar(tag, classe, texto) {
        var e = document.createElement(tag);
        if (classe) e.className = classe;
        if (texto) e.textContent = texto;
        return e;
      }

      function limpar(no) {
        while (no.firstChild) no.removeChild(no.firstChild);
      }

      function detalhes(rotulo, conteudoTexto, ehCodigo) {
        var d = criar("details", "exercicio__detalhes");
        d.appendChild(criar("summary", "", rotulo));
        if (ehCodigo) {
          var pre = criar("pre", "exercicio__codigo");
          pre.appendChild(criar("code", "", conteudoTexto));
          d.appendChild(pre);
        } else {
          d.appendChild(criar("p", "", conteudoTexto));
        }
        return d;
      }

      function chamarApi(corpo) {
        return fetch(apiUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(corpo)
        }).then(function (r) {
          return r.json().then(function (j) {
            if (!r.ok) throw new Error(j.erro || "erro no servidor");
            return j;
          });
        });
      }

      // Opção sem custo (sem servidor de IA): abre o Claude e copia o pedido para o professor colar lá
      function levarAoClaude(texto, aviso) {
        window.open("https://claude.ai/new", "_blank", "noopener");
        var copiado = (navigator.clipboard && navigator.clipboard.writeText)
          ? navigator.clipboard.writeText(texto).then(function () { return true; }, function () { return false; })
          : Promise.resolve(false);
        return copiado.then(function (ok) {
          limpar(aviso);
          if (ok) {
            aviso.appendChild(document.createTextNode("Copiei o pedido. Na janela do Claude que abriu, cole com Ctrl+V e envie."));
          } else {
            aviso.appendChild(document.createTextNode("Não consegui copiar sozinho. Copie o texto abaixo e cole no Claude:"));
            var caixaTexto = criar("textarea", "exercicio__campo");
            caixaTexto.readOnly = true;
            caixaTexto.rows = 6;
            caixaTexto.value = texto;
            aviso.appendChild(caixaTexto);
            caixaTexto.select();
          }
        });
      }

      function pedidoCorrecao(area, ex, resposta) {
        return "Você é um tutor de programação em Python, paciente e acolhedor. Estou aprendendo lógica de programação " +
          "como professor(a) de " + area + " (conteúdo: " + tituloConteudo + ").\\n\\n" +
          "Exercício: " + ex.titulo + "\\nEnunciado: " + ex.enunciado + "\\n\\n" +
          "Gabarito (só referência; outras soluções corretas também valem):\\n" + ex.resposta + "\\n\\n" +
          "Minha resposta:\\n" + resposta + "\\n\\n" +
          "Corrija minha resposta em português: diga se está correta, quase correta ou se precisa de ajustes; " +
          "explique em poucas frases o que está certo e onde está o erro (se houver); e dê uma pista " +
          "sem escrever o código completo.";
      }

      function pedidoNovo(area, ex, n) {
        return "Crie 1 exercício de Python sobre \\"" + tituloConteudo + "\\" para professores de " + area +
          ", iniciantes em programação. Nível " + (n + 1) + " de 3 (1 é simples, 3 é um pouco mais desafiador), " +
          "diferente do exercício \\"" + ex.titulo + "\\". Use uma situação real e correta da área, sem inventar fatos. " +
          "Entregue: título, enunciado e uma dica. Só mostre a resposta em código depois que eu tentar resolver " +
          "e te enviar a minha.";
      }

      // Campo "Sua resposta" + botão de correção (por IA no site, ou levando o pedido ao Claude)
      function montarEnvio(area, ex) {
        var envio = criar("div", "exercicio__envio");
        var rotulo = criar("label", "exercicio__rotulo", "Sua resposta (código Python)");
        var campo = criar("textarea", "exercicio__campo");
        campo.rows = 6;
        campo.spellcheck = false;
        rotulo.appendChild(campo);
        var botao = criar("button", "botao exercicio__enviar", apiUrl ? "✨ Corrigir com IA" : "✨ Pedir correção ao Claude");
        botao.type = "button";
        var retorno = criar("div", "exercicio__retorno");
        retorno.setAttribute("aria-live", "polite");

        botao.addEventListener("click", function () {
          var texto = campo.value.trim();
          if (!texto) { retorno.textContent = "Escreva sua resposta antes de enviar."; return; }
          if (!apiUrl) { levarAoClaude(pedidoCorrecao(area, ex, texto), retorno); return; }
          botao.disabled = true;
          retorno.textContent = "Corrigindo...";
          chamarApi({
            acao: "corrigir", conteudo: conteudo, area: area,
            titulo: ex.titulo, enunciado: ex.enunciado, gabarito: ex.resposta, resposta: texto
          }).then(function (r) {
            limpar(retorno);
            if (r.veredito && VEREDITOS[r.veredito]) {
              retorno.appendChild(criar("p", "exercicio__veredito exercicio__veredito--" + r.veredito, VEREDITOS[r.veredito]));
            }
            retorno.appendChild(criar("p", "exercicio__feedback", r.feedback || ""));
          }).catch(function (e) {
            retorno.textContent = "Não foi possível corrigir agora (" + e.message + "). Tente de novo.";
          }).then(function () {
            botao.disabled = false;
          });
        });

        envio.appendChild(rotulo);
        envio.appendChild(botao);
        envio.appendChild(criar("p", "exercicio__nota", apiUrl
          ? "A correção é feita por IA e pode errar: use como apoio."
          : "Sem custo: o pedido é copiado e o Claude abre em outra aba (é preciso ter uma conta no Claude). A correção pode errar: use como apoio."));
        envio.appendChild(retorno);
        return envio;
      }

      // Botão "Gerar outro exercício" (IA do site, ou levando o pedido ao Claude)
      function montarNovo(bloco, area, ex, n) {
        var acoes = criar("div", "exercicio__acoes");
        var botao = criar("button", "botao botao--secundario", apiUrl ? "✨ Gerar outro exercício com IA" : "✨ Gerar outro exercício no Claude");
        botao.type = "button";
        var aviso = criar("div", "exercicio__aviso");
        botao.addEventListener("click", function () {
          if (!apiUrl) { levarAoClaude(pedidoNovo(area, ex, n), aviso); return; }
          botao.disabled = true;
          aviso.textContent = "Gerando um novo exercício...";
          chamarApi({ acao: "novo", conteudo: conteudo, area: area, nivel: n + 1, anterior: ex.titulo })
            .then(function (r) {
              bloco.parentNode.replaceChild(montarBloco(area, r.exercicio, n, true), bloco);
            })
            .catch(function (e) {
              botao.disabled = false;
              aviso.textContent = "Não foi possível gerar agora (" + e.message + "). Tente de novo.";
            });
        });
        acoes.appendChild(botao);
        acoes.appendChild(aviso);
        return acoes;
      }

      function montarBloco(area, ex, n, geradoPorIa) {
        var bloco = criar("article", "exercicio");
        bloco.appendChild(criar("p", "exercicio__area", area + (geradoPorIa ? " · gerado por IA" : "")));
        bloco.appendChild(criar("h3", "exercicio__titulo", "Exercício " + (n + 1) + ": " + ex.titulo));
        bloco.appendChild(criar("p", "", ex.enunciado));
        bloco.appendChild(detalhes("Ver dica", ex.dica, false));
        bloco.appendChild(montarEnvio(area, ex));
        bloco.appendChild(detalhes("Ver resposta", ex.resposta, true));
        bloco.appendChild(montarNovo(bloco, area, ex, n));
        if (geradoPorIa) {
          bloco.appendChild(criar("p", "exercicio__aviso", "Exercício gerado por IA na hora: confira antes de usar."));
        }
        return bloco;
      }

      function mostrar(n) {
        var areas = [];
        try { areas = JSON.parse(sessionStorage.getItem("areas") || "[]"); } catch (e) {}
        limpar(caixa);

        var achou = false;
        areas.forEach(function (area) {
          var lista = dados[area];
          if (!lista || !lista[n]) return;
          achou = true;
          caixa.appendChild(montarBloco(area, lista[n], n, false));
        });

        if (!achou) {
          var aviso = areas.length
            ? "Este exercício ainda não está disponível para a(s) área(s) escolhida(s)."
            : "Escolha uma área no menu Conteúdos para ver exercícios adaptados.";
          caixa.appendChild(criar("p", "exercicio__aviso", aviso));
        }
        caixa.hidden = false;
      }

      document.querySelectorAll("[data-exercicio]").forEach(function (link) {
        link.addEventListener("click", function (ev) {
          ev.preventDefault();
          document.querySelectorAll("[data-exercicio]").forEach(function (l) { l.classList.remove("ativo"); });
          link.classList.add("ativo");
          mostrar(parseInt(link.dataset.exercicio, 10));
          caixa.scrollIntoView({ behavior: "smooth", block: "start" });
        });
      });
    })();
  </script>"""

# Estilos extras dos exercícios (somados ao style.css na pasta site/)
CSS_EXERCICIOS = """

/* ---- Exercícios personalizados (gerado pelo build.py) ---- */
.exercicios__lista a.ativo { font-weight: 700; }

.exemplos-area { margin-top: 1.5rem; }
.exemplo-area { border-left: 4px solid #1a6b3c; padding-left: 1rem; margin-bottom: 1rem; }
.exemplo-area__titulo { margin: 0 0 .5rem; color: #1a6b3c; }

.exercicio-aberto { margin-top: 2rem; }

.exercicio {
  background: #fff;
  border-left: 4px solid #1a6b3c;
  border-radius: 6px;
  padding: 1rem 1.25rem;
  margin-bottom: 1.25rem;
}

.exercicio__area {
  margin: 0 0 .25rem;
  font-size: .85rem;
  font-weight: 700;
  color: #1a6b3c;
  text-transform: uppercase;
  letter-spacing: .04em;
}

.exercicio__titulo { margin: 0 0 .5rem; }

.exercicio__detalhes { margin-top: .75rem; }
.exercicio__detalhes summary { cursor: pointer; font-weight: 700; color: #1a6b3c; }

.exercicio__codigo {
  background: #e8f3ec;
  border-radius: 6px;
  padding: .75rem 1rem;
  overflow-x: auto;
}

.exercicio__aviso { font-style: italic; }

.exercicio__envio { margin-top: 1rem; }
.exercicio__rotulo { display: block; font-weight: 700; }
.exercicio__campo {
  display: block;
  width: 100%;
  box-sizing: border-box;
  margin-top: .35rem;
  padding: .6rem .75rem;
  font-family: ui-monospace, Consolas, monospace;
  font-size: .95rem;
  border: 1px solid #9bb8a5;
  border-radius: 6px;
}
.exercicio__enviar { margin-top: .6rem; }
.exercicio__nota { margin: .4rem 0 0; font-size: .85rem; opacity: .75; }
.exercicio__retorno { margin-top: .75rem; }
.exercicio__feedback { margin: .35rem 0 0; white-space: pre-wrap; }
.exercicio__veredito {
  display: inline-block;
  margin: 0;
  padding: .15rem .65rem;
  border-radius: 999px;
  font-size: .9rem;
  font-weight: 700;
}
.exercicio__veredito--correta { background: #d7efe0; color: #14532d; }
.exercicio__veredito--quase { background: #fdf0c9; color: #6b4e00; }
.exercicio__veredito--ajustar { background: #fadcd9; color: #7a1f16; }
.exercicio__acoes { margin-top: 1rem; }
.exercicio .botao:disabled { opacity: .5; cursor: not-allowed; }
"""

# ---------------------------------------------------------------
# FUNÇÕES QUE MONTAM O HTML
# ---------------------------------------------------------------


def menu_html(arquivo_atual):
    itens = []
    for nome, destino in MENU:
        nome = escape(nome)
        if destino == "painel.html" or destino == arquivo_atual:
            # Introdução e a página atual são links comuns
            atual = ' aria-current="page"' if destino == arquivo_atual else ""
            itens.append(f'          <li><a class="menu__item" href="{destino}"{atual}>{nome}</a></li>')
        else:
            # Os outros conteúdos abrem a caixa "Área específica" antes
            itens.append(
                f'          <li><button class="menu__item" type="button" data-destino="{destino}">{nome}</button></li>'
            )
    return "\n".join(itens)


def exercicios_html():
    itens = "\n".join(
        f'          <li><a href="#" data-exercicio="{i}">{escape(e)}</a></li>'
        for i, e in enumerate(EXERCICIOS)
    )
    return f"""
      <aside class="exercicios" aria-label="Exercícios">
        <h2 class="exercicios__titulo">Exercícios</h2>
        <ul class="exercicios__lista">
{itens}
        </ul>
      </aside>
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
    aside = exercicios_html() if dados["exercicios"] else ""

    # Todas as páginas têm a caixa "Área específica" (os conteúdos do menu a abrem)
    dialogo = dialogo_html()

    scripts = [SCRIPT_DIALOGO]
    secao_exemplos = ""
    if dados["msg_areas"]:
        scripts.append(SCRIPT_MSG_AREAS)

        # Exemplos adaptados por área (vêm do exemplos.json)
        secao_exemplos = '          <section class="exemplos-area" id="exemplos-area" hidden></section>\n'
        chave = arquivo.removesuffix(".html")
        por_area = EXEMPLOS_DADOS.get(chave, {})
        if not isinstance(por_area, dict):
            por_area = {}
        exemplos_json = json.dumps(por_area, ensure_ascii=False).replace("</", "<\\/")
        scripts.append(f'<script id="dados-exemplos" type="application/json">{exemplos_json}</script>')
        scripts.append(SCRIPT_EXEMPLOS)

    # Espaço onde o exercício escolhido aparece + dados dos exercícios desta página
    secao_exercicio = ""
    if dados["exercicios"]:
        chave = arquivo.removesuffix(".html")
        secao_exercicio = (
            '        <section class="exercicio-aberto" id="exercicio-aberto" '
            f'data-conteudo="{escape(chave)}" data-titulo="{escape(titulo)}" hidden></section>\n'
        )
        dados_json = json.dumps(EXERCICIOS_DADOS.get(chave, {}), ensure_ascii=False)
        dados_json = dados_json.replace("</", "<\\/")  # evita fechar o <script> sem querer
        scripts.append(f'<script id="dados-exercicios" type="application/json">{dados_json}</script>')
        scripts.append(f"<script>window.API_URL = {json.dumps(API_URL)};</script>")
        scripts.append(SCRIPT_EXERCICIOS)

    scripts_html = "\n\n  ".join(scripts)

    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(titulo)} · Professores em Ação</title>
  <link rel="stylesheet" href="style.css">
</head>
<body>
  <div class="app">

    <header class="topo">
      <h1 class="topo__titulo">Professores em Ação</h1>
      <nav class="topo__acoes" aria-label="Conta">
        <a href="index.html">Sair</a>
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
{secao_exemplos}        </div>
{secao_exercicio}      </main>
{aside}
    </div>
  </div>
{dialogo}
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

# Modelo da tela de login. @@PONTOS@@ é trocado pelos círculos acima.
MODELO_INDEX = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Professores em Ação</title>
  <link rel="stylesheet" href="login.css">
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

    <form class="cartao" id="form-login">
      <h2 class="cartao__titulo">Login</h2>

      <label class="campo">
        <span class="campo__rotulo">Email</span>
        <input class="campo__entrada" type="email" name="email" autocomplete="email" required>
      </label>

      <label class="campo">
        <span class="campo__rotulo">Password</span>
        <input class="campo__entrada" type="password" name="password" autocomplete="current-password" required>
      </label>

      <button class="botao" type="submit">Login</button>

      <p class="cartao__alternativa">
        ou
        <a href="#">Sign up</a>
      </p>
    </form>

  </main>
  <script>
    // Simulação: vai direto ao painel. A autenticação real exige um serviço externo.
    document.getElementById("form-login").addEventListener("submit", function (e) {
      e.preventDefault();
      window.location.href = "painel.html";
    });
  </script>
</body>
</html>
"""


def index_html():
    pontos = "\n".join(
        f'      <circle cx="{x}" cy="{y}" r="9" fill="currentColor" stroke="none"/>'
        for x, y in PONTOS_FUNDO
    )
    return MODELO_INDEX.replace("@@PONTOS@@", pontos)


def main():
    if SAIDA.exists():
        shutil.rmtree(SAIDA)
    SAIDA.mkdir()

    # Páginas geradas por Python
    for arquivo, dados in PAGINAS.items():
        (SAIDA / arquivo).write_text(pagina_html(arquivo, dados), encoding="utf-8")

    # Tela de login
    (SAIDA / "index.html").write_text(index_html(), encoding="utf-8")

    # Arquivos que continuam como estão (estilos)
    for nome in ["style.css", "login.css"]:
        origem = RAIZ / nome
        if origem.exists():
            shutil.copy(origem, SAIDA / nome)

    # Estilos dos exercícios: somados ao style.css publicado (o original não é alterado)
    css_publicado = SAIDA / "style.css"
    if css_publicado.exists():
        with css_publicado.open("a", encoding="utf-8") as f:
            f.write(CSS_EXERCICIOS)
    else:
        css_publicado.write_text(CSS_EXERCICIOS, encoding="utf-8")

    print("Site gerado em", SAIDA)


if __name__ == "__main__":
    main()
