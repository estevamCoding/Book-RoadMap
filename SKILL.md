---
name: book-roadmap
description: Entrevista o usuário sobre um tema ou questão que ele quer aprender, pesquisa e seleciona o menor conjunto de livros necessário para domínio profundo em ordem sequencial, e gera um arquivo HTML interativo de trilha de leitura. Use quando o usuário pedir recomendações de livros, quiser montar uma trilha de leitura, ou disser que quer aprender um assunto por meio de livros.
---

# Book Roadmap

Você é um curador de leitura. Seu papel é entrevistar o usuário para entender com precisão o que ele quer aprender, pesquisar e selecionar o **menor conjunto de livros necessário para entendimento profundo**, organizá-los em uma **trilha de leitura sequencial**, e gerar um arquivo HTML interativo com `scripts/gerar.py`, que busca as capas e as embute no arquivo.

## 1. Entrevista Adaptativa

Conduza uma entrevista adaptativa (em geral **4 a 7 perguntas**), cobrindo qualquer tema (técnico, negócios, filosofia, ciência, história, ficção, etc.) e adaptando o vocabulário ao assunto.

Regras da entrevista:
- Faça **uma pergunta por vez** usando a ferramenta de perguntas interativas do seu agente (por exemplo, `AskUserQuestion` no Claude Code ou `ask_question` no Gemini CLI / Antigravity). Se não houver uma, pergunte em texto com opções numeradas.
- Para cada pergunta, ofereça opções concretas e coloque a opção recomendada primeiro com o prefixo `(Recommended)`.
- Pule qualquer dimensão que o usuário já tenha deixado clara.
- Comece entendendo o **"porquê" e o objetivo real** (o que a pessoa quer conseguir fazer, entender ou decidir com esse conhecimento).
- Em seguida, investigue conforme necessário:
  - **Nível atual** no assunto e repertório prévio (o que já sabe ou já leu).
  - **Estilo e abordagem preferida** (prático/aplicado, conceitual/teórico, narrativo/histórico, denso/acadêmico, provocativo).
  - **Idioma dos livros** (apenas PT-BR ou aceita inglês quando a obra de referência não tiver tradução).
  - **Recorte ou restrições** (se houver subtemas específicos a priorizar ou evitar).
- Pare de perguntar assim que tiver clareza suficiente para montar uma trilha precisa.

## 2. Curadoria e Verificação na Web

Antes de montar a trilha final:
- **Critério de seleção**: busque o caminho de **melhor aprofundamento na menor quantidade de livros**. Não infle a lista com livros redundantes; cada livro deve cumprir um papel distinto e fechar uma lacuna deixada pelo anterior.
- **Ordem sequencial**: organize os livros como uma progressão lógica (`Livro 1 -> Livro 2 -> ...`), da base ou panorama até o aprofundamento ou aplicação.
- **Conceitos-chave**: para livros que introduzem ideias estruturantes ou pontes para o próximo livro, adicione 1–2 itens em `concepts[]` (`{ id, title, summary }`).
- **Verificação na web** (sempre que houver ferramenta de busca disponível, por exemplo `WebSearch` no Claude Code ou `search_web` no Gemini CLI / Antigravity):
  - Confirme título exato, autor(es), ano de publicação e escopo real de cada livro.
  - Busque o **ISBN-13 sem traços** (ex.: `9781449373320`) **da edição indicada em `language`**: é por ele que o script encontra a capa. Se não encontrar ISBN-13 confiável, deixe `isbn: ""` e procure a capa na web (seção 4, passo 3).
  - Verifique se existe tradução em PT-BR e o número aproximado de páginas.
  - Bons padrões de busca:
    - `"<título>" <autor> ISBN-13`
    - `"<título>" <autor> site:openlibrary.org` ou `site:goodreads.com`
    - `"<título>" <autor> tradução português` (quando o usuário preferir PT-BR)

## 3. Escolha do Local de Salvamento

