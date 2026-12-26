# -*- coding: utf-8 -*-
"""Os comentarios e as docstrings dizem a regra que vale e o porque dela. A historia (em que entrega entrou, quem pediu,
em que dia, quem reviu) fica no historico tecnico, no CHANGELOG e no git.

O que se le, nos arquivos de AREAS_LIMPAS:
  .py    cada comentario (o token COMMENT do tokenize) e cada docstring (pelo ast);
  .js    cada comentario de linha e de bloco;
  .css   cada /* */ fora de aspas;
  .html  cada <!-- -->.
O texto de codigo fica de fora: uma string que nao e docstring, um template, uma regex literal e o texto que a pagina
mostra nunca contam. Comentarios de linha em linhas seguidas, na mesma coluna, sao lidos juntos, porque a frase quebra
de linha. O texto e comparado sem acento. Quem separa codigo de comentario no js, no css e no html e
dev/so_comentarios.py, que tem a unica copia dessa regra.

O que falha: as marcas de PADROES. As palavras que tambem falam do tempo da tela, do job e da execucao (hoje, agora,
antes, novo, passa a, o numero de um passo, bug, conserto) nao falham aqui: quem revisa le essas a mao. O numero de
decisao fica, porque aponta o porque em docs/decisoes.md. Fora do .py falham tambem as marcas de
PADROES_FORA_DO_PY: a marca numero-neutro so vale onde o test_limites a le, e ele so le .py.

O que escapa: EXCECOES, cada uma com o motivo, a marca que ela libera e o trecho exato, por arquivo quando o termo so
vale nele. A excecao que nao libera mais nada falha tambem: ela sai da lista.

Como crescer: a area nova entra em AREAS_LIMPAS (uma pasta ou um arquivo). Um tipo de arquivo novo ganha em LEITORES a
funcao que devolve as unidades dele, na forma de unidades_py. Os padroes e as excecoes valem para todos.
Tudo e lido como texto, sem abrir o motor nem a pagina.
"""
import ast
import functools
import importlib.util
import io
import os
import re
import tokenize
import types
import unicodedata

import pytest

from apoio.job import RAIZ_PLUGIN

RAIZ = RAIZ_PLUGIN.parent.parent
MOTOR = 'plugins/vapt/motor/vapt/'

# as areas sem historia: pasta ou arquivo, a partir da raiz do repositorio
AREAS_LIMPAS = (
    'plugins/vapt/motor/vapt',
    'plugins/vapt/motor/_construcao',
    'plugins/vapt/scripts',
    'plugins/vapt/tela',
    'dev',
)
PULADAS = ('__pycache__', '.pytest_cache', 'node_modules')
O_QUE_FAZER = 'tire a etiqueta; o numero de decisao pode ficar'

# (nome, regex sobre o texto sem acento). O espaco e \s+ porque a frase quebra de linha no comentario.
PADROES = (
    # o numero de versao do plugin: o endereco IP e a versao de outra biblioteca nao comecam por zero sozinho
    ('versao', re.compile(r'(?<![\w.])v?0\.\d+\.\d+(?!\.?\d)'
                          r'|\(v?0\.\d{1,2}\)'
                          r'|(?<![\w.])(?:desde(?:\s+a)?|ate\s+a|na|da|vers(?:ao|oes))\s+v?0\.\d{1,2}(?!\.?\d)'
                          r'|\(v?0\.\d{1,2}[,;]\s+(?:item|decis|n\s+\d)'
                          r'|^[^\S\n]*v?0\.\d\d:',
                          re.I | re.M)),
    ('marco', re.compile(r'(?<![\w.])M\d{1,2}(?:[a-z]\d?)?(?!\w)'
                         r'|(?i:\b(?:neste|[nd]?o|proximo)\s+marco\b)')),
    # a letra e o numero do item de um plano ou de uma critica, com o subitem. O D vai ate 49, porque D50 e D65 sao
    # brancos de referencia; o A de 0 a 9 so fica de fora depois de papel ou folha, e o P depois de Display ou DCI, os
    # espacos de cor. O subitem de um item leva ponto, sem zero logo depois dele, e abre o parentese; o de uma decisao
    # vem depois do numero dela, sem ponto: 229 (2)
    ('item de trabalho', re.compile(r'(?<![\w.])(?:D(?:[1-4]\d|[1-9])|[BCEFGJKQRST]\d{1,2}'
                                    r'|(?<!Display[\s-])(?<!DCI-)P\d{1,2}|(?<!papel\s)(?<!folha\s)A\d)'
                                    r'(?:\.\d{1,2})?(?!\w|\.\d)'
                                    r'|\bUX\s*\d|\([1-9]\.[1-9]\d?(?:(?:,|\s+e)\s+[1-9]\.[1-9]\d?)*[,;)]'
                                    r'|(?i:\bmelhorias?\s+[a-z]?\d|\bpedidos?\s+\d{1,2}(?!\d|\.\d))'
                                    r'|(?i:\bite(?:m|ns)\s+\d+(?:\s+e\s+\d+)?\s+d[eo]s?\s+pedidos?\b)')),
    # o dia de um digito pede a palavra antes: 3/12 sozinho tambem e uma fracao
    ('data', re.compile(r'(?<![\w/.,])(?:0[1-9]|[12]\d|3[01])/(?:0[1-9]|1[0-2])(?:/\d{4})?(?![\w/])'
                        r'|\b(?:em|de|desde|ate|dia)\s+[1-9]/(?:0[1-9]|1[0-2])(?:/\d{4})?(?![\w/]|\s+d[aeo]\b)'
                        r'|(?<![\w-])20\d\d-(?:0[1-9]|1[0-2])-\d\d(?![\w-])'
                        r'|\b\d{1,2}o?\s+de\s+(?:janeiro|fevereiro|marco|abril|maio|junho|julho|agosto|setembro'
                        r'|outubro|novembro|dezembro)\b', re.I)),
    ('processo', re.compile(r'\bfatias?\s+[a-z]?\d'
                            r'|\brodadas?\s+\d'
                            r'|\betapas?\s+(?-i:[A-Z])\d'
                            r'|\bfases?\s+(?-i:[A-F])\b'
                            # "leva 3 copias" e o verbo: a leva com numero pede na, da, ou o sinal depois do numero
                            r'|\blevas?\s+de\s+\d|\b\d+a\s+leva\b|\b[nd]a\s+leva\s+\d|\bleva\s+\d+\s*[:;)]'
                            r'|\bentregas?\s+\d|\blotes?\s+(?-i:[A-Z])\b'
                            r'|\bcriticas?\s+(?:de|d[ao]s?|del[ea]|\d)\b|\brevisor(?:a|as|es)?\b'
                            # a resposta numerada de uma conversa; com tres digitos e o codigo HTTP
                            r'|\brespostas?\s+\d{1,2}(?!\d)|\bpropostas?\s+\d{2,3}\b'
                            r'|\brevis(?:ao|oes)\b'
                            r'|\bprototipos?\b|\bmock-?ups?\b'
                            r'|\brelatos?\s+d[eao]s?\b'
                            r'|\b(?:pergunta|passo|secao|item)\s+[a-z]?\d+\s+d[ao]\s+(?:plano|proposta)\b'
                            r'|\b(?:plano|proposta),\s+(?:pergunta|secao)\s+\d'
                            r'|\bscratchpad\b'
                            r'|\bimpeccable\b', re.I)),
    ('pessoa', re.compile(r'\bduda\b', re.I)),
    ('mudanca', re.compile(r'\bpass(?:ou|aram)\s+a\b|\bdeix(?:ou|aram)\s+de\b'
                           r'|\b(?:desde\s+as?|antes\s+das?)\s+decis(?:ao|oes)\s+(?:n\s*o?\s*)?\d', re.I)),
)

