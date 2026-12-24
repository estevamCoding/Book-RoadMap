#!/usr/bin/env python3
"""Gera a trilha de leitura em HTML, com as capas embutidas no arquivo.

Uso:
  python3 gerar.py dados.json trilha-tema.html
  python3 gerar.py trilha-antiga.html trilha-nova.html     (refaz uma trilha existente)

Opções (podem ser repetidas):
  --capa ID=URL_OU_ARQUIVO        usa esta imagem como capa do livro ID
  --cantos ID=x1,y1,x2,y2,x3,y3,x4,y4
        endireita uma capa fotografada em 3D: cantos da face da frente, em pixels
        da imagem original (sup. esquerdo, sup. direito, inf. direito, inf. esquerdo).
        Também serve para recortar bordas brancas.
  --previa ARQUIVO.png            salva as capas lado a lado para conferência
  --originais PASTA               salva as imagens originais (para medir os cantos)
  --sem-rede                      não busca capas na internet

Só usa a biblioteca padrão. Com Pillow instalado, também reduz as imagens;
--cantos e --previa exigem Pillow.
"""
import argparse, base64, io, json, os, re, struct, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor

try:
    from PIL import Image
except ImportError:
    Image = None

AQUI = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(AQUI, '..', 'assets', 'roadmap-template.html')
UA = {'User-Agent': 'Mozilla/5.0 (book-roadmap)'}
LARGURA = 400


def bloco(html, nome):
    m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % nome, html, re.S)
    return json.loads(m.group(1)) if m else None


def baixar(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=15) as r:
        return r.read(12_000_000)


def medidas(b):
    """(tipo, largura, altura) de JPEG, PNG ou WebP; None se não for imagem utilizável."""
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return ('png',) + struct.unpack('>II', b[16:24])
    if b[:2] == b'\xff\xd8':
        i = 2
        while i + 9 < len(b):
            if b[i] != 0xFF:
                i += 1
                continue
            m = b[i + 1]
            if m == 0xFF:
                i += 1
                continue
            if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack('>HH', b[i + 5:i + 9])
                return 'jpeg', w, h
            i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    if b[:4] == b'RIFF' and b[8:12] == b'WEBP' and Image:
        return ('webp',) + Image.open(io.BytesIO(b)).size
    return None


def serve(b):
    m = medidas(b)
    return bool(m and m[1] >= 120 and m[2] >= 160 and 1.0 <= m[2] / m[1] <= 2.0)


def isbn10(i):
    if not i.startswith('978'):
        return ''
    c = i[3:12]
    r = (11 - sum((10 - k) * int(d) for k, d in enumerate(c)) % 11) % 11
    return c + ('X' if r == 10 else str(r))


def isbn_ok(i):
    return bool(re.fullmatch(r'\d{13}', i)) and sum(int(d) * (3 if k % 2 else 1) for k, d in enumerate(i)) % 10 == 0


def amazon(i):
    return baixar('https://images-na.ssl-images-amazon.com/images/P/%s.01.LZZZZZZZ.jpg' % isbn10(i)) if isbn10(i) else b''


def martins(i):
    r = json.loads(baixar('https://www.martinsfontespaulista.com.br/api/catalog_system/pub/products/search?fq=alternateIds_Ean:' + i))
    return baixar(r[0]['items'][0]['images'][0]['imageUrl']) if r else b''


def openlibrary(i):
    return baixar('https://covers.openlibrary.org/b/isbn/%s-L.jpg?default=false' % i)


FONTES = [('Amazon', amazon), ('Martins Fontes', martins), ('Open Library', openlibrary)]


