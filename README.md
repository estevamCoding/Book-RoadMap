# book-roadmap

Skill para agentes de IA que entrevista você sobre qualquer tema que deseja aprender, pesquisa e seleciona o **menor conjunto de livros necessário para domínio profundo em ordem sequencial**, e gera um **arquivo HTML interativo** de trilha de leitura.

## O que a skill faz

- **Entrevista adaptativa (4 a 7 perguntas):** faz uma pergunta por vez com opções interativas, começando pelo seu objetivo real ("porquê"), passando por nível atual, estilo de leitura preferido, idioma e restrições — pulando o que já estiver claro. Funciona para qualquer assunto (técnico, negócios, filosofia, ciência, história, ficção, etc.).
- **Curadoria enxuta e sequencial:** prioriza o melhor aprofundamento na menor quantidade de livros, sem obras redundantes. Cada livro ocupa um papel distinto e fecha uma lacuna deixada pelo anterior, com conceitos-chave ramificados entre etapas quando relevante.
- **Verificação na web:** quando o agente tem uma ferramenta de busca (`WebSearch` no Claude Code, `search_web` no Gemini CLI / Antigravity), confirma título exato, autor(es), ano, ISBN-13 (usado para encontrar as capas), existência de tradução em PT-BR, número aproximado de páginas e escopo real (consultando fontes como Open Library e Goodreads).
- **Trilha HTML interativa:** gera um arquivo único (`trilha-<slug>.html`) com `scripts/gerar.py`. Capas e fontes ficam embutidas, então a trilha funciona sem internet.
- **Capas:** busca por ISBN na Amazon, na Martins Fontes Paulista (boa cobertura de edições brasileiras) e na Open Library. O que faltar, o agente procura na web.

## Estrutura do repositório

```text
book-roadmap/
├── SKILL.md                      # Instruções completas da skill
├── README.md                     # Este guia de instalação e uso
├── LICENSE                       # Licença MIT
├── scripts/
│   └── gerar.py                  # Busca as capas e monta o HTML a partir de um JSON
└── assets/
    ├── roadmap-template.html     # Template HTML/CSS/JS da trilha interativa
    └── OFL-*.txt                 # Licenças das fontes embutidas (Literata e Hanken Grotesk)
```

## Como instalar

**Via Skills CLI (`skills.sh`), recomendado:**

```bash
npx skills add estevamCoding/Book-RoadMap
```

**Manual:** clone este repositório na pasta de skills do seu agente. A pasta de destino deve se chamar `book-roadmap`.

**Claude Code** (disponível em todos os projetos):

```bash
git clone https://github.com/estevamCoding/Book-RoadMap.git ~/.claude/skills/book-roadmap
```

Para instalar só em um projeto, clone em `.claude/skills/book-roadmap` dentro do repositório do projeto. Depois, reinicie o Claude Code e use `/book-roadmap` ou apenas peça uma trilha de livros.

**Antigravity / Gemini CLI:**

```bash
git clone https://github.com/estevamCoding/Book-RoadMap.git ~/.gemini/config/skills/book-roadmap
```

**Diretório genérico de skills (`~/.agents`):**

```bash
git clone https://github.com/estevamCoding/Book-RoadMap.git ~/.agents/skills/book-roadmap
```

### Como atualizar

Se instalou via Skills CLI, rode `npx skills update`. Se clonou manualmente:

```bash
cd ~/.claude/skills/book-roadmap && git pull
```

(Troque o caminho pela pasta onde você instalou.)

## Requisitos

Python 3.8 ou mais recente. O [Pillow](https://pypi.org/project/pillow/) é opcional, mas recomendado: reduz o tamanho das capas, gera a prévia e endireita capas fotografadas em 3D (`pip install pillow`).

## Atualizar uma trilha antiga

```bash
python3 scripts/gerar.py trilha-antiga.html trilha-nova.html
```

Os dados são mantidos e as capas, buscadas de novo. Notas e progresso ficam no navegador, ligados ao `id` da trilha.

## Como usar

1. **Inicie a conversa** pedindo uma recomendação ou trilha de livros — o agente ativa a skill automaticamente (ou cite `book-roadmap` diretamente):
   - *"Quero montar uma trilha de livros sobre sistemas distribuídos."*
   - *"Me indique livros para aprender filosofia estoica do zero."*
   - *"Use a skill book-roadmap para me ajudar a estudar economia comportamental."*
2. **Responda à entrevista:** o agente fará perguntas uma a uma (com opções sugeridas e espaço para resposta livre) até entender exatamente o que você quer aprender.
3. **Escolha onde salvar:** ao final da curadoria e verificação na web, o agente sugere o caminho padrão `./trilha-<slug>.html` no diretório atual e pergunta se você prefere salvar ali ou em outro local.
4. **Abra o arquivo HTML no navegador** e acompanhe sua leitura.

### Recursos do HTML gerado

- **Linha do tempo:** livros em ordem de leitura, com capas grandes e espessura proporcional ao número de páginas.
- **Fita marca-página:** desce pela trilha e para no próximo livro a ler; avança quando você marca um livro como lido.
- **Conceitos-chave:** fichas entre os livros explicam a ponte até o próximo, com espaço para anotar.
- **Detalhes sob demanda:** estilo/dificuldade, pontos fortes, limitações, edição, links e anotações abrem ao clicar.
- **Anotações e progresso:** salvos automaticamente no `localStorage` do navegador, separados por trilha.
- **Exportar para PDF:** clique em **Salvar PDF** no cabeçalho para abrir uma versão limpa pronta para impressão.

## Licença

Distribuído sob a licença [MIT](LICENSE). As fontes embutidas no template seguem a SIL Open Font License 1.1 (`assets/OFL-*.txt`). Sinta-se livre para usar, modificar e compartilhar.