# as marcas que so falham fora do .py, onde nenhuma guarda le
PADROES_FORA_DO_PY = (
    ('numero-neutro', re.compile(r'\bnumero-neutro\b', re.I)),
)

# (nome, padrao que ela libera, {arquivo a partir da raiz: regex do trecho}, motivo). O arquivo '' vale para todos. So
# escapa a marca que esta dentro do trecho.
EXCECOES = (
    ('endereco no decisoes-v1.md', 'data',
     {'': r'decisoes-v1\.md`?,?\s+(?:29/10|01/11)(?=,|\s+no\s+\d)'},
     'nessas secoes o numero da decisao recomeca, e a data diz de qual secao ele e'),
    ('endereco no decisoes-v1.md, por nome', 'data',
     {MOTOR + 'tela/funcoes.py': r'rotular\s+por\s+grupo\s+de\s+29/10'},
     'o endereco vem pelo nome da secao, com a data dela'),
    ('decisao do perfil de cor revista', 'data',
     {MOTOR + 'cor/__init__.py': r'29/10,\s+8,\s+revista\s+em\s+31/10',
      MOTOR + 'ds/__init__.py': r'29/10,?\s+(?:no\s+)?8,?\s+revista\s+em\s+31/10',
      MOTOR + 'render/filho.py': r'29/10,\s+8,\s+revista\s+em\s+31/10'},
     'a secao tem a decisao e a revista: a data diz qual vale, e o test_regressao confere a de cor/__init__.py'),
    ('codigo de regra do laudo', 'item de trabalho',
     {MOTOR + 'laudo/regras.py': r'\bB1\s+a\s+B3\s+\(bloqueante\)|\bD1\s+a\s+D8\s+\(degradada\)|\bregra\s+D9\b'
                                 r'|\bna\s+D9\b|\ba\s+B3\s+nao\s+dispara\b',
      MOTOR + 'laudo/__init__.py': r'\bB3\b',
      MOTOR + 'laudo/fontes.py': r'\bB3\b',
      MOTOR + 'laudo/efeitos_1260.py': r'\bregra\s+D9\b',
      MOTOR + 'fontes/__init__.py': r'\bregra\s+B3\b',
      MOTOR + 'fontes/conferencia.py': r'\bregra\s+B3\b',
      MOTOR + 'leitor/extrair.py': r'\bregra\s+D9\b',
      MOTOR + 'regressao/comparar.py': r'\ba\s+D9\s+aposentada\b',
      MOTOR + 'regressao/mapeamento.py': r'"D7:"|\ba\s+B3\b|\bda\s+B3\b|\(D6\)'},
     'B1 a B3 e D1 a D9 sao os codigos que o laudo grava em cada camada'),
    ('degrau da escada da familia', 'item de trabalho',
     {MOTOR + 'derivacao/familia.py': r'\bF1,\s+F2,\s+F3\b|\bF1/F2/F3\b|\bF1:?\s+\(?anda|\bF2:?\s+\(?recua'
                                      r'|\bF3:?\s+\(?diminui|\bF3\s+da\s+escada\b|\bponto\s+fixo\s+do\s+F3\b'
                                      r'|\bo\s+F3\s+que\s+vem\b',
      MOTOR + 'derivacao/proposta.py': r'\bescada\s+\(F3\)'},
     'F1, F2 e F3 sao os degraus de AJUSTES em derivacao/familia.py'),
    ('regra dos trechos do texto editado', 'item de trabalho',
     {MOTOR + 'derivacao/medida_quebras.py': r'\bregra\s+R3\b',
      MOTOR + 'derivacao/quebras.py': r'\bregra\s+R3\b',
      MOTOR + 'render/derivado.py': r'\bregra\s+R3\b|\bA\s+R3\s+roda\b|\bestilo\s+da\s+R3\b',
      MOTOR + 'tela/edicao.py': r'\bregra\s+R3\b',
      MOTOR + 'texto/regras.py': r'\bregra\s+R3\b'},
     'R3 e o nome da regra de estilo descrita em derivacao/quebras.py'),
    ('marcador do JPEG', 'item de trabalho',
     {MOTOR + 'specs/validar.py': r'\(C4,\s+C8\s+e\s+CC\b'},
     'sao os bytes do marcador no arquivo'),
    ('tecla F2', 'item de trabalho',
     {'plugins/vapt/tela/tela.js': r'\ba\s+tecla\s+F2\b'},
     'e o nome da tecla do teclado que abre o texto no palco'),
    ('revisao do Chromium', 'processo',
     {MOTOR + 'chromium/__init__.py': r'headless\s+shell\s+da\s+revisao\s+que\s+a\s+versao\s+fixada\s+do\s+Playwright'
                                      r'|\(revisao,\s+versao\s+do\s+navegador\)|\bpasta\s+da\s+revisao,\s+por\s+sistema'
                                      r'|\bda\s+revisao\s+dentro\s+da\s+pasta\s+dos\s+navegadores',
      MOTOR + 'chromium/navegador.py': r'\bChromium\s+com\s+janela\s+da\s+mesma\s+revisao\b',
      MOTOR + 'doctor/chromium.py': r'\bda\s+revisao\s+(?:que\s+o|fixada\s+pelo)\s+Playwright'
                                    r'|\bexecutavel\s+da\s+mesma\s+revisao\b|\brevisao\s+desconhecida\b',
      'plugins/vapt/scripts/preparar_ambiente.py': r'headless\s+shell\s+da\s+revisao\s+que\s+o\s+Playwright'
                                                   r'|\bda\s+mesma\s+revisao\s+\(Chrome\s+for\s+Testing\)'
                                                   r'|\bRevisao\s+de\s+`navegador`'},
     'e o nome que o Playwright da a build do navegador que ele fixa'),
    ('revisao do git', 'processo',
     {'dev/so_comentarios.py': r'\bDuas\s+revisoes\s+do\s+repositorio,\s+ou\s+uma\s+revisao\s+e\s+a\s+arvore'},
     'e o commit que o script compara'),
    ('mudanca durante a execucao', 'mudanca',
     {MOTOR + 'chromium/processos.py': r'\bestava\s+ou\s+passou\s+a\s+valer\b',
      MOTOR + 'derivacao/proposta.py': r'\bcaixas\s+copiadas\s+deixaram\s+de\s+valer\b',
      MOTOR + 'specs/confirmar.py': r'\balgum\s+valor\s+deixou\s+de\s+ser\s+pendencia\b'
                                    r'|\balgum\s+formato\s+deixou\s+de\s+esperar\b'
                                    r'|\bfolha\s+mudou\s+e\s+passou\s+a\s+dizer\s+os\s+tipos\b',
      MOTOR + 'specs/modelo.py': r'\bfolha\s+passou\s+a\s+dizer\s+os\s+tipos\b',
      MOTOR + 'tela/ato_render.py': r'\bcuja\s+familia\s+deixou\s+de\s+estar\s+confirmada\b',
      MOTOR + 'tela/edicao.py': r'\boutra\s+familia\s+que\s+deix(?:ou|aram)\s+de\s+valer\b',
      MOTOR + 'tela/rascunho.py': r'\ba\s+copia\s+deixou\s+de\s+valer\b'},
     'fala do que muda no job, na folha ou no processo enquanto o motor roda, e nao do codigo'),
)