def buscar(livro, manual):
    """Devolve (bytes, origem). bytes vazio quando nenhuma fonte tem a capa."""
    if manual:
        try:
            if re.match(r'https?://', manual):
                b = baixar(manual)
            else:
                with open(manual, 'rb') as f:
                    b = f.read()
        except Exception as e:
            return b'', 'a imagem indicada falhou (%s)' % e
        return (b, 'imagem indicada') if medidas(b) else (b'', 'o endereço indicado não é uma imagem JPEG, PNG ou WebP')
    if livro.get('coverUrl'):
        try:
            b = baixar(livro['coverUrl'])
            if serve(b):
                return b, 'coverUrl'
        except Exception:
            pass
    isbn = livro.get('isbn') or ''
    if not isbn_ok(isbn):
        return b'', 'ISBN-13 inválido: ' + isbn if isbn else 'sem ISBN'
    falhas = []
    for nome, f in FONTES:
        try:
            b = f(isbn)
            if serve(b):
                return b, nome
        except urllib.error.HTTPError as e:
            if e.code != 404:
                falhas.append('%s: HTTP %s' % (nome, e.code))
        except Exception as e:
            falhas.append('%s: %s' % (nome, type(e).__name__))
    return b'', 'nenhuma fonte tem a capa' + (' (' + '; '.join(falhas) + ')' if falhas else '')


