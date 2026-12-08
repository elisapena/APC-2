"""Gera o site "Professores em Ação" a partir de Python.

Uso:  python build.py
Saída: pasta site/ (é ela que o GitHub Pages publica).

Os exercícios vêm do arquivo exercicios.json (ao lado deste script).
Os quadros de exemplo por área vêm do exemplos.json, e os trechos curtos de
introdução por área vêm do introducoes.json.
"""
import json
import shutil
from html import escape
from pathlib import Path

RAIZ = Path(__file__).parent
SRC = RAIZ / "src"
SAIDA = RAIZ / "site"


def caminho_fonte(nome, preferir_src=False):
    """Localiza um arquivo tanto na raiz quanto em src/."""
    candidatos = [SRC / nome, RAIZ / nome] if preferir_src else [RAIZ / nome, SRC / nome]
    return next((c for c in candidatos if c.exists()), candidatos[0])

# ---------------------------------------------------------------
# DADOS (é aqui que você edita o conteúdo do site)
# ---------------------------------------------------------------

# Menu "Conteúdos": (texto, arquivo). None = link "#" (conteúdo ainda sem página)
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

# Usado só se o exercicios.json não for encontrado
EXERCICIOS = ["Exercício 1", "Exercício 2", "Exercício 3"]


def carregar_exercicios():
    """Lê exercicios.json: {conteudo: {area: [{titulo, enunciado, dica, resposta}]}}"""
    caminho = caminho_fonte("exercicios.json")
    if not caminho.exists():
        print("Aviso: exercicios.json não encontrado; usando exercícios de exemplo.")
        return {}
    return json.loads(caminho.read_text(encoding="utf-8"))


EXERCICIOS_DADOS = carregar_exercicios()


def carregar_exemplos():
    """Lê exemplos.json: {pagina.html: {area: exemplo}}.

    Cada exemplo é um quadro com: situacao, codigo, saida e entenda.
    (Também vale um texto simples, com `código` entre crases.)
    """
    caminho = caminho_fonte("exemplos.json", preferir_src=True)
    if not caminho.exists():
        print("Aviso: exemplos.json não encontrado; as páginas ficam sem exemplos por área.")
        return {}
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        print(f"Aviso: exemplos.json tem erro de escrita ({erro}); as páginas ficam sem exemplos por área.")
        return {}


EXEMPLOS_DADOS = carregar_exemplos()


def carregar_introducoes():
    """Lê introducoes.json: {pagina.html: {area: texto curto}}.

    É o trecho que aparece logo abaixo da explicação geral, com o exemplo da área
    escolhida. O que estiver entre crases (`assim`) vira código.
    """
    caminho = caminho_fonte("introducoes.json", preferir_src=True)
    if not caminho.exists():
        print("Aviso: introducoes.json não encontrado; as páginas ficam sem o trecho por área.")
        return {}
    try:
        return json.loads(caminho.read_text(encoding="utf-8"))
    except json.JSONDecodeError as erro:
        print(f"Aviso: introducoes.json tem erro de escrita ({erro}); as páginas ficam sem o trecho por área.")
        return {}


INTRO_DADOS = carregar_introducoes()

# Executar o código na própria página. O Python roda dentro do navegador (Pyodide), então
# NÃO precisa de servidor nem de chave: a pessoa escreve o código, clica em "Executar" e vê a
# saída; com "Comparar com a resposta", o site compara com a saída da resposta de referência.
# Na primeira vez o navegador baixa o Python (alguns MB); depois fica guardado.
# Coloque False para esconder a caixa de código e os botões.
EXECUTAR_NO_NAVEGADOR = True
PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/"

# Correção por IA (opcional). O navegador manda a resposta para CORRECAO_URL (o Worker da Cloudflare,
# escrito em Python: veja src/entry.py), e o Worker é quem fala com a IA. A chave da API
# NUNCA vai para o site.
# >>> TROQUE a URL abaixo pelo endereço REAL do seu Worker (painel da Cloudflare >
# >>> Workers & Pages > seu Worker > Overview). Ex.: "https://apc-2.seu-usuario.workers.dev"
# Coloque False para esconder o botão "Corrigir com IA".
CORRECAO_IA = True
CORRECAO_URL = "https://apc-2.aelisapatota.workers.dev"

# Ao gerar o site, roda cada resposta de referência e avisa se alguma der erro.
# (Coloque False se o build ficar lento.)
VALIDAR_RESPOSTAS = True


def avisar_url_do_worker():
    """Avisa se a URL do Worker ainda é o texto de exemplo."""
    if CORRECAO_IA and ("NOME-DO-WORKER" in CORRECAO_URL or "SEU-USUARIO" in CORRECAO_URL):
        print(
            "ATENÇÃO: CORRECAO_URL ainda é o texto de exemplo. "
            "O botão 'Corrigir com IA' vai pedir para você colocar o endereço real do Worker."
        )


def avisar_chaves_que_faltam():
    """Avisa quando uma página pede uma parte que não existe no exercicios.json."""
    for arquivo, dados in PAGINAS.items():
        chave = dados.get("exercicios_chave")
        if chave and chave not in EXERCICIOS_DADOS:
            print(
                f"Aviso: {arquivo} usa a chave '{chave}', que não existe no exercicios.json "
                f"(chaves que existem: {', '.join(EXERCICIOS_DADOS) or 'nenhuma'}). "
                "Os exercícios dessa página NÃO vão aparecer."
            )


def avisar_exemplos_que_faltam():
    """Avisa quando uma página não tem exemplo para alguma área."""
    for arquivo, dados in PAGINAS.items():
        if not dados.get("msg_areas"):
            continue
        da_pagina = EXEMPLOS_DADOS.get(arquivo)
        if not da_pagina:
            print(f"Aviso: {arquivo} não tem exemplos no exemplos.json (a página mostra só o texto).")
            continue
        faltam = [a for a in AREAS if a not in da_pagina]
        if faltam:
            print(f"Aviso: {arquivo} sem exemplo para: {', '.join(faltam)}.")
        for area, ex in da_pagina.items():
            if isinstance(ex, dict) and not ex.get("codigo") and not ex.get("situacao"):
                print(f"Aviso: o exemplo de {arquivo} / {area} está vazio.")