# ------------------------------------------------------------------ a leitura
def sem_acento(texto):
    """O texto com cada letra acentuada trocada pela letra sem acento, com o mesmo tamanho."""
    saida = []
    for ch in texto:
        base = unicodedata.normalize('NFKD', ch)[0] if ord(ch) > 127 else ch
        saida.append(base if ord(base) < 128 else ch)
    return ''.join(saida)


def unidades_py(fonte):
    """[(linha do comeco, texto)] de cada docstring e de cada bloco de comentario. As linhas do texto seguem as do
    arquivo, uma a uma; no bloco, cada linha vem sem o # do comeco."""
    linhas = io.StringIO(fonte).readlines()
    saida = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            p = no.body[0]
            if isinstance(p, ast.Expr) and isinstance(p.value, ast.Constant) and isinstance(p.value.value, str):
                trecho = [l.rstrip('\r\n') for l in linhas[p.lineno - 1:p.end_lineno]]
                # o que vem depois da docstring na mesma linha e comentario ou codigo, e nao entra nela
                trecho[-1] = trecho[-1].encode('utf-8')[:p.end_col_offset].decode('utf-8')
                saida.append((p.lineno, '\n'.join(trecho)))
    comentarios = []
    for t in tokenize.generate_tokens(io.StringIO(fonte).readline):
        if t.type == tokenize.COMMENT:
            linha, coluna = t.start
            comentarios.append((linha, coluna, not t.line[:coluna].strip(), re.sub(r'^#+', '', t.string)))
    return sorted(saida + _juntar(comentarios))


def _juntar(comentarios):
    """[(linha do comeco, texto)] dos comentarios de linha, cada um (linha, coluna, sozinho na linha, texto). O que vem
    sozinho logo abaixo do outro, na mesma coluna, continua o texto dele."""
    blocos = []
    for linha, coluna, sozinho, texto in comentarios:
        if blocos and sozinho and (linha, coluna) == (blocos[-1][0] + len(blocos[-1][2]), blocos[-1][1]):
            blocos[-1][2].append(texto)
        else:
            blocos.append((linha, coluna, [texto]))
    return [(linha, '\n'.join(textos)) for linha, _coluna, textos in blocos]


@functools.cache
def _leitor_da_pagina():
    """O modulo dev/so_comentarios.py, aberto pelo caminho: dev/ nao e pacote. Abrir so define funcoes."""
    spec = importlib.util.spec_from_file_location('so_comentarios_da_guarda', RAIZ / 'dev' / 'so_comentarios.py')
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _linhas_do_bloco(corpo):
    """O texto de um comentario de bloco, sem o * que pode abrir cada linha."""
    return re.sub(r'(?m)^[ \t]*\*+', '', corpo)


def unidades_js(fonte):
    """unidades_py do js: cada bloco /* */ e cada grupo de // seguidos, sem as marcas de comentario."""
    tokens, comentarios = _leitor_da_pagina().tokens_js(fonte)
    # os tokens e os comentarios andam juntos pela fonte: o mesmo texto dentro de uma string nao engana a posicao
    vao, i, fila, blocos, linhas = re.compile(r'[\s\ufeff]*'), 0, list(reversed(comentarios)), [], []
    for token in [valor for _tipo, valor in tokens] + ['']:
        i = vao.match(fonte, i).end()
        while fonte.startswith(('//', '/*'), i):
            texto, linha = fila.pop(), fonte.count('\n', 0, i) + 1
            comeco = fonte.rfind('\n', 0, i) + 1
            if texto.startswith('//'):
                linhas.append((linha, i - comeco, not fonte[comeco:i].strip(), re.sub(r'^/+', '', texto)))
            else:
                blocos.append((linha, _linhas_do_bloco(texto[2:-2])))
            i = vao.match(fonte, i + len(texto)).end()
        i += len(token)
    assert not fila, 'comentario do js sem lugar na fonte: %r' % fila[-1]
    return sorted(blocos + _juntar(linhas))