def endireitar(img, cantos):
    c = list(zip(cantos[::2], cantos[1::2]))
    lado = lambda a, b: ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5
    razao = (lado(c[0], c[3]) + lado(c[1], c[2])) / max(1, lado(c[0], c[1]) + lado(c[3], c[2]))
    W, H = LARGURA, round(LARGURA * min(1.65, max(1.2, razao)))
    m = []
    for (x, y), (u, v) in zip([(0, 0), (W, 0), (W, H), (0, H)], c):
        m += [[x, y, 1, 0, 0, 0, -u * x, -u * y, u], [0, 0, 0, x, y, 1, -v * x, -v * y, v]]
    for i in range(8):
        p = max(range(i, 8), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        m[i] = [a / m[i][i] for a in m[i]]
        for r in range(8):
            if r != i:
                k = m[r][i]
                m[r] = [a - k * b for a, b in zip(m[r], m[i])]
    return img.transform((W, H), Image.PERSPECTIVE, [r[8] for r in m], Image.BICUBIC)


def preparar(b, cantos):
    """Reduz a imagem e devolve (data URI, aviso)."""
    aviso = ''
    if Image:
        img = Image.open(io.BytesIO(b)).convert('RGB')
        if cantos:
            img = endireitar(img, cantos)
        elif img.height / img.width < 1.21:
            aviso = 'proporção incomum: confira na prévia se é foto 3D do livro'
        img.thumbnail((LARGURA, LARGURA * 2), Image.LANCZOS)
        s = io.BytesIO()
        img.save(s, 'JPEG', quality=84, optimize=True, progressive=True)
        b, tipo = s.getvalue(), 'jpeg'
    else:
        tipo = medidas(b)[0]
    return 'data:image/%s;base64,%s' % (tipo, base64.b64encode(b).decode()), aviso


def salvar_previa(livros, capas, destino):
    folha = Image.new('RGB', (max(1, len(livros)) * 250, 390), '#555')
    for n, l in enumerate(livros):
        if l['id'] in capas:
            i = Image.open(io.BytesIO(base64.b64decode(capas[l['id']].split(',', 1)[1]))).convert('RGB')
            i.thumbnail((240, 380))
            folha.paste(i, (n * 250 + 5, 5))
    folha.save(destino)


def conferir(d):
    erros = []
    for c in ('id', 'topic', 'goal', 'books'):
        if not d.get(c):
            erros.append('falta o campo "%s"' % c)
    ids = []
    for n, l in enumerate(d.get('books') or [], 1):
        for c in ('id', 'title', 'author'):
            if not l.get(c):
                erros.append('livro %d: falta o campo "%s"' % (n, c))
        ids += [l.get('id')] + [c.get('id') for c in l.get('concepts') or []]
    rep = sorted({str(i) for i in ids if ids.count(i) > 1})
    if rep:
        erros.append('ids repetidos: ' + ', '.join(rep))
    return erros


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('entrada')
    p.add_argument('saida')
    p.add_argument('--capa', action='append', default=[])
    p.add_argument('--cantos', action='append', default=[])
    p.add_argument('--previa')
    p.add_argument('--originais')
    p.add_argument('--sem-rede', action='store_true')
    a = p.parse_args()
    if (a.cantos or a.previa) and not Image:
        p.error('--cantos e --previa precisam do Pillow (pip install pillow)')

    with open(a.entrada, encoding='utf-8') as f:
        texto = f.read()
    capas = {}
    if texto.lstrip().startswith('<'):
        dados = bloco(texto, 'roadmap-data')
        capas = bloco(texto, 'roadmap-covers') or {}
        if dados is None:
            p.error('este HTML não é uma trilha: falta o bloco roadmap-data')
    else:
        dados = json.loads(texto)
    erros = conferir(dados)
    if erros:
        sys.exit('Corrija os dados:\n- ' + '\n- '.join(erros))

    livros = dados['books']
    ids = {l['id'] for l in livros}
    try:
        manual = dict(x.split('=', 1) for x in a.capa)
        cantos = {k: [float(n) for n in v.split(',')] for k, v in (x.split('=', 1) for x in a.cantos)}
    except ValueError:
        p.error('use o formato ID=valor em --capa e --cantos')
    if any(len(v) != 8 for v in cantos.values()):
        p.error('--cantos precisa de 8 números')
    estranhos = (set(manual) | set(cantos)) - ids
    if estranhos:
        p.error('livro inexistente: %s (ids: %s)' % (', '.join(estranhos), ', '.join(sorted(ids))))

    capas = {k: v for k, v in capas.items() if k in ids and k not in manual and k not in cantos}
    falta = [l for l in livros if l['id'] not in capas and (l['id'] in manual or not a.sem_rede)]
    with ThreadPoolExecutor(4) as ex:
        achadas = dict(zip([l['id'] for l in falta], ex.map(lambda l: buscar(l, manual.get(l['id'])), falta)))
    if a.originais:
        os.makedirs(a.originais, exist_ok=True)
    for l in livros:
        i = l['id']
        if i in capas:
            print('ok     %s: capa que já estava no arquivo' % i)
            continue
        b, origem = achadas.get(i, (b'', 'busca desligada'))
        if not b:
            print('FALTA  %s: %s' % (i, origem))
            continue
        if a.originais:
            with open(os.path.join(a.originais, '%s.%s' % (i, medidas(b)[0])), 'wb') as f:
                f.write(b)
        capas[i], aviso = preparar(b, cantos.get(i))
        print('ok     %s: %s%s' % (i, origem, ' | ATENÇÃO: ' + aviso if aviso else ''))

    with open(TEMPLATE, encoding='utf-8') as f:
        html = f.read()
    for nome, valor in (('roadmap-data', json.dumps(dados, ensure_ascii=False, indent=2)), ('roadmap-covers', json.dumps(capas))):
        # "<" escapado: nenhum texto consegue fechar a tag <script>
        novo = '<script type="application/json" id="%s">%s</script>' % (nome, '\n%s\n' % valor.replace('<', '\\u003c'))
        html, n = re.subn(r'<script type="application/json" id="%s">.*?</script>' % nome, lambda _: novo, html, count=1, flags=re.S)
        if n != 1:
            sys.exit('template sem o bloco ' + nome)
    os.makedirs(os.path.dirname(os.path.abspath(a.saida)), exist_ok=True)
    with open(a.saida, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)
    if a.previa:
        salvar_previa(livros, capas, a.previa)
    print('%s: %d KB, %d de %d capas' % (os.path.abspath(a.saida), len(html.encode()) // 1024, len(capas), len(livros)))


if __name__ == '__main__':
    main()