def avisar_introducoes_que_faltam():
    """Avisa quando uma página não tem o trecho de introdução para alguma área."""
    for arquivo, dados in PAGINAS.items():
        if not dados.get("msg_areas"):
            continue
        da_pagina = INTRO_DADOS.get(arquivo)
        if not da_pagina:
            print(f"Aviso: {arquivo} não tem trechos no introducoes.json.")
            continue
        faltam = [a for a in AREAS if not da_pagina.get(a)]
        if faltam:
            print(f"Aviso: {arquivo} sem trecho de introdução para: {', '.join(faltam)}.")


def conferir_respostas():
    """Roda as respostas de referência das páginas ativas e conta as que dão problema."""
    import subprocess
    import sys

    chaves = sorted({d["exercicios_chave"] for d in PAGINAS.values() if d.get("exercicios_chave")})
    total = 0
    ruins = 0
    for chave in chaves:
        for area, lista in EXERCICIOS_DADOS.get(chave, {}).items():
            for numero, ex in enumerate(lista, 1):
                total += 1
                problema = ""
                try:
                    r = subprocess.run(
                        [sys.executable, "-I", "-c", ex.get("resposta", "")],
                        capture_output=True, text=True, timeout=10, stdin=subprocess.DEVNULL,
                    )
                    if r.returncode != 0:
                        linhas = r.stderr.strip().splitlines()
                        problema = "dá erro: " + (linhas[-1] if linhas else "?")
                    elif not r.stdout.strip():
                        problema = "não mostra nada na tela"
                except subprocess.TimeoutExpired:
                    problema = "demora mais de 10 segundos"
                if problema:
                    ruins += 1
                    print(f"Aviso: {chave} / {area} / exercício {numero} ({ex.get('titulo', '?')}): a resposta {problema}")
    print(f"Respostas conferidas: {total} (com problema: {ruins})")


def json_seguro(obj):
    """JSON para colocar dentro de <script> (o '<' é escapado para não fechar a tag)."""
    return json.dumps(obj, ensure_ascii=False).replace("<", "\\u003c")


