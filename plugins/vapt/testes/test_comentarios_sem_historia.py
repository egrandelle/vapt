# -*- coding: utf-8 -*-
"""Os comentarios e as docstrings dizem a regra que vale e o porque dela. A historia (em que entrega entrou, quem pediu,
em que dia, quem reviu) fica no historico tecnico, no CHANGELOG e no git.

O que se le: cada comentario (o token COMMENT do tokenize) e cada docstring (pelo ast) dos arquivos de AREAS_LIMPAS. O
texto de codigo fica de fora: uma string que nao e docstring nunca conta. Comentarios em linhas seguidas, na mesma
coluna, sao lidos juntos, porque a frase quebra de linha. O texto e comparado sem acento.

O que falha: as marcas de PADROES. As palavras que tambem falam do tempo da tela, do job e da execucao (hoje, agora,
antes, novo, passa a, o numero de um passo, bug, conserto) nao falham aqui: quem revisa le essas a mao. O numero de
decisao fica, porque aponta o porque em docs/decisoes.md.

O que escapa: EXCECOES, cada uma com o motivo, a marca que ela libera e o trecho exato, por arquivo quando o termo so
vale nele. A excecao que nao libera mais nada falha tambem: ela sai da lista.

Como crescer: a area nova entra em AREAS_LIMPAS (uma pasta ou um arquivo). Um tipo de arquivo novo ganha em LEITORES a
funcao que devolve as unidades dele, na forma de unidades_py. Os padroes e as excecoes valem para todos.
Tudo e lido como texto, sem abrir o motor.
"""
import ast
import functools
import io
import os
import re
import tokenize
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
                          r'|^\s*v?0\.\d\d:',
                          re.I | re.M)),
    ('marco', re.compile(r'(?<![\w.])M\d{1,2}(?:[a-z]\d?)?(?!\w)'
                         r'|(?i:\b(?:neste|[nd]?o|proximo)\s+marco\b)')),
    # a letra e o numero do item de um plano ou de uma critica, com o subitem. O D vai ate 49, porque D50 e D65 sao
    # brancos de referencia; o A de 0 a 9 so fica de fora depois de papel ou folha
    ('item de trabalho', re.compile(r'(?<![\w.])(?:D(?:[1-4]\d|[1-9])|[BCEFGJKQRST]\d{1,2}'
                                    r'|(?<!papel\s)(?<!folha\s)A\d)(?:\.\d{1,2})?(?!\w|\.\d)'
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
                            r'|\bprototipos?\b'
                            r'|\brelatos?\s+d[eao]s?\b'
                            r'|\b(?:pergunta|passo|secao|item)\s+[a-z]?\d+\s+d[ao]\s+(?:plano|proposta)\b'
                            r'|\b(?:plano|proposta),\s+(?:pergunta|secao)\s+\d'
                            r'|\bscratchpad\b'
                            r'|\bimpeccable\b', re.I)),
    ('pessoa', re.compile(r'\bduda\b', re.I)),
    ('mudanca', re.compile(r'\bpass(?:ou|aram)\s+a\b|\bdeix(?:ou|aram)\s+de\b'
                           r'|\bdesde\s+as?\s+decis(?:ao|oes)\s+(?:n\s*o?\s*)?\d', re.I)),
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
    bloco = None
    for t in tokenize.generate_tokens(io.StringIO(fonte).readline):
        if t.type != tokenize.COMMENT:
            continue
        linha, coluna = t.start
        texto = re.sub(r'^#+', '', t.string)
        sozinho = not t.line[:coluna].strip()
        if bloco and sozinho and coluna == bloco['coluna'] and linha == bloco['linha'] + len(bloco['textos']):
            bloco['textos'].append(texto)
            continue
        bloco = {'linha': linha, 'coluna': coluna, 'textos': [texto]}
        saida.append(bloco)
    return sorted((u['linha'], '\n'.join(u['textos'])) if isinstance(u, dict) else u for u in saida)


# a extensao do arquivo -> a funcao que devolve as unidades dele
LEITORES = {'.py': unidades_py}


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


def historia(unidades, arquivo='', usadas=None):
    """[(linha, padrao, marca, trecho)] de cada marca de historia fora das excecoes. unidades: a saida de um leitor;
    usadas: um conjunto que recebe a chave de cada excecao que liberou uma marca."""
    achados = []
    for linha, original in unidades:
        texto = sem_acento(original)
        livres = [(chave, padrao, m.span()) for chave, padrao, rx in _excecoes_do_arquivo(arquivo)
                  for m in rx.finditer(texto)]
        for nome, rx in PADROES:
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
    """historia() da fonte de um arquivo, com o leitor da extensao dele."""
    return historia(LEITORES[os.path.splitext(arquivo)[1]](fonte), arquivo, usadas)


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
    '# o branco D50 do perfil',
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