def _unidades_marcadas(fonte, resto, comentarios, abre, fecha):
    """unidades_py do css e do html. resto: a fonte sem os comentarios. A marca de abrir que tambem esta no resto e
    texto entre aspas."""
    saida, i, tirado = [], 0, 0
    for texto in comentarios:
        i = fonte.index(abre, i)
        while resto.startswith(abre, i - tirado):
            i = fonte.index(abre, i + len(abre))
        saida.append((fonte.count('\n', 0, i) + 1, _linhas_do_bloco(texto[len(abre):-len(fecha)])))
        i += len(texto)
        tirado += len(texto)
    return saida


def unidades_css(fonte):
    """unidades_py do css: cada /* */ fora de aspas."""
    return _unidades_marcadas(fonte, *_leitor_da_pagina().sem_comentario_css(fonte), '/*', '*/')


def unidades_html(fonte):
    """unidades_py do html: cada <!-- -->."""
    return _unidades_marcadas(fonte, *_leitor_da_pagina().sem_comentario_html(fonte), '<!--', '-->')


# a extensao do arquivo -> a funcao que devolve as unidades dele
LEITORES = {'.py': unidades_py, '.js': unidades_js, '.css': unidades_css, '.html': unidades_html}


def arquivos_da_area(area):
    """Os caminhos (a partir da raiz) dos arquivos da area que tem leitor."""
    if (RAIZ / area).is_file():
        return [area]
    saida = []
    for pasta, subs, nomes in os.walk(RAIZ / area):
        subs[:] = sorted(s for s in subs if s not in PULADAS)
        saida += [os.path.relpath(os.path.join(pasta, n), RAIZ).replace(os.sep, '/')
                  for n in sorted(nomes) if os.path.splitext(n)[1] in LEITORES]
    return saida


# ------------------------------------------------------------------ o detector
@functools.cache
def _excecoes_do_arquivo(arquivo):
    """[((nome, arquivo da excecao), padrao, regex)] das excecoes que valem no arquivo."""
    return [((nome, onde), padrao, re.compile(rx)) for nome, padrao, trechos, _motivo in EXCECOES
            for onde, rx in trechos.items() if onde in ('', arquivo)]


def _padroes_do_arquivo(arquivo):
    """PADROES e, fora do .py, as marcas que so o .py pode levar. Sem arquivo, vale a regra do .py."""
    return PADROES + (PADROES_FORA_DO_PY if os.path.splitext(arquivo)[1] not in ('', '.py') else ())


def historia(unidades, arquivo='', usadas=None):
    """[(linha, padrao, marca, trecho)] de cada marca de historia fora das excecoes. unidades: a saida de um leitor;
    usadas: um conjunto que recebe a chave de cada excecao que liberou uma marca."""
    achados = []
    for linha, original in unidades:
        texto = sem_acento(original)
        livres = [(chave, padrao, m.span()) for chave, padrao, rx in _excecoes_do_arquivo(arquivo)
                  for m in rx.finditer(texto)]
        for nome, rx in _padroes_do_arquivo(arquivo):
            for m in rx.finditer(texto):
                liberam = [chave for chave, padrao, (a, b) in livres
                           if padrao == nome and a <= m.start() and m.end() <= b]
                if liberam:
                    if usadas is not None:
                        usadas.update(liberam)
                    continue
                trecho = ' '.join(texto[max(0, m.start() - 40):m.end() + 40].split())
                achados.append((linha + texto.count('\n', 0, m.start()), nome, ' '.join(m.group(0).split()), trecho))
    return sorted(achados)


def historia_do_arquivo(arquivo, fonte, usadas=None):
    """historia() da fonte de um arquivo, com o leitor da extensao dele. O erro de leitura diz qual e o arquivo, porque
    a varredura le todas as areas de uma vez."""
    try:
        unidades = LEITORES[os.path.splitext(arquivo)[1]](fonte)
    except Exception as erro:
        erro.add_note('o arquivo que nao abriu: ' + arquivo)
        raise
    return historia(unidades, arquivo, usadas)


@functools.cache
def _varredura():
    """({area: [(arquivo, linha, padrao, marca, trecho)]}, {area: quantos arquivos}, excecoes usadas)."""
    achados, lidos, usadas = {}, {}, set()
    for area in AREAS_LIMPAS:
        arquivos = arquivos_da_area(area)
        lidos[area] = len(arquivos)
        achados[area] = [(arq, *a) for arq in arquivos
                         for a in historia_do_arquivo(arq, (RAIZ / arq).read_text(encoding='utf-8'), usadas)]
    return achados, lidos, usadas


# ------------------------------------------------------------------ as areas limpas
@pytest.mark.parametrize('area', AREAS_LIMPAS)
def test_a_area_limpa_nao_conta_historia(area):
    achados, lidos, _usadas = _varredura()
    assert lidos[area], 'nenhum arquivo lido em %s' % area
    assert not achados[area], '%d marcas de historia em %s:\n' % (len(achados[area]), area) + '\n'.join(
        '%s:%d  [%s] %r em "%s": %s' % (*a, O_QUE_FAZER) for a in achados[area])


def test_toda_excecao_ainda_libera_alguma_marca():
    _achados, _lidos, usadas = _varredura()
    mortas = ['%s%s' % (nome, ' em ' + onde if onde else '') for nome, _padrao, trechos, _motivo in EXCECOES
              for onde in trechos if (nome, onde) not in usadas]
    assert not mortas, 'excecao que nao libera mais nada; tire da lista EXCECOES: %s' % mortas


def test_as_excecoes_estao_declaradas_por_inteiro():
    nomes = [nome for nome, *_resto in EXCECOES]
    assert len(nomes) == len(set(nomes))
    for nome, padrao, trechos, motivo in EXCECOES:
        assert padrao in dict(PADROES), nome
        assert trechos and motivo.strip(), nome
        fora = [onde for onde in trechos if onde and not (RAIZ / onde).is_file()]
        assert not fora, '%s: %s' % (nome, fora)


def test_este_arquivo_segue_a_propria_regra():
    with open(__file__, encoding='utf-8') as f:
        assert historia_do_arquivo('plugins/vapt/testes/test_comentarios_sem_historia.py', f.read()) == []


# ------------------------------------------------------------------ o detector funciona
def _padroes_em(comentario, arquivo=''):
    return sorted({nome for _l, nome, _m, _t in historia(unidades_py(comentario + '\n'), arquivo)})


