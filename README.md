
# Professores em Ação

Plataforma web para **professores de diferentes áreas aprenderem o básico de programação em Python**, com explicações, exemplos e exercícios adaptados à área de ensino de cada pessoa.

Projeto da Licenciatura em Computação, UnB.

**Site:** https://elisapena.github.io/APC-2/

---

## Sobre o projeto

Programação costuma ser ensinada com exemplos genéricos, distantes da realidade de quem não é da computação. Aqui a ideia é outra: a pessoa escolhe a sua área, e os exemplos e os exercícios falam dela. Um professor de História calcula a duração de um período histórico, uma professora de Biologia conta as bases de uma sequência de DNA, e um professor de Música calcula a duração de um trecho a partir do andamento.

O conteúdo é o mesmo para todos, e o contexto muda conforme a área.

## Como a plataforma funciona

1. **Escolher.** O professor seleciona o conteúdo de Computação que deseja estudar.
2. **Contextualizar.** Informa a sua área de formação para receber exemplos e exercícios relacionados.
3. **Praticar.** Escreve o código, executa na própria página e compara a sua solução com a resposta esperada.
4. **Receber apoio.** Usa a correção com IA para obter análise, dicas e explicações.

Há também uma barra de progresso e a indicação do último conteúdo visualizado, para continuar de onde parou.

## Conteúdos

| # | Conteúdo | O que se aprende |
|---|----------|------------------|
| 1 | Variáveis | Guardar valores com nome, textos e números |
| 2 | Algoritmos | Entrada, processamento e saída |
| 3 | Strings | Textos: tamanho, maiúsculas, fatiamento, substituição |
| 4 | Iteração | `for`, `while`, `range` e acumuladores |
| 5 | Função | `def`, parâmetros e `return` |
| 6 | Condicionais | `if`, `elif`, `else`, comparações e `and`/`or`/`not` |
| 7 | Listas e Tuplas | Coleções, índices, `append`, `len`, `sum` |
| 8 | Dicionários | Pares chave e valor, `.items()`, `.get()` |
| 9 | Recursividade | Caso base e caso recursivo |

## Áreas de ensino

Português, Filosofia, História, Artes, Matemática, Música, Biologia, Química, Geografia e Física.

Cada conteúdo tem 3 exercícios por área, além de um exemplo e de um trecho de introdução para cada uma.

## Principais recursos

