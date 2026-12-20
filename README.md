# book-roadmap

Skill para agentes de IA que entrevista você sobre qualquer tema que deseja aprender, pesquisa e seleciona o **menor conjunto de livros necessário para domínio profundo em ordem sequencial**, e gera um **arquivo HTML interativo** de trilha de leitura.

## O que a skill faz

- **Entrevista adaptativa (4 a 7 perguntas):** faz uma pergunta por vez com opções interativas, começando pelo seu objetivo real ("porquê"), passando por nível atual, estilo de leitura preferido, idioma e restrições — pulando o que já estiver claro. Funciona para qualquer assunto (técnico, negócios, filosofia, ciência, história, ficção, etc.).
- **Curadoria enxuta e sequencial:** prioriza o melhor aprofundamento na menor quantidade de livros, sem obras redundantes. Cada livro ocupa um papel distinto e fecha uma lacuna deixada pelo anterior, com conceitos-chave ramificados entre etapas quando relevante.
- **Verificação na web:** quando o agente tem ferramenta de busca web disponível (como `search_web` no Antigravity / Gemini CLI ou `WebSearch` no Claude Code), confirma título exato, autor(es), ano, ISBN-13 (usado para carregar capas automaticamente pela Open Library), existência de tradução em PT-BR, número aproximado de páginas e escopo real (consultando fontes como Open Library e Goodreads).
- **Trilha HTML interativa:** gera um arquivo único (`trilha-<slug>.html`) a partir de `assets/roadmap-template.html`, substituindo apenas o bloco JSON em `<script type="application/json" id="roadmap-data">`.

## Estrutura do repositório

```text
Book-RoadMap-Gemini/
├── SKILL.md                      # Instruções completas da skill
├── README.md                     # Este guia de instalação e uso
├── LICENSE                       # Licença MIT
└── assets/
    └── roadmap-template.html     # Template HTML/CSS/JS da trilha interativa
```

## Como instalar

**Via Skills CLI (`skills.sh`) — recomendado:**

```bash
npx skills add estevamCoding/Book-RoadMap-Gemini
```

**Antigravity / Gemini CLI (manual via `git clone`):**

```bash
git clone https://github.com/estevamCoding/Book-RoadMap-Gemini.git ~/.gemini/config/skills/book-roadmap
```

**Diretório genérico de skills (`~/.agents`):**

```bash
git clone https://github.com/estevamCoding/Book-RoadMap-Gemini.git ~/.agents/skills/book-roadmap
```

**Claude Code:**

```bash
git clone https://github.com/estevamCoding/Book-RoadMap-Gemini.git ~/.claude/skills/book-roadmap
```

### Como atualizar

- Se instalou via Skills CLI: `npx skills update`
- Se instalou via `git clone`: acesse a pasta onde clonou (ex.: `cd ~/.gemini/config/skills/book-roadmap`) e rode `git pull`.

## Como usar

1. **Inicie a conversa** pedindo uma recomendação ou trilha de livros — o agente ativa a skill automaticamente (ou cite `book-roadmap` diretamente):
   - *"Quero montar uma trilha de livros sobre sistemas distribuídos."*
   - *"Me indique livros para aprender filosofia estoica do zero."*
   - *"Use a skill book-roadmap para me ajudar a estudar economia comportamental."*
2. **Responda à entrevista:** o agente fará perguntas uma a uma (com opções sugeridas e espaço para resposta livre) até entender exatamente o que você quer aprender.
3. **Escolha onde salvar:** ao final da curadoria e verificação na web, o agente sugere o caminho padrão `./trilha-<slug>.html` no diretório atual e pergunta se você prefere salvar ali ou em outro local.
4. **Abra o arquivo HTML no navegador** e acompanhe sua leitura.

### Recursos do HTML gerado

- **Mapa visual interativo:** livros dispostos em ordem sequencial conectados aos seus conceitos-chave.
- **Ficha completa de cada livro:** título, autor, ano, capa (via Open Library quando há ISBN-13), papel na trilha, o que você vai aprender, estilo/dificuldade, pontos fortes, limitações, idioma/tradução PT-BR e páginas aproximadas.
- **Acompanhamento de progresso:** marque livros como lidos e veja a barra de progresso no topo.
- **Anotações por livro:** campo de notas salvo automaticamente no `localStorage` do navegador (separado por trilha).
- **Conceitos-chave:** clique nos nós ramificados para ler o resumo da ponte conceitual antes do próximo livro.
- **Exportar para PDF:** clique em **Salvar PDF** no cabeçalho para abrir uma versão limpa pronta para impressão.

## Licença

Distribuído sob a licença [MIT](LICENSE). Sinta-se livre para usar, modificar e compartilhar.