@pytest.mark.parametrize('comentario, padroes', [
    ('# (M7b, D2) o quadro do membro', ['item de trabalho', 'marco']),
    ('# F8 (T4): a falha', ['item de trabalho']),
    # versao
    ('# 0.12.0: as recusas do alinhamento das linhas do texto', ['versao']),
    ('# a mesma leitura (0.18.0) das sugestoes', ['versao']),
    ('# (0.15.0; decisoes-v1.md, 204)', ['versao']),
    ('# o rascunho de antes da v0.10.0', ['versao']),
    ('# a origem padrao_marca da 0.18 cai aqui', ['versao']),
    ('# vale desde a 0.30.', ['versao']),
    ('# valeu ate a 0.30', ['versao']),
    ('# o job de antes da 0.23', ['versao']),
    ('# o tema da tela (0.13)', ['versao']),
    ('# a versao 0.47 trocou a regra', ['versao']),
    ('# na versao 0.47', ['versao']),
    ('# desde 0.47 a regra vale', ['versao']),
    ('# 0.47: a regra', ['versao']),
    ('# a regra\n# 0.47: outra regra', ['versao']),
    ('# (0.47, item 3) a regra', ['versao']),
    # marco
    ('# ---- perfil da tela (M7a1)', ['marco']),
    ('# decisoes-v1.md, decisoes do M4, 62', ['marco']),
    ('# o botao de entregar fica para o M8', ['marco']),
    ('# a tela do M10', ['marco']),
    ('# So medida: nao decide nada neste marco', ['marco']),
    ('# o marco 7', ['marco']),
    ('# fica para o proximo marco', ['marco']),
    # item de trabalho, em prefixo, em parentese e na frase
    ('# C3: a recusa que o DA resolve', ['item de trabalho']),
    ('# C13: a camada', ['item de trabalho']),
    ('# a tela (S4) mostra as validadas', ['item de trabalho']),
    ('# a revalidacao (K5)', ['item de trabalho']),
    ('# a frase J3', ['item de trabalho']),
    ('# so para leitura (Q12)', ['item de trabalho']),
    ('# (T4) a falha', ['item de trabalho']),
    ('# igual ao job gravado antes do E1', ['item de trabalho']),
    ('# o salvar seletivo do A6 os passa', ['item de trabalho']),
    ('# n 247, R6: tambem o que mudou', ['item de trabalho']),
    ('# (B10) a lista', ['item de trabalho']),
    ('# a diferenca por formato (derivacao.diferenca, A5)', ['item de trabalho']),
    ('# F14: a sobra', ['item de trabalho']),
    ('# D11', ['item de trabalho']),
    ('# C13.2', ['item de trabalho']),
    ('# G4 do plano', ['item de trabalho']),
    ('# n 216, item 11 dos pedidos', ['item de trabalho']),
    ('# (P1) a sangria', ['item de trabalho']),
    ('# (UX 1) o aviso', ['item de trabalho']),
    ('# (4.10) a proposta', ['item de trabalho']),
    ('# (3.1 e 3.2) a legenda', ['item de trabalho']),
    ('# (4.3, a galeria) o selo', ['item de trabalho']),
    ('# (4.3; a galeria) o selo', ['item de trabalho']),
    ('# melhoria t4: a barra em blocos', ['item de trabalho']),
    ('# Melhoria t4: a barra em blocos', ['item de trabalho']),
    ('# o giro em lote (pedido 3)', ['item de trabalho']),
    ('# os pedidos 2 e 3', ['item de trabalho']),
    ('# o giro veio do pedido 3.', ['item de trabalho']),
    # data
    ('# 03/12: o formato que o preparo deixou fora', ['data']),
    ('# (decisao n 226, 03/12/2026: a trava saiu)', ['data']),
    ('# a nota (19/11; decisoes-v1.md, 164)', ['data']),
    ('# decisoes-v1.md, 164, 29/10', ['data']),
    ('# decisoes-v1.md, 05/11, 164', ['data']),
    ('# entrou em 3/12', ['data']),
    ('# entrou em 2026-12-03', ['data']),
    ('# entrou em 3 de dezembro', ['data']),
    ('# entrou em 1o de mar\u00e7o', ['data']),
    # processo
    ('# a proposta (fatia 5; decisoes-v1.md, 164)', ['processo']),
    ('# o rascunho (fatia a2)', ['processo']),
    ('# estendida na rodada 3', ['processo']),
    ('# o recorte (etapa E4)', ['item de trabalho', 'processo']),
    ('# n 225 (3a leva)', ['processo']),
    ('# a leva de 03/12', ['data', 'processo']),
    ('# leva 3: o botao', ['processo']),
    ('# o aviso entrou na leva 2', ['processo']),
    ('# entrega 2 do C', ['processo']),
    ('# lote B', ['processo']),
    ('# critica 3', ['processo']),
    ('# o revisor pediu', ['processo']),
    ('# n 225 (resposta 7): o rotulo', ['processo']),
    ('# n 225 (respostas 6 e 7)', ['processo']),
    ('# a recusa da extensao (proposta 167)', ['processo']),
    ('# a critica de 10/12', ['data', 'processo']),
    ('# nada novo na tabela (a critica do plano)', ['processo']),
    ('# revisao da 163: lado longo sobre lado curto', ['processo']),
    ('# (revisao 1 da entrega)', ['processo']),
    ('# o corte fica a vista (fase D)', ['processo']),
    ('# o rascunho de antes desta revisao', ['processo']),
    ('# o preso (revis\u00e3o dos becos)', ['processo']),
    ('# Origem: o prot\u00f3tipo da galeria', ['processo']),
    ('# a lupa no campo, como no mockup 03', ['processo']),
    ('# o tom do Mockup', ['processo']),
    ('# os mock-ups da barra', ['processo']),
    ('# o relato do KV de teste', ['processo']),
    ('# achado do Impeccable', ['processo']),
    ('# a distancia (pergunta 10 do plano)', ['processo']),
    ('# a rotulagem cronometrada (plano, secao 4)', ['processo']),
    ('# igual em 60 vezes (scratchpad/medicoes)', ['processo']),
    # pessoa
    ('# decisao do Duda: o render pula o formato', ['pessoa']),
    # mudanca
    ('# o render passou a gravar o meio', ['mudanca']),
    ('# os textos passaram a ir como imagem', ['mudanca']),
    ('# os pacotes deixaram de levar o texto', ['mudanca']),
    ('# a pagina deixou de ler a tabela', ['mudanca']),
    ('# desde a decisao 199, o DA edita so o arquivo de edicao', ['mudanca']),
    ('# antes da decisao 209, pulava o igual', ['mudanca']),
    ('# antes das decisoes 209 e 210', ['mudanca']),
    # a marca quebrada entre duas linhas do comentario
    ('# a conferencia pede ajuste (revisao\n# da fase D)', ['processo']),
    ('# a pagina deixou\n# de ler a tabela', ['mudanca']),
    # a marca no motivo de um numero-neutro e no comentario depois do codigo
    ('X = 1  # numero-neutro: piso da 0.9.6', ['versao']),
    # a docstring
    ('def f():\n    """O quadro do membro (M7b)."""', ['marco']),
    ('class C:\n    """A troca.\n\n    Pedido do Duda.\n    """', ['pessoa']),
])
def test_recusa_a_historia(comentario, padroes):
    assert _padroes_em(comentario) == padroes