# Cada página: arquivo -> dados
#   exercicios:        mostra a coluna de exercícios
#   exercicios_chave:  qual parte do exercicios.json esta página usa
#   msg_areas:         mostra "Exemplos adaptados para: ..." (vem da escolha feita no painel)
#   progresso:         mostra o cartão "Continue de onde parou" + progresso geral
#
# Os parágrafos abaixo são a explicação GERAL do conteúdo, com exemplos neutros (iguais para
# todas as áreas). O exemplo de cada área fica no introducoes.json (trecho curto, logo abaixo)
# e no exemplos.json (quadro completo, no fim da explicação).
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
            "Uma variável guarda um valor com um nome, por exemplo <code>valor = 8.5</code>.",
            "Depois, você usa o nome em vez de repetir o valor. "
            "Se o valor mudar, basta alterar em um só lugar.",
            'Textos ficam entre aspas e números não: <code>nome = "Sol"</code> e <code>quantidade = 3</code>.',
        ],
    },
    "algoritmos.html": {
        "titulo": "Algoritmos",
        "exercicios": True,
        "exercicios_chave": "algoritmos",
        "msg_areas": True,
        "paragrafos": [
            "Um algoritmo é uma sequência de passos para resolver um problema.",
            "Todo algoritmo tem três partes: a entrada (os dados), o processamento (as contas ou decisões) "
            "e a saída (o resultado que aparece na tela).",
            "Exemplo: para calcular uma média, some os valores e divida pela quantidade deles.",
        ],
    },
    "strings.html": {
        "titulo": "Strings",
        "exercicios": True,
        "exercicios_chave": "strings",
        "msg_areas": True,
        "paragrafos": [
            'Uma string é um texto. Em Python, ela fica entre aspas, por exemplo <code>palavra = "casa"</code>.',
            "Dá para juntar textos com <code>+</code>, medir o tamanho com <code>len(palavra)</code> "
            "e trocar maiúsculas e minúsculas com <code>.upper()</code> e <code>.lower()</code>.",
            "Também dá para pegar um pedaço do texto: <code>palavra[0:3]</code> devolve as 3 primeiras letras.",
        ],
    },
    "iteracao.html": {
        "titulo": "Iteração",
        "exercicios": True,
        "exercicios_chave": "iteracao",
        "msg_areas": True,
        "paragrafos": [
            "Iteração é repetir um bloco de código. Em vez de escrever a mesma coisa várias vezes, "
            "você escreve uma vez e manda o computador repetir.",
            'O <code>for</code> repete uma quantidade conhecida de vezes: <code>for i in range(3):</code> e, '
            'na linha de baixo, com recuo, <code>print("Olá")</code> mostra "Olá" 3 vezes.',
            "O <code>while</code> repete enquanto uma condição for verdadeira, como <code>while contador &lt; 5:</code>. "
            "Um acumulador guarda um total que cresce a cada volta: <code>soma = soma + valor</code>.",
        ],
    },
    "funcao.html": {
        "titulo": "Função",
        "exercicios": True,
        "exercicios_chave": "funcao",
        "msg_areas": True,
        "paragrafos": [
            "Uma função é um bloco de código com um nome: você escreve uma vez e usa quantas vezes quiser.",
            "Ela começa com <code>def</code>, recebe valores entre parênteses (os parâmetros) e devolve um resultado "
            "com <code>return</code>. Exemplo: <code>def dobro(n):</code> e, na linha de baixo, com recuo, "
            "<code>return n * 2</code>.",
            "Para usar a função, chame o nome com os valores: <code>dobro(5)</code> devolve 10.",
        ],
    },
    "condicionais.html": {
        "titulo": "Condicionais",
        "exercicios": True,
        "exercicios_chave": "condicionais",
        "msg_areas": True,
        "paragrafos": [
            "Condicionais permitem que o programa tome decisões: um trecho só é executado se uma condição for verdadeira.",
            'Exemplo: <code>if numero &gt;= 6:</code> e, na linha de baixo, com recuo, <code>print("Seis ou mais")</code>. '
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
        "exercicios_chave": "listas_tuplas",  # é assim que a parte está escrita no exercicios.json
        "msg_areas": True,
        "paragrafos": [
            "Uma lista guarda vários valores em uma só variável, em ordem: <code>numeros = [7, 8.5, 6]</code>.",
            "Cada item tem uma posição (índice) que começa em 0: <code>numeros[0]</code> é 7. "
            "Dá para acrescentar com <code>numeros.append(9)</code>, contar com <code>len(numeros)</code> "
            "e somar com <code>sum(numeros)</code>.",
            "Uma tupla parece uma lista, mas usa parênteses e não muda depois de criada: <code>ponto = (7, 9)</code>.",
        ],
    },
    "dicionarios.html": {
        "titulo": "Dicionários",
        "exercicios": True,
        "exercicios_chave": "dicionarios",
        "msg_areas": True,
        "paragrafos": [
            'Um dicionário guarda pares de chave e valor, como uma ficha: <code>ficha = {"nome": "Sol", "idade": 3}</code>.',
            'Para ler um valor, use a chave: <code>ficha["nome"]</code> devolve "Sol". '
            'Para alterar ou criar, atribua: <code>ficha["idade"] = 4</code>.',
            "Diferente da lista, você encontra o valor pelo nome da chave, e não pela posição. "
            "Dá para percorrer todos os pares com <code>ficha.items()</code>.",
        ],
    },
    "recursividade.html": {
        "titulo": "Recursividade",
        "exercicios": True,
        "exercicios_chave": "recursividade",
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
  max-height: calc(100vh - 2rem);
  overflow-y: auto;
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

/* Caixa de código, execução e correção */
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
  color: #15211a;
  caret-color: #15211a;
  font: 0.95rem/1.5 ui-monospace, "Cascadia Mono", Consolas, monospace;
  resize: vertical;
  tab-size: 4;
}

.exercicio__campo:focus-visible {
  outline: 3px solid var(--azul, #0b2a9a);
  outline-offset: 2px;
}

/* Modo escuro do sistema: caixa de código com fundo escuro e texto claro */
@media (prefers-color-scheme: dark) {
  .exercicio__campo {
    background: #0c120f;
    color: #e8f0ea;
    caret-color: #e8f0ea;
    color-scheme: dark;
  }

  .exercicio__codigo--erro {
    color: #ff9a9a;
  }
}

.exercicio__nota {
  margin: -0.4rem 0 0.75rem;
  font-size: 0.8rem;
  opacity: 0.75;
}

.exercicio__status {
  min-height: 1.2em;
  margin: 0.25rem 0 0.75rem;
  font-size: 0.85rem;
  font-style: italic;
}

.exercicio__codigo--erro {
  color: #a12a2a;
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
          c.checked = salvas[0] === c.value;
        });
        dialogo.returnValue = "";
        dialogo.showModal();
      });
    });

    // Só uma área por vez: ao marcar uma, as outras desmarcam
    dialogo.querySelectorAll("input[type=checkbox]").forEach(function (c) {
      c.addEventListener("change", function () {
        if (!c.checked) return;
        dialogo.querySelectorAll("input[type=checkbox]").forEach(function (outro) {
          if (outro !== c) outro.checked = false;
        });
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

# O Python roda dentro de um Web Worker (uma "thread" separada do navegador). Assim, se alguém
# escrever um laço infinito, a página não trava: depois de 10 segundos o worker é encerrado.
# (__PYODIDE_URL__ é trocado pelo endereço configurado em PYODIDE_URL)
WORKER_JS = r"""importScripts("__PYODIDE_URL__pyodide.js");

var py = null;
var pronto = (async function () {
  py = await loadPyodide({ indexURL: "__PYODIDE_URL__" });
  postMessage({ tipo: "pronto" });
})();
pronto.catch(function (e) {
  postMessage({ tipo: "falhou", erro: String(e && e.message ? e.message : e) });
});

onmessage = async function (ev) {
  var id = ev.data.id;
  try {
    await pronto;
  } catch (e) {
    postMessage({ tipo: "resultado", id: id, saida: "", erro: "Não foi possível preparar o Python." });
    return;
  }

  var decodificador = new TextDecoder();
  var saida = "";
  function escrever(bytes) {
    saida += decodificador.decode(bytes, { stream: true });
    return bytes.length;
  }
  py.setStdout({ write: escrever });
  py.setStderr({ write: escrever });
  py.setStdin({ stdin: function () { return null; } });  // não existe teclado: input() dá erro

  var erro = null;
  var globais = py.globals.get("dict")();  // cada execução começa do zero
  try {
    py.runPython(ev.data.codigo, { globals: globais });
  } catch (e) {
    erro = String(e && e.message ? e.message : e);
  }
  try { py.runPython("import sys\nsys.stdout.flush()\nsys.stderr.flush()"); } catch (e) {}
  globais.destroy();

  postMessage({ tipo: "resultado", id: id, saida: saida, erro: erro });
};
"""

# Nas páginas com exercícios: lista os exercícios da(s) área(s) escolhida(s),
# abre cada um numa janela (enunciado, caixa de código, dica, resposta) e guarda o que foi feito.
# (Texto "cru": as barras invertidas valem como estão, então \n e \s são do JavaScript.)
SCRIPT_EXERCICIOS = r"""<script>
    (function () {
      var CHAVE = "__CHAVE__";
      var ARQUIVO = "__ARQUIVO__";
      var URL_CORRECAO = __CORRECAO_URL__;
      var COM_IA = __CORRECAO_IA__;
      var COM_EXECUCAO = __EXECUTAR__;
      var WORKER_SRC = __WORKER_SRC__;
      var LIMITE_MS = 10000;
      var URL_NAO_CONFIGURADA = /NOME-DO-WORKER|SEU-USUARIO/.test(URL_CORRECAO);
      var DADOS = __EXERCICIOS__;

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
      var btnDica = document.getElementById("ex-dica-btn");
      var btnFeito = document.getElementById("ex-feito-btn");
      var btnNovo = document.getElementById("ex-novo-btn");
      var editor = document.getElementById("ex-editor");
      var campoCodigo = document.getElementById("ex-codigo");
      var btnExecutar = document.getElementById("ex-executar-btn");
      var btnComparar = document.getElementById("ex-comparar-btn");
      var btnCorrigir = document.getElementById("ex-corrigir-btn");
      var statusEl = document.getElementById("ex-status");
      var blocoSaida = document.getElementById("ex-saida-bloco");
      var saidaEl = document.getElementById("ex-saida");
      var caixaFeedback = document.getElementById("ex-feedback");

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
        btnFeito.textContent = ehFeito(atual.id) ? "Feito \u2713 (desmarcar)" : "Marcar como feito";
      }

      function mostrarFeedback(texto, tipo) {
        if (!caixaFeedback) return;
        caixaFeedback.textContent = texto;
        caixaFeedback.className = "exercicio__feedback" + (tipo ? " exercicio__feedback--" + tipo : "");
        caixaFeedback.hidden = !texto;
      }

      function limparResultados() {
        blocoSaida.hidden = true;
        saidaEl.textContent = "";
        saidaEl.classList.remove("exercicio__codigo--erro");
        statusEl.textContent = "";
        mostrarFeedback("", "");
      }

      function abrir(area, i) {
        var ex = DADOS[area][i];
        atual = { id: idDe(area, i), area: area, ex: ex };

        document.getElementById("ex-area").textContent = area;
        document.getElementById("ex-titulo").textContent = ex.titulo;
        document.getElementById("ex-enunciado").textContent = ex.enunciado;
        document.getElementById("ex-dica-texto").textContent = ex.dica;

        blocoDica.hidden = true;
        btnDica.textContent = "Ver dica";
        atualizarBotaoFeito();

        // Caixa de código: volta o rascunho que a pessoa já tinha escrito
        var rascunhos = ler("rascunhos", {});
        campoCodigo.value = (rascunhos && typeof rascunhos[atual.id] === "string") ? rascunhos[atual.id] : "";
        limparResultados();

        // Guarda onde a pessoa parou (aparece no cartão da tela inicial)
        gravar("ultimo_exercicio", { arquivo: ARQUIVO, titulo: ex.titulo });
        dlg.showModal();
      }

      btnDica.addEventListener("click", function () {
        blocoDica.hidden = !blocoDica.hidden;
        btnDica.textContent = blocoDica.hidden ? "Ver dica" : "Esconder dica";
      });

      btnFeito.addEventListener("click", function () {
        var pos = feitos.indexOf(atual.id);
        if (pos === -1) { feitos.push(atual.id); } else { feitos.splice(pos, 1); }
        gravar("exercicios_feitos", feitos);
        atualizarBotaoFeito();
        desenhar();
      });

      function marcarFeito(id) {
        if (feitos.indexOf(id) === -1) {
          feitos.push(id);
          gravar("exercicios_feitos", feitos);
        }
        desenhar();
        if (atual && atual.id === id) atualizarBotaoFeito();
      }

      // ---- Caixa de código ----
      var ferramentas = COM_EXECUCAO || COM_IA;
      editor.hidden = !ferramentas;
      btnExecutar.hidden = !COM_EXECUCAO;
      btnComparar.hidden = !COM_EXECUCAO;
      btnCorrigir.hidden = !COM_IA;
      btnNovo.hidden = !COM_IA;

      // Guarda o que a pessoa vai digitando (não perde se fechar a janela)
      campoCodigo.addEventListener("input", function () {
        if (!atual) return;
        var rascunhos = ler("rascunhos", {});
        if (!rascunhos || typeof rascunhos !== "object" || Array.isArray(rascunhos)) rascunhos = {};
        rascunhos[atual.id] = campoCodigo.value;
        gravar("rascunhos", rascunhos);
      });

      // A tecla Tab põe 4 espaços (recuo do Python) em vez de pular para outro botão
      campoCodigo.addEventListener("keydown", function (e) {
        if (e.key === "Tab" && !e.shiftKey && !e.ctrlKey && !e.altKey && !e.metaKey) {
          e.preventDefault();
          var ini = campoCodigo.selectionStart;
          var fim = campoCodigo.selectionEnd;
          campoCodigo.value = campoCodigo.value.slice(0, ini) + "    " + campoCodigo.value.slice(fim);
          campoCodigo.selectionStart = campoCodigo.selectionEnd = ini + 4;
          campoCodigo.dispatchEvent(new Event("input"));
        }
      });

      function ocupado(sim, texto) {
        [btnExecutar, btnComparar, btnCorrigir, btnNovo].forEach(function (b) {
          if (b) b.disabled = sim;
        });
        statusEl.textContent = sim ? texto : "";
      }

      // ---- Python no navegador (Pyodide, dentro de um Web Worker) ----
      var worker = null;
      var pronto = null;      // promessa: resolvida quando o Python terminou de carregar
      var carregado = false;
      var seq = 0;
      var esperando = {};     // id do pedido -> função que recebe o resultado

      function reiniciarPython() {
        if (worker) { try { worker.terminate(); } catch (e) {} }
        worker = null;
        pronto = null;
        carregado = false;
        esperando = {};
      }

      function iniciarPython() {
        if (pronto) return pronto;
        var minha = new Promise(function (resolve, reject) {
          var relogioCarga = setTimeout(function () { reject(new Error("demorou")); }, 90000);
          try {
            var endereco = URL.createObjectURL(new Blob([WORKER_SRC], { type: "text/javascript" }));
            worker = new Worker(endereco);
          } catch (e) { clearTimeout(relogioCarga); reject(e); return; }
          worker.onmessage = function (ev) {
            var m = ev.data || {};
            if (m.tipo === "pronto") { clearTimeout(relogioCarga); carregado = true; resolve(); }
            else if (m.tipo === "falhou") { clearTimeout(relogioCarga); reject(new Error(m.erro)); }
            else if (m.tipo === "resultado" && esperando[m.id]) {
              var f = esperando[m.id];
              delete esperando[m.id];
              f(m);
            }
          };
          worker.onerror = function () { clearTimeout(relogioCarga); reject(new Error("worker")); };
        });
        pronto = minha;
        minha.catch(function () { if (pronto === minha) reiniciarPython(); });
        return minha;
      }

      function rodar(codigo) {
        return iniciarPython().then(function () {
          return new Promise(function (resolve) {
            var id = ++seq;
            var relogio = setTimeout(function () {
              delete esperando[id];
              reiniciarPython();
              resolve({ saida: "", erro: null, demorou: true });
            }, LIMITE_MS);
            esperando[id] = function (m) { clearTimeout(relogio); resolve(m); };
            worker.postMessage({ id: id, codigo: codigo });
          });
        });
      }

      // Esconde os trechos internos do Python e deixa só o que ajuda: a linha e o tipo do erro
      function resumirErro(msg) {
        var linhas = String(msg).replace(/\s+$/, "").split("\n");
        var saida = [];
        var pulando = false;
        for (var i = 0; i < linhas.length; i++) {
          var l = linhas[i];
          if (/^Traceback \(most recent call last\):/.test(l)) continue;
          if (/^\s*File "\/lib\//.test(l)) { pulando = true; continue; }
          if (pulando) {
            if (/^\s*File "/.test(l)) { pulando = false; }
            else if (/^\s/.test(l)) { continue; }
            else { pulando = false; }
          }
          saida.push(l);
        }
        return saida.join("\n").replace(/^\s*File "<exec>", line (\d+)(, in \S+)?/gm, function (_, n, resto) {
          var dentro = resto ? resto.replace(/^, in /, "") : "";
          return "Linha " + n + (dentro && dentro !== "<module>" ? " (dentro de " + dentro + ")" : "");
        });
      }

      function textoDoResultado(r) {
        var partes = [];
        var saida = (r.saida || "").replace(/\s+$/, "");
        if (saida) partes.push(saida);
        if (r.erro) {
          var erro = resumirErro(r.erro);
          if (/EOFError/.test(erro)) {
            erro += "\nDica: aqui não dá para digitar valores com input(). Coloque os valores direto em variáveis.";
          }
          partes.push(erro);
        }
        if (!partes.length) return "(O código não mostrou nada na tela. Use print() para ver os resultados.)";
        return partes.join("\n");
      }

      function normalizar(texto) {
        return String(texto || "").split("\n").map(function (l) { return l.replace(/\s+$/, ""); }).join("\n").trim();
      }

      function mostrarSaida(texto, ehErro) {
        blocoSaida.hidden = false;
        saidaEl.textContent = texto;
        saidaEl.classList.toggle("exercicio__codigo--erro", !!ehErro);
      }

      function mensagemFalhaPython(erro) {
        return "Não foi possível carregar o Python agora. Verifique a internet e tente de novo.";
      }

      function precisaDeCodigo() {
        if (campoCodigo.value.trim()) return false;
        mostrarFeedback("Escreva seu código na caixa acima antes de continuar.", "revisar");
        return true;
      }

      var TEXTO_DEMOROU = "O código demorou mais de 10 segundos e foi interrompido. Confira se há um laço que nunca termina.";

      campoCodigo.addEventListener("focus", function () {
        // Começa a baixar o Python em segundo plano assim que a pessoa clica na caixa
        if (COM_EXECUCAO && !pronto) iniciarPython().catch(function () {});
      });

      btnExecutar.addEventListener("click", function () {
        if (precisaDeCodigo()) return;
        var pedido = atual;
        limparResultados();
        ocupado(true, carregado ? "Executando..." : "Preparando o Python (só na primeira vez; pode levar alguns segundos)...");
        rodar(campoCodigo.value).then(function (r) {
          if (!atual || atual.id !== pedido.id) return;
          if (r.demorou) { mostrarSaida(TEXTO_DEMOROU, true); return; }
          mostrarSaida(textoDoResultado(r), !!r.erro);
        }).catch(function (e) {
          if (!atual || atual.id !== pedido.id) return;
          mostrarFeedback(mensagemFalhaPython(e), "erro");
        }).finally(function () { ocupado(false); });
      });

      btnComparar.addEventListener("click", function () {
        if (precisaDeCodigo()) return;
        var pedido = atual;
        limparResultados();
        ocupado(true, carregado ? "Comparando..." : "Preparando o Python (só na primeira vez; pode levar alguns segundos)...");
        rodar(campoCodigo.value).then(function (meu) {
          if (meu.demorou || meu.erro) return { meu: meu, ref: null };
          return rodar(pedido.ex.resposta).then(function (ref) { return { meu: meu, ref: ref }; });
        }).then(function (r) {
          if (!atual || atual.id !== pedido.id) return;
          if (r.meu.demorou) { mostrarSaida(TEXTO_DEMOROU, true); return; }
          mostrarSaida(textoDoResultado(r.meu), !!r.meu.erro);
          if (r.meu.erro) {
            mostrarFeedback("Seu código deu erro. Leia a mensagem acima: ela diz a linha e o que aconteceu.", "erro");
            return;
          }
          var esperada = normalizar(r.ref.saida);
          if (normalizar(r.meu.saida) === esperada) {
            marcarFeito(pedido.id);
            mostrarFeedback("Muito bem! Seu resultado está correto. Exercício marcado como feito!", "ok");
          } else {
            mostrarFeedback(
              "Seu resultado está diferente do esperado. Revise o código e tente novamente. A comparação não revela o gabarito.",
              "revisar"
            );
          }
        }).catch(function (e) {
          if (!atual || atual.id !== pedido.id) return;
          mostrarFeedback(mensagemFalhaPython(e), "erro");
        }).finally(function () { ocupado(false); });
      });

      // ---- Geração de um novo exercício com IA ----
      if (COM_IA && btnNovo) {
        btnNovo.addEventListener("click", function () {
          if (URL_NAO_CONFIGURADA) {
            mostrarFeedback("Falta configurar o endereço do Worker. Confira CORRECAO_URL no build.py.", "erro");
            return;
          }

          var pedido = atual;
          ocupado(true, "Criando um novo exercício para " + pedido.area + "...");
          mostrarFeedback("A IA está preparando uma nova atividade...", "");

          var controle = new AbortController();
          var limite = setTimeout(function () { controle.abort(); }, 45000);

          fetch(URL_CORRECAO, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              acao: "novo",
              conteudo: CHAVE,
              area: pedido.area,
              anterior: pedido.ex.titulo + ": " + pedido.ex.enunciado,
              nivel: 1
            }),
            signal: controle.signal
          })
            .then(function (res) {
              return res.json().then(function (dados) {
                if (!res.ok) throw new Error((dados && dados.erro) || "Não foi possível gerar o exercício.");
                return dados;
              });
            })
            .then(function (dados) {
              if (!dados.exercicio) throw new Error("A IA não devolveu um exercício válido.");
              var ex = dados.exercicio;
              ["titulo", "enunciado", "dica", "resposta"].forEach(function (campo) {
                if (typeof ex[campo] !== "string" || !ex[campo].trim()) {
                  throw new Error("O exercício gerado veio incompleto. Tente novamente.");
                }
              });

              DADOS[pedido.area].push({
                titulo: ex.titulo.trim(),
                enunciado: ex.enunciado.trim(),
                dica: ex.dica.trim(),
                resposta: ex.resposta.trim()
              });
              desenhar();
              abrir(pedido.area, DADOS[pedido.area].length - 1);
            })
            .catch(function (erro) {
              if (erro && erro.name === "AbortError") {
                mostrarFeedback("A geração demorou demais. Tente novamente.", "erro");
              } else {
                mostrarFeedback(
                  (erro && erro.message) || "Não foi possível gerar um exercício agora. Tente novamente.",
                  "erro"
                );
              }
            })
            .finally(function () {
              clearTimeout(limite);
              ocupado(false);
            });
        });
      }

      // ---- Correção por IA (opcional) ----
      if (COM_IA) {
        btnCorrigir.addEventListener("click", function () {
          var codigo = campoCodigo.value.trim();
          if (!codigo) {
            mostrarFeedback("Escreva seu código na caixa acima antes de corrigir.", "revisar");
            return;
          }
          if (URL_NAO_CONFIGURADA) {
            mostrarFeedback(
              "Falta configurar o endereço do corretor. No build.py, troque CORRECAO_URL pelo endereço do seu " +
              "Worker (Cloudflare > Workers & Pages > seu Worker > Overview).",
              "erro"
            );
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
              acao: "corrigir",
              conteudo: CHAVE,
              area: pedido.area,
              titulo: pedido.ex.titulo,
              enunciado: pedido.ex.enunciado,
              gabarito: pedido.ex.resposta,
              resposta: codigo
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
              var certo = bom && r.dados.veredito === "correta";
              if (certo) marcarFeito(pedido.id);
              if (!atual || atual.id !== pedido.id) return;  // trocou de exercício enquanto esperava

              if (bom) {
                mostrarFeedback(r.dados.feedback, certo ? "ok" : "revisar");
              } else if (r.status === 404 || r.status === 405) {
                mostrarFeedback(
                  "O endereço respondeu, mas não é o corretor: o Worker não está rodando o arquivo src/entry.py. " +
                  "Confira o wrangler.jsonc, o deploy na Cloudflare e se CORRECAO_URL (no build.py) é só o endereço do Worker.",
                  "erro"
                );
              } else if (r.status === 403) {
                mostrarFeedback(
                  "O corretor não aceitou este site. No wrangler.jsonc, ORIGENS_PERMITIDAS precisa ser exatamente: " +
                  window.location.origin,
                  "erro"
                );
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
                mostrarFeedback(
                  "Não consegui falar com o corretor. Confira: (1) se CORRECAO_URL, no build.py, é o endereço certo do Worker; " +
                  "(2) se ORIGENS_PERMITIDAS, no wrangler.jsonc, é exatamente " + window.location.origin +
                  "; (3) se a sua internet está funcionando.",
                  "erro"
                );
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

# ---------------------------------------------------------------
# EXEMPLOS POR ÁREA (vira o arquivo site/exemplos.css)
# ---------------------------------------------------------------

CSS_EXEMPLOS = """/* Professores em Ação — exemplos.css
   Trecho de introdução por área e quadros de exemplo, um para cada área escolhida. */

/* Trecho curto logo abaixo da explicação geral */
.intro-area {
  display: grid;
  gap: 0.75rem;
  margin-top: 1.25rem;
}

.intro-area[hidden] {
  display: none;
}

.intro-area__texto {
  margin: 0;
  padding: 0.75rem 1rem;
  border-left: 3px solid var(--verde, #1a6b3c);
  background: rgba(26, 107, 60, 0.07);
}

.intro-area__texto strong {
  color: var(--verde, #1a6b3c);
}

.intro-area__texto code {
  padding: 0.05em 0.35em;
  border-radius: 4px;
  background: rgba(0, 0, 0, 0.07);
  font-size: 0.92em;
}

.exemplos {
  display: grid;
  gap: 1.5rem;
  margin-top: 2rem;
}

.exemplos__dica {
  margin: 0;
  font-size: 0.95rem;
}

.exemplos__escolher {
  padding: 0;
  border: 0;
  background: none;
  color: var(--azul, #0b2a9a);
  font: inherit;
  font-weight: 600;
  text-decoration: underline;
  cursor: pointer;
}

.exemplo {
  padding: 1.25rem 1.5rem 1.5rem;
  border: 1.5px dotted var(--verde, #1a6b3c);
  background: transparent;
}

.exemplo__area {
  margin: 0 0 0.6rem;
  font-family: var(--fonte-manuscrita, "Caveat", "Segoe Print", cursive);
  font-weight: 500;
  font-size: 1.9rem;
  line-height: 1.1;
  color: var(--verde, #1a6b3c);
}

.exemplo__situacao {
  margin: 0 0 1rem;
}

.exemplo__rotulo {
  margin: 0 0 0.3rem;
  font-size: 0.85rem;
  font-weight: 600;
  color: var(--azul, #0b2a9a);
}

.exemplo__codigo {
  margin: 0 0 1rem;
  padding: 0.75rem 1rem;
  overflow-x: auto;
  border-radius: 8px;
  background: rgba(0, 0, 0, 0.06);
  font: 0.9rem/1.55 ui-monospace, "Cascadia Mono", Consolas, monospace;
  white-space: pre;
  tab-size: 4;
}

.exemplo__codigo--saida {
  border-left: 3px solid var(--verde, #1a6b3c);
  background: rgba(26, 107, 60, 0.08);
}

.exemplo__entenda {
  margin: 0;
  padding: 0.75rem 1rem;
  border-left: 3px solid var(--azul, #0b2a9a);
  background: rgba(11, 42, 154, 0.05);
}

.exemplo__situacao code,
.exemplo__entenda code {
  padding: 0.05em 0.35em;
  border-radius: 4px;
  background: rgba(0, 0, 0, 0.07);
  font-size: 0.92em;
}
"""

# Mostra, logo abaixo da explicação geral, o trecho de cada área escolhida (guardada em "areas").
# (__INTRO__ é trocado pelo conteúdo de introducoes.json desta página)
SCRIPT_INTRO = r"""<script>
    (function () {
      var TEXTOS = __INTRO__;
      var caixa = document.getElementById("intro-area");
      if (!caixa) return;

      var areas = [];
      try { areas = JSON.parse(localStorage.getItem("areas") || "[]"); } catch (e) {}
      if (!Array.isArray(areas)) areas = [];
      areas = areas.filter(function (a) { return TEXTOS[a]; });
      if (!areas.length) return;  // sem área escolhida: some o bloco

      // Escreve um texto; o que estiver entre crases vira <code>
      function escrever(elemento, texto) {
        String(texto).split("`").forEach(function (parte, i) {
          if (i % 2 === 1) {
            var codigo = document.createElement("code");
            codigo.textContent = parte;
            elemento.appendChild(codigo);
          } else {
            elemento.appendChild(document.createTextNode(parte));
          }
        });
      }

      areas.forEach(function (area) {
        var p = document.createElement("p");
        p.className = "intro-area__texto";
        var rotulo = document.createElement("strong");
        rotulo.textContent = "Em " + area + ": ";
        p.appendChild(rotulo);
        escrever(p, TEXTOS[area]);
        caixa.appendChild(p);
      });
      caixa.hidden = false;
    })();
  </script>"""

# Mostra, na página, o exemplo de cada área escolhida (guardada em "areas").
# (__EXEMPLOS__ é trocado pelo conteúdo de exemplos.json desta página)
SCRIPT_EXEMPLOS = r"""<script>
    (function () {
      var EXEMPLOS = __EXEMPLOS__;
      var caixa = document.getElementById("exemplos-lista");
      if (!caixa) return;

      var areas = [];
      try { areas = JSON.parse(localStorage.getItem("areas") || "[]"); } catch (e) {}
      if (!Array.isArray(areas)) areas = [];
      areas = areas.filter(function (a) { return EXEMPLOS[a]; });
      if (!areas.length) return;  // sem área escolhida: fica o convite para escolher

      function criar(tag, classe, texto) {
        var el = document.createElement(tag);
        if (classe) el.className = classe;
        if (texto !== undefined) el.textContent = texto;
        return el;
      }

      // Escreve um texto; o que estiver entre crases vira <code>
      function escrever(elemento, texto) {
        String(texto).split("`").forEach(function (parte, i) {
          if (i % 2 === 1) {
            elemento.appendChild(criar("code", "", parte));
          } else {
            elemento.appendChild(document.createTextNode(parte));
          }
        });
      }

      function quadro(area, ex) {
        var sec = criar("section", "exemplo");
        sec.setAttribute("aria-label", "Exemplo para " + area);
        sec.appendChild(criar("h3", "exemplo__area", "Exemplo para " + area));

        if (typeof ex === "string") {
          var simples = criar("p", "exemplo__situacao");
          escrever(simples, ex);
          sec.appendChild(simples);
          return sec;
        }

        if (ex.situacao) {
          var s = criar("p", "exemplo__situacao");
          escrever(s, ex.situacao);
          sec.appendChild(s);
        }
        if (ex.codigo) {
          sec.appendChild(criar("p", "exemplo__rotulo", "Código"));
          var pre = criar("pre", "exemplo__codigo");
          pre.appendChild(criar("code", "", ex.codigo));
          sec.appendChild(pre);
        }
        if (ex.saida) {
          sec.appendChild(criar("p", "exemplo__rotulo", "O que aparece na tela"));
          var pre2 = criar("pre", "exemplo__codigo exemplo__codigo--saida");
          pre2.appendChild(criar("code", "", ex.saida));
          sec.appendChild(pre2);
        }
        if (ex.entenda) {
          var e = criar("p", "exemplo__entenda");
          e.appendChild(criar("strong", "", "Entenda: "));
          escrever(e, ex.entenda);
          sec.appendChild(e);
        }
        return sec;
      }

      var dica = document.getElementById("exemplos-dica");
      if (dica) dica.remove();
      areas.forEach(function (area) { caixa.appendChild(quadro(area, EXEMPLOS[area])); });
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

      <!-- Caixa de código: escreva, execute e compare com a resposta -->
      <div id="ex-editor">
        <label class="exercicio__rotulo" for="ex-codigo">Seu código (Python)</label>
        <textarea class="exercicio__campo" id="ex-codigo" rows="8" spellcheck="false"
                  autocomplete="off" autocapitalize="off" autocorrect="off"></textarea>
        <p class="exercicio__nota">A tecla Tab insere 4 espaços de recuo.</p>

        <div class="dialogo__acoes exercicio__acoes">
          <button class="botao" type="button" id="ex-executar-btn">Executar</button>
          <button class="botao botao--secundario" type="button" id="ex-comparar-btn">Comparar com a resposta</button>
          <button class="botao botao--secundario" type="button" id="ex-corrigir-btn">Corrigir com IA</button>
        </div>
        <p class="exercicio__status" id="ex-status" aria-live="polite"></p>

        <div class="exercicio__bloco" id="ex-saida-bloco" hidden>
          <strong>Saída do seu código</strong>
          <pre class="exercicio__codigo"><code id="ex-saida"></code></pre>
        </div>

        <div class="exercicio__feedback" id="ex-feedback" hidden></div>


      </div>

      <div class="exercicio__bloco" id="ex-dica" hidden>
        <strong>Dica</strong>
        <p id="ex-dica-texto"></p>
      </div>



      <div class="dialogo__acoes exercicio__acoes">
        <button class="botao botao--secundario" type="button" id="ex-dica-btn">Ver dica</button>
        <button class="botao botao--secundario" type="button" id="ex-novo-btn">Gerar outro exercício com IA</button>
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
      <p class="dialogo__ajuda">Escolha uma área para ver exemplos adaptados.</p>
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


def script_exercicios(chave, arquivo):
    """Monta o script dos exercícios trocando os marcadores __...__ pelos valores."""
    worker = WORKER_JS.replace("__PYODIDE_URL__", PYODIDE_URL)
    return (
        SCRIPT_EXERCICIOS
        .replace("__CORRECAO_URL__", json_seguro(CORRECAO_URL))
        .replace("__CORRECAO_IA__", "true" if CORRECAO_IA else "false")
        .replace("__EXECUTAR__", "true" if EXECUTAR_NO_NAVEGADOR else "false")
        .replace("__WORKER_SRC__", json_seguro(worker))
        .replace("__CHAVE__", chave)
        .replace("__ARQUIVO__", arquivo)
        .replace("__EXERCICIOS__", json_seguro(EXERCICIOS_DADOS[chave]))  # por último: é o texto mais longo
    )


def pagina_html(arquivo, dados):
    titulo = dados["titulo"]
    paragrafos = "\n".join(f"          <p>{p}</p>" for p in dados["paragrafos"])
    msg = '          <p id="areas-escolhidas" hidden></p>\n' if dados["msg_areas"] else ""

    chave = dados.get("exercicios_chave")
    com_dados = bool(dados["exercicios"] and chave and chave in EXERCICIOS_DADOS)
    aside = exercicios_html(com_dados) if dados["exercicios"] else ""

    tem_progresso = dados.get("progresso", False)
    progresso = progresso_html() if tem_progresso else ""

    # Trecho curto por área, logo abaixo da explicação geral (vem do introducoes.json)
    intro = INTRO_DADOS.get(arquivo) if dados["msg_areas"] else None
    caixa_intro = ""
    if intro:
        caixa_intro = '\n          <div class="intro-area" id="intro-area" hidden></div>'

    # Exemplos por área (vêm do exemplos.json)
    exemplos = EXEMPLOS_DADOS.get(arquivo) if dados["msg_areas"] else None
    caixa_exemplos = ""
    if exemplos:
        caixa_exemplos = """
          <div class="exemplos" id="exemplos-lista">
            <p class="exemplos__dica" id="exemplos-dica">Escolha a sua área para ver exemplos pensados para ela.
              <button class="exemplos__escolher" type="button" data-abrir-areas="aqui">Escolher área</button></p>
          </div>"""

    css_extra = ""
    if tem_progresso:
        css_extra += '\n  <link rel="stylesheet" href="progresso.css">'
    if com_dados:
        css_extra += '\n  <link rel="stylesheet" href="exercicios.css">'
    if exemplos or intro:
        css_extra += '\n  <link rel="stylesheet" href="exemplos.css">'

    # A caixa de áreas existe em todas as páginas (menu "Variáveis" e botão "Trocar área")
    dialogos = dialogo_html()
    if com_dados:
        dialogos += dialogo_exercicio_html()

    scripts = [SCRIPT_REGISTRO.replace("__ARQUIVO__", arquivo), SCRIPT_DIALOGO]
    if dados["msg_areas"]:
        scripts.append(SCRIPT_MSG_AREAS)
    if intro:
        scripts.append(SCRIPT_INTRO.replace("__INTRO__", json_seguro(intro)))
    if exemplos:
        scripts.append(SCRIPT_EXEMPLOS.replace("__EXEMPLOS__", json_seguro(exemplos)))
    if com_dados:
        scripts.append(script_exercicios(chave, arquivo))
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
{msg}{paragrafos}{caixa_intro}
        </div>{caixa_exemplos}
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
    avisar_url_do_worker()
    avisar_chaves_que_faltam()
    avisar_exemplos_que_faltam()
    avisar_introducoes_que_faltam()
    if VALIDAR_RESPOSTAS:
        conferir_respostas()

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
    (SAIDA / "exemplos.css").write_text(CSS_EXEMPLOS, encoding="utf-8")

    # Arquivos de estilo: style.css está em src/; login.css continua na raiz.
    arquivos_css = {
        "style.css": caminho_fonte("style.css", preferir_src=True),
        "login.css": caminho_fonte("login.css"),
    }
    for nome, origem in arquivos_css.items():
        if origem.exists():
            shutil.copy2(origem, SAIDA / nome)
            print(f"CSS copiado: {nome} <- {origem.relative_to(RAIZ)}")
        else:
            raise FileNotFoundError(
                f"Não encontrei {nome}. Verifique se o arquivo está na raiz ou em src/."
            )

    print("Site gerado em", SAIDA)


if __name__ == "__main__":
    main()