- **Exemplos por área:** quadros com situação, código, o que aparece na tela e uma explicação.
- **Exercícios com dica:** o enunciado, a caixa de código e uma dica opcional.
- **Python no navegador:** o código roda na própria página (com [Pyodide](https://pyodide.org)), sem instalar nada e sem enviar o código a nenhum servidor. Um laço infinito é interrompido depois de 10 segundos.
- **Comparar com a resposta:** o site executa o código do aluno e o gabarito e compara o que cada um mostra na tela. Se for igual, o exercício é marcado como feito. O gabarito não é exibido.
- **Corrigir com IA:** a IA lê o código, diz o que está certo, aponta o erro e dá uma pista, sem entregar a solução completa.
- **Gerar outro exercício com IA:** cria um exercício novo da mesma área e do mesmo conteúdo, com a dificuldade subindo aos poucos. O código-resposta é executado antes de o exercício ser aceito.
- **Progresso salvo:** exercícios feitos, rascunhos, área escolhida e último conteúdo ficam guardados no navegador.

## Como o projeto é feito

O site é **estático e gerado por Python**: o `build.py` lê os arquivos JSON e escreve as páginas HTML na pasta `site/`. A parte de IA fica em um servidor separado, para que a chave da API nunca apareça no site.

```
 Navegador (GitHub Pages)  ──────►  Worker (Cloudflare, em Python)  ──────►  IA
 páginas + Python (Pyodide)         src/entry.py                             Claude (Anthropic)
                                    guarda a chave da API                    ou Workers AI
```

### Estrutura do repositório

```
.
├── build.py            gera o site (a pasta site/)
├── exercicios.json     exercícios, por conteúdo e por área
├── exemplos.json       quadros de exemplo, por página e por área
├── introducoes.json    trechos curtos de introdução, por página e por área
├── style.css           estilos gerais
├── login.css           estilos da tela inicial
├── src/
│   └── entry.py        servidor de IA (Cloudflare Python Worker)
├── wrangler.jsonc      configuração do Worker
└── .github/workflows/  publicação automática no GitHub Pages
```

## Como rodar localmente

Requisitos: Python 3.

```bash
python build.py
python -m http.server --directory site 8000
```

Depois, abra http://localhost:8000. Ao gerar o site, o `build.py` também executa a resposta de referência de cada exercício e avisa se alguma der erro ou não mostrar nada na tela.

Para testar a correção por IA em `localhost`, acrescente `http://localhost:8000` à lista `ORIGENS_PERMITIDAS` do Worker (veja abaixo) e retire depois.

## Como editar o conteúdo

Todo o conteúdo fica em arquivos JSON, e não é preciso mexer no código para acrescentar exercícios.

**`exercicios.json`**: `{ conteúdo: { área: [exercícios] } }`

```json
{
  "iteracao": {
    "Física": [
      {
        "titulo": "Tabela de queda livre",
        "enunciado": "Com g = 10 m/s², mostre a velocidade de um objeto em queda de 0 a 5 s.",
        "dica": "for t in range(0, 6):",
        "resposta": "g = 10\nfor t in range(0, 6):\n    print(f\"t = {t} s: v = {g * t} m/s\")"
      }
    ]
  }
}
```

As chaves de conteúdo são: `variaveis`, `algoritmos`, `strings`, `iteracao`, `funcao`, `condicionais`, `listas_tuplas`, `dicionarios` e `recursividade`.

A `resposta` precisa rodar sem erro, sem `input()` e mostrar algo com `print`, porque é com ela que o botão "Comparar com a resposta" funciona.

**`exemplos.json`**: `{ "pagina.html": { área: { situacao, codigo, saida, entenda } } }`

**`introducoes.json`**: `{ "pagina.html": { área: "texto curto" } }`. O que estiver entre crases vira código.

## Publicação

### Site (GitHub Pages)

A cada commit, o workflow em `.github/workflows/` roda o `build.py` e publica a pasta `site/`.

### Servidor de IA (Cloudflare Workers)

O Worker em `src/entry.py` é publicado pela Cloudflare a cada commit, usando o `wrangler.jsonc`. Ele recebe dois tipos de pedido, `corrigir` e `novo`, e responde em JSON.

No painel da Cloudflare (**Workers & Pages > apc-2 > Settings**), configure:

| Nome | Tipo | Para que serve |
|------|------|----------------|
| `ORIGENS_PERMITIDAS` | Variável de texto | Endereço do site, sem barra no fim e sem o nome do repositório. Ex.: `https://elisapena.github.io` (vários: separe por vírgula) |
| `ANTHROPIC_API_KEY` | Secret | Chave da API da Anthropic (usa o Claude) |
| `MODELO` | Variável (opcional) | Modelo do Claude. Padrão: `claude-sonnet-5-5` |
| `AI` | Binding (Workers AI) | Alternativa gratuita, usada se não houver chave da Anthropic |
| `MODELO_CF` | Variável (opcional) | Modelo do Workers AI |

O endereço do Worker deve estar em `CORRECAO_URL`, no início do `build.py`.

## Privacidade e limites

- Não há cadastro nem login. O progresso fica no `localStorage` do navegador de cada pessoa. Trocar de navegador ou limpar os dados do site apaga o progresso.
- O código só sai do navegador quando a pessoa usa **Corrigir com IA** ou **Gerar outro exercício com IA**.
- A IA pode errar. Use a correção como apoio, e não como nota.
- Cada pessoa pode gerar até 10 exercícios novos por área e conteúdo, para proteger o crédito da API.
- Não existe entrada de teclado nos exercícios: valores devem ser colocados direto em variáveis, sem `input()`.
- Na primeira execução de código, o navegador baixa o Python (alguns MB). Depois disso, ele fica guardado.

## Tecnologias

Python (geração do site e servidor de IA), HTML e CSS, JavaScript no navegador, [Pyodide](https://pyodide.org), GitHub Pages, GitHub Actions, Cloudflare Workers e a API da Anthropic (Claude).

## Créditos

Projeto desenvolvido na Licenciatura em Computação da Universidade de Brasília (UnB).