@pytest.mark.parametrize('comentario', [
    '# decisao 215: o copiado de outra familia continua decisao dele',
    '# n 249 (2): a frase do painel',
    '# (decisoes-v1.md, 164, 166 e 171)',
    '# 2/3 da altura, de -1/2 a 1/2, em 16/9 e 9/16',
    '# decisoes-v1.md, 29/10, 8',
    '# `decisoes-v1.md`, 01/11, 36',
    '# o papel A4 e a folha A3',
    '# o branco D50 do perfil e o espaco Display P3, Display-P3 ou DCI-P3',
    '# decisoes 190, 192 e 229 (2); n 225 (b); arquitetura-v1.md, 4.10 e 9.6',
    '# o contraste (4.5:1), (4,5 vezes) e a escala 0.95; o pedido 403, o corpo pedido 12.5 e a melhoria',
    '# a tolerancia (1.0, derivacao.enquadramento)',
    '# antes da decisao do DA',
    '# a resposta 204 e a resposta 403',
    '# o elemento leva 3 copias; cada entrega e o lote a confirmar',
    '# de 1/10 da largura a 3/12; em 1/12 da altura',
    '# escuta so em 127.0.0.1, nunca em 0.0.0.0',
    '# psd-tools 1.26.0 e Playwright 1.56.0',
    '# o efeito corrigido desde a 1.19',
    '# o branco de referencia D65, na norma IEC 61966-2-1',
    '# escala 0.5, fracao de 0.5 a 0.95 e -0.0; a conta da 0.99999994',
    '# contorna um bug do Windows; o conserto e do sistema',
    '# hoje, agora e antes; o processo novo e o velho',
    '# a familia passa a ser destes formatos e deixa de valer no passo 2',
    '# o que mudou desde a aprovacao, desde a decisao do DA',
    '# a copia leva a caixa; a fase e refeita; a fila rodada no fio',
    '# o relatorio e a revista; a decisao em duas etapas e 60 rodadas',
    '# em segundo plano; o item da proposta e o passo 3 da tela',
    '# noqa: F401',
    'x = "M7b, 0.9.6 e Duda em 03/12"',
    'x = """M7b\n# F8 (T4): a falha\n"""',
    'def f():\n    """O quadro do membro."""\n    "M7b, revisao do quadro"',
])
def test_aceita_o_que_vale_hoje(comentario):
    assert _padroes_em(comentario) == []


def _padroes_na_pagina(extensao, fonte):
    return sorted({a[1] for a in historia_do_arquivo('plugins/vapt/tela/tela' + extensao, fonte)})


@pytest.mark.parametrize('extensao, fonte, padroes', [
    # js: a linha, o bloco e o comentario depois do codigo
    ('.js', '// F8 (T4): a falha', ['item de trabalho']),
    ('.js', '// M7b, D1', ['item de trabalho', 'marco']),
    ('.js', '// F4 da critica de 10/12 (4.3): a legenda', ['data', 'item de trabalho', 'processo']),
    ('.js', '// a escolha (relato do KV A)', ['processo']),
    ('.js', '// tira a copia (resposta 2 do Duda)', ['pessoa', 'processo']),
    ('.js', '// a revis\u00e3o da barra', ['processo']),
    ('.js', 'x = 1; // 0.9.2 (B6): a janela estreita', ['item de trabalho', 'versao']),
    ('.js', 'x = 1; /* a janela (M7b) */ y = 2;', ['marco']),
    ('.js', '/*\n   a janela\n   (M7b)\n*/', ['marco']),
    ('.js', '/** 0.47: a janela */', ['versao']),
    ('.js', '/* a janela\n * 0.47: a outra\n */', ['versao']),
    # js: a marca partida entre duas linhas
    ('.js', '  // o corte fica a vista (fase\n  // D)', ['processo']),
    ('.js', 'x = 1; // a pagina deixou\n       // de ler a tabela', ['mudanca']),
    ('.js', '/* a pagina deixou\n   de ler a tabela */', ['mudanca']),
    ('.js', '/*\n * a pagina deixou\n * de ler a tabela\n */', ['mudanca']),
    # js: o comentario depois de string, regex literal, template e divisao com barra
    ('.js', "x = 'a // b'; // M7b", ['marco']),
    ('.js', 'x = "a /* b"; // M7b', ['marco']),
    ('.js', "x = 'a\\'// b'; // M7b", ['marco']),
    ('.js', "x = /[/]'/; // M7b", ['marco']),
    ('.js', 'x = /a\\/\\/"b/.test(y); // M7b', ['marco']),
    ('.js', 'x = a / b; // M7b / c', ['marco']),
    ('.js', 'x = (a) / 2 / 1; // M7b', ['marco']),
    ('.js', "x = `a ${{k: '}'}.k /* M7b */} // b`;", ['marco']),
    ('.js', 'x = `a ${`b ${1} // c`} d`; // M7b', ['marco']),
    # css
    ('.css', '/* F8 (T6): o menor texto */', ['item de trabalho']),
    ('.css', 'a { margin: 0; /* 0.13.0 (P3): a frase */ }', ['item de trabalho', 'versao']),
    ('.css', '/* a barra segue\n   igual (revisao\n   da fase D) */', ['processo']),
    ('.css', '/* a barra deixou\n * de encolher */', ['mudanca']),
    ('.css', '/* a revis\u00e3o da barra */', ['processo']),
    ('.css', '/* o fio do rodape, como no mockup */', ['processo']),
    ('.css', '[title="/*"] { margin: 0; } /* M7b */', ['marco']),
    ('.css', 'a { content: "\\"/*"; } /* M7b */', ['marco']),
    ('.css', "a { content: '\"'; } /* M7b */ b { content: '\"'; }", ['marco']),
    # html
    ('.html', '<!-- F7 (4.9): a vista -->', ['item de trabalho']),
    ('.html', '<p title="dica">Texto</p><!--M7b-->', ['marco']),
    ('.html', '<!--0.47: a vista-->', ['versao']),
    ('.html', '<p>\n  <!-- a barra deixou\n       de encolher -->\n</p>', ['mudanca']),
    # a marca que so o .py pode levar
    ('.js', 'const A = 11; // numero-neutro: px da tela', ['numero-neutro']),
    ('.js', '// N\u00famero-neutro: a coluna', ['numero-neutro']),
    ('.css', 'a { top: 11px; } /* numero-neutro: px da tela */', ['numero-neutro']),
    ('.html', '<!-- n\u00famero-neutro: a coluna -->', ['numero-neutro']),
])
def test_recusa_a_historia_na_pagina(extensao, fonte, padroes):
    assert _padroes_na_pagina(extensao, fonte + '\n') == padroes


