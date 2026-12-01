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

EXERCICIOS = ["Exercício 1", "Exercício 2", "Exercício 3"]

# Cada página: arquivo -> dados
#   exercicios: mostra a coluna de exercícios
#   msg_areas:  mostra "Exemplos adaptados para: ..." (vem da escolha feita no painel)
#   progresso:  mostra o cartão "Continue de onde parou" + progresso geral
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

# Abre o diálogo, guarda as áreas e vai para Variáveis
SCRIPT_DIALOGO = """<script>
    var dialogo = document.getElementById("dialogo-area");

    document.getElementById("abrir-areas").addEventListener("click", function () {
      dialogo.showModal();
    });

    dialogo.addEventListener("close", function () {
      if (dialogo.returnValue !== "continuar") return;
      var areas = Array.from(dialogo.querySelectorAll("input:checked")).map(function (i) { return i.value; });
      try { sessionStorage.setItem("areas", JSON.stringify(areas)); } catch (e) {}
      window.location.href = "variaveis.html";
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

# Só no painel: desenha os pontos, a barra e o botão "Continuar"
SCRIPT_PROGRESSO = """<script>
    (function () {
      var CONTEUDOS = __CONTEUDOS__;
      var visitados = [];
      var ultimo = null;
      try {
        visitados = JSON.parse(localStorage.getItem("visitados") || "[]");
        ultimo = localStorage.getItem("ultimo");
      } catch (e) {}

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

      // Barra e texto do progresso geral
      document.getElementById("progresso-barra").style.width = pct + "%";
      document.getElementById("progresso-barra-caixa").setAttribute("aria-valuenow", pct);
      document.getElementById("progresso-texto").textContent =
        feitos + " de " + total + " conteúdos (" + pct + "%)";

      // Continue de onde parou
      var botao = document.getElementById("progresso-botao");
      var onde = document.getElementById("progresso-onde");
      var atual = CONTEUDOS.filter(function (c) { return c.arquivo && c.arquivo === ultimo; })[0];

      if (atual) {
        onde.textContent = atual.nome;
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
                f'          <li><button class="menu__item" type="button" id="abrir-areas">{nome}</button></li>'
            )
            continue
        href = destino or "#"
        atual = ' aria-current="page"' if destino == arquivo_atual else ""
        itens.append(f'          <li><a class="menu__item" href="{href}"{atual}>{nome}</a></li>')
    return "\n".join(itens)


def exercicios_html():
    itens = "\n".join(f'          <li><a href="#">{escape(e)}</a></li>' for e in EXERCICIOS)
    return f"""
      <aside class="exercicios" aria-label="Exercícios">
        <h2 class="exercicios__titulo">Exercícios</h2>
        <ul class="exercicios__lista">
{itens}
        </ul>
      </aside>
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
    aside = exercicios_html() if dados["exercicios"] else ""

    tem_progresso = dados.get("progresso", False)
    progresso = progresso_html() if tem_progresso else ""
    css_progresso = '\n  <link rel="stylesheet" href="progresso.css">' if tem_progresso else ""

    # O diálogo só existe nas páginas em que "Variáveis" é um botão
    tem_dialogo = arquivo != "variaveis.html"
    dialogo = dialogo_html() if tem_dialogo else ""

    scripts = [SCRIPT_REGISTRO.replace("__ARQUIVO__", arquivo)]
    if tem_dialogo:
        scripts.append(SCRIPT_DIALOGO)
    if dados["msg_areas"]:
        scripts.append(SCRIPT_MSG_AREAS)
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
  <link rel="stylesheet" href="style.css">{css_progresso}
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

    # Tela de login
    (SAIDA / "index.html").write_text(index_html(), encoding="utf-8")

    # Estilo do cartão de progresso
    (SAIDA / "progresso.css").write_text(CSS_PROGRESSO, encoding="utf-8")

    # Arquivos que continuam como estão (estilos)
    for nome in ["style.css", "login.css"]:
        origem = RAIZ / nome
        if origem.exists():
            shutil.copy(origem, SAIDA / nome)

    print("Site gerado em", SAIDA)


if __name__ == "__main__":
    main()