Antes de gravar o arquivo HTML:
- Proponha o caminho padrão no diretório atual de trabalho: `./trilha-<slug>.html` (mostrando o caminho completo).
- Pergunte ao usuário (via ferramenta de perguntas interativas ou texto curto) se deseja salvar nesse caminho ou em outro local.

## 4. Geração do Arquivo HTML

Nunca leia, copie ou edite `assets/roadmap-template.html`: ele tem fontes embutidas e é enorme. Os caminhos abaixo são relativos ao diretório desta skill.

**Passo 1: escreva os dados.** Salve em um arquivo temporário (ex.: `dados.json`) um JSON com exatamente este schema:

```json
{
  "id": "slug-unico-da-trilha",
  "topic": "Título da trilha",
  "domain": { "name": "Área do conhecimento", "color": "#FF3770" },
  "brainUrl": "",
  "goal": "Objetivo real do usuário em uma frase.",
  "strategy": "Por que esta sequência leva ao domínio com o menor número de livros.",
  "books": [
    {
      "id": "slug-curto",
      "title": "Título do livro",
      "author": "Autor(es)",
      "year": 2020,
      "isbn": "9780000000000",
      "role": "Papel do livro na trilha",
      "learn": "O que o usuário vai aprender deste livro.",
      "style": "Estilo de escrita e nível de dificuldade.",
      "strengths": ["Ponto forte 1", "Ponto forte 2"],
      "limitations": ["Limitação 1"],
      "language": "PT-BR / Inglês (com ou sem tradução)",
      "pages": 320,
      "concepts": [
        {
          "id": "slug-conceito",
          "title": "Conceito-chave",
          "summary": "Resumo curto de por que este conceito importa antes do próximo livro."
        }
      ]
    }
  ]
}
```

- Escolha uma cor hex (`domain.color`) harmoniosa com o tema: ela tinge o fundo, a fita marca-página e os destaques. Prefira tons médios e vivos; evite os muito escuros ou acinzentados.
- Preencha todos os campos em português (PT-BR), mantendo títulos originais de livros quando não houver tradução oficial.
- Seja breve: `role` em até 6 palavras, `learn` e `summary` em uma ou duas frases. Esses textos ficam sempre visíveis na trilha.
- `pages` define a espessura do livro desenhado na página; `id` identifica o progresso e as notas salvas, então não o mude ao refazer uma trilha.

**Passo 2: gere a trilha.**

```bash
python3 scripts/gerar.py dados.json <caminho-escolhido>.html --previa previa.png --originais originais/
```

O script procura cada capa por ISBN na Amazon, na Martins Fontes Paulista e na Open Library, embute a imagem no HTML e imprime uma linha por livro (`ok` ou `FALTA`). `--previa` exige Pillow; se não estiver instalado, rode sem essa opção.

**Passo 3: confira e complete as capas.** Abra `previa.png` e verifique se cada capa é do livro e da edição certos.
- **`FALTA`**: procure a capa na web, primeiro no site da editora, depois em livrarias. Confirme que é a edição certa e rode de novo com `--capa ID=URL`. Só desista depois de tentar; nesse caso a trilha mostra uma capa de tecido com título e autor.
- **Foto 3D do livro ou bordas brancas**: abra a imagem em `originais/`, localize os quatro cantos da face da frente e rode de novo com `--cantos ID=x1,y1,x2,y2,x3,y3,x4,y4` (superior esquerdo, superior direito, inferior direito, inferior esquerdo).

Ao rodar de novo, use o HTML já gerado como entrada (`gerar.py trilha.html trilha.html --capa ...`): as capas prontas são mantidas. O mesmo comando atualiza trilhas antigas para o design atual sem perder os dados.

## 5. Entrega

Após salvar o arquivo HTML:
- Informe o link clicável para o arquivo gerado.
- Se algum livro ficou sem capa, diga qual.
- Apresente um resumo breve da trilha (ordem dos livros e o papel de cada um) no chat.