@pytest.mark.parametrize('extensao, fonte', [
    ('.js', '// decisao 215: o passo 3 volta com a familia de antes, n 229 (2)'),
    ('.js', '// a pagina deixou\nx = 1;\n// de ler a tabela'),
    ('.js', '// a pagina deixou\n\n// de ler a tabela'),
    ('.js', '// a pagina deixou\n  // de ler a tabela'),
    ('.js', 'x = 1; // a pagina deixou\ny = 2; // de ler a tabela'),
    ('.js', 'x = "// M7b"; y = \'/* Duda */\'; z = "a\\"// 0.9.6";'),
    ('.js', 'x = /\\/\\/ M7b/; y = /[/] \\/* Duda/g;'),
    ('.js', 'if (a) /[//] M7b/.test(b);'),
    ('.js', 'x = `a \\`// M7b`;'),
    ('.js', 'x = `// M7b ${a / 2} /* Duda */ ${`// 0.9.6`} // F8`;'),
    ('.js', 'x = a / M7 / F8;'),
    ('.js', 'const M7b = "numero-neutro: Duda";'),
    ('.css', '.M7b { content: "/* Duda */"; } /* o acento */ [title=\'/* 0.9.6 */\'] { margin: 0; }'),
    ('.css', '/* o cinza sobre o chip, com 4,41:1 */ .F8 { margin: 0; }'),
    ('.html', '<p title="M7b">Duda, 0.9.6 e F8 (T4)</p> <!-- a vista --> <p>numero-neutro</p>'),
])
def test_aceita_o_que_vale_hoje_na_pagina(extensao, fonte):
    assert _padroes_na_pagina(extensao, fonte + '\n') == []


def test_o_numero_neutro_vale_so_no_py():
    assert _padroes_em('X = 11  # numero-neutro: a coluna do cabecalho', MOTOR + 'limites.py') == []
    assert _padroes_em('X = 11  # numero-neutro: a coluna do cabecalho') == []
    assert [a[:3] for a in historia_do_arquivo('plugins/vapt/tela/tela.js', 'x = 1;\n// numero-neutro: px\n')] == [
        (2, 'numero-neutro', 'numero-neutro')]


def test_a_excecao_vale_so_no_arquivo_e_no_trecho_dela():
    familia, laudo = MOTOR + 'derivacao/familia.py', MOTOR + 'laudo/regras.py'
    assert _padroes_em('# no empate, F1, F2, F3', familia) == []
    assert _padroes_em('# no empate, F1, F2, F3', laudo) == ['item de trabalho']
    assert _padroes_em('# o degrau F4', familia) == ['item de trabalho']
    assert _padroes_em('# B1 a B3 (bloqueante) e D1 a D8 (degradada)', laudo) == []
    assert _padroes_em('# B2, D7: o conserto pedido', laudo) == ['item de trabalho']
    assert _padroes_em('# (D4) o quadro do passo 3', laudo) == ['item de trabalho']
    assert _padroes_em('# F2 (0): a fala do DA', familia) == ['item de trabalho']
    assert _padroes_em('# F1, F2, F3 (M7b)', familia) == ['marco']
    cor = MOTOR + 'cor/__init__.py'
    assert _padroes_em('# (decisoes-v1.md,\n# 29/10, 8, revista em 31/10)', cor) == []
    assert _padroes_em('# (decisoes-v1.md, 29/10, 8, revista em 31/10)') == ['data']
    assert _padroes_em('# a regra revista em 31/10', cor) == ['data']
    chromium = MOTOR + 'chromium/navegador.py'
    assert _padroes_em('# o Chromium com janela da mesma revisao', chromium) == []
    assert _padroes_em('# o perfil da tela (revisao)', chromium) == ['processo']


@pytest.mark.parametrize('extensao, fonte, achados', [
    ('.js', '// o duplo clique, a tecla F2 ou Enter abre o texto', []),
    ('.js', '/* o duplo clique ou a tecla\n   F2 abre o texto */', []),
    ('.js', '// F2 (T3): a dica do passo 2', ['F2', 'T3']),
    ('.js', '// F2 (0): a fala do DA', ['F2']),
    ('.js', '// a tecla F2 (T3)', ['T3']),
    ('.js', '// a tecla F20 e a tecla F3', ['F20', 'F3']),
    ('.css', '/* a tecla F2 */', ['F2']),
])
def test_a_tecla_f2_passa_so_com_o_nome_de_tecla(extensao, fonte, achados):
    assert [a[1:3] for a in historia_do_arquivo('plugins/vapt/tela/tela' + extensao, fonte + '\n')] == [
        ('item de trabalho', marca) for marca in achados]


def test_a_excecao_libera_so_o_padrao_dela(monkeypatch):
    monkeypatch.setitem(globals(), 'EXCECOES', (('plantada', 'processo', {'': r'revisao da 0\.9\.6'}, 'teste'),))
    _excecoes_do_arquivo.cache_clear()
    try:
        assert _padroes_em('# a revisao da 0.9.6') == ['versao']
    finally:
        _excecoes_do_arquivo.cache_clear()


def test_o_achado_diz_a_linha_a_marca_e_o_trecho():
    fonte = ('x = 1\n\n\ndef f():\n    """O quadro.\n\n    A margem dele (M7b,\n    D2).\n    """\n'
             '    # a (0.9.6)\n    # b\n')
    assert [a[:3] for a in historia(unidades_py(fonte))] == [
        (7, 'marco', 'M7b'), (8, 'item de trabalho', 'D2'), (10, 'versao', '0.9.6')]
    assert historia(unidades_py(fonte))[0][3] == '"""O quadro. A margem dele (M7b, D2). """'


def test_o_leitor_separa_comentario_docstring_e_texto_de_codigo():
    fonte = ('"""modulo"""  # depois\n# um\n# dois\n\n# outro\nx = "# texto"  # fim\n# solto\n'
             'async def f():\n    "doc"\n    "texto"\n    y = """a\n    # b"""\n'
             'a = 1  # um\nb = 2  # dois\n       # tres\n')
    assert unidades_py(fonte) == [(1, ' depois'), (1, '"""modulo"""'), (2, ' um\n dois'), (5, ' outro'), (6, ' fim'),
                                  (7, ' solto'), (9, '    "doc"'), (13, ' um'), (14, ' dois\n tres')]


@pytest.mark.parametrize('extensao, fonte, achados', [
    ('.js', "x = '// M7b'; // M7b\n/* a\n * b (0.9.6,\n * F8) */\ny = `\n\n`; // c\n     // (Duda)\n",
     [(1, 'marco', 'M7b'), (3, 'versao', '0.9.6'), (4, 'item de trabalho', 'F8'), (8, 'pessoa', 'Duda')]),
    ('.js', '/*\n\n   0.47: a janela (fase\n   D) */\n', [(3, 'processo', 'fase D'), (3, 'versao', '0.47:')]),
    ('.css', '[title="/* M7b */"] {\n  margin: 0;\n}\n/* M7b */\n\n/* a\n   b (F8) */\n',
     [(4, 'marco', 'M7b'), (7, 'item de trabalho', 'F8')]),
    ('.html', '<p>M7b</p>\n<!-- a -->\n<!-- a\n\n  b (M7b) --><!-- F8 -->\n',
     [(5, 'item de trabalho', 'F8'), (5, 'marco', 'M7b')]),
])
def test_o_achado_diz_a_linha_na_pagina(extensao, fonte, achados):
    assert [a[:3] for a in historia_do_arquivo('plugins/vapt/tela/tela' + extensao, fonte)] == achados


def test_o_leitor_do_js_separa_comentario_e_codigo():
    fonte = ("'use strict'; // um\n              // dois\n  // tres\n  // quatro\n\n  // cinco\n"
             "x = '// seis'; /* seis */ // sete\n/** oito\n  * nove\n  dez */\nr = /[/*]'/; y = a / b; // onze\n"
             "t = `// a ${ {k: '}'}.k /* doze */ } ${`// b`} // c`;\n/* treze */ // quatorze\n/**/\n/// quinze")
    assert unidades_js(fonte) == [
        (1, ' um\n dois'), (3, ' tres\n quatro'), (6, ' cinco'), (7, ' seis '), (7, ' sete'),
        (8, ' oito\n nove\n  dez '), (11, ' onze'), (12, ' doze '), (13, ' quatorze'), (13, ' treze '), (14, ''),
        (15, ' quinze')]
    assert unidades_js('\ufeff// um\n\tx = 1;\t// dois\n// tres\n// quatro\n// cinco\n/*** seis\n\n * sete */') == [
        (1, ' um'), (2, ' dois'), (3, ' tres\n quatro\n cinco'), (6, ' seis\n\n sete ')]


def test_o_comentario_sem_lugar_na_fonte_derruba_o_leitor(monkeypatch):
    leitor = types.SimpleNamespace(tokens_js=lambda _fonte: ([], ['// um', '// M7b']))
    monkeypatch.setitem(globals(), '_leitor_da_pagina', lambda: leitor)
    with pytest.raises(AssertionError, match='sem lugar na fonte.*M7b'):
        unidades_js('// um\n')


def test_o_erro_de_leitura_diz_o_arquivo():
    with pytest.raises(Exception) as erro:
        historia_do_arquivo('plugins/vapt/tela/tela.js', "x = 'sem fim\n")
    assert erro.value.__notes__ == ['o arquivo que nao abriu: plugins/vapt/tela/tela.js']


def test_o_leitor_do_css_separa_comentario_e_codigo():
    fonte = ('/* um */\na { content: "/* um */ \\" /* dois */"; } /* um */\n/* dois\n * tres\n   quatro */\n'
             "b/**/.c { content: '/* cinco */' } /* cinco *//* seis */\n")
    assert unidades_css(fonte) == [(1, ' um '), (2, ' um '), (3, ' dois\n tres\n   quatro '), (6, ''), (6, ' cinco '),
                                   (6, ' seis ')]
    assert unidades_css('/* um\n/* dois */ /* tres */\na { content: "/* quatro */"; }\n/* quatro */') == [
        (1, ' um\n/* dois '), (2, ' tres '), (4, ' quatro ')]


def test_o_leitor_do_html_separa_comentario_e_texto():
    fonte = '<!doctype html>\n<p title="a -- b">um</p><!-- um --><!--dois-->\n<!-- tres\n\n     quatro > -->\n<b>-->'
    assert unidades_html(fonte) == [(2, ' um '), (2, 'dois'), (3, ' tres\n\n     quatro > ')]


def test_a_pagina_inteira_e_lida_e_cada_comentario_esta_na_linha_dele():
    assert 'plugins/vapt/tela' in AREAS_LIMPAS
    pagina = arquivos_da_area('plugins/vapt/tela')
    assert {os.path.splitext(a)[1] for a in pagina} == {'.js', '.css', '.html'}
    for arquivo in pagina:
        fonte = (RAIZ / arquivo).read_text(encoding='utf-8')
        unidades, linhas = LEITORES[os.path.splitext(arquivo)[1]](fonte), fonte.split('\n')
        assert unidades, arquivo
        for linha, texto in unidades:
            for k, parte in enumerate(texto.split('\n')):
                assert parte in linhas[linha - 1 + k], '%s:%d' % (arquivo, linha + k)
