# -*- coding: utf-8 -*-
"""A leitura das escalas da transformacao so existe no nucleo (vapt/layout/), lida por AST, sem importar nada.

Fora do nucleo, quem precisa das escalas chama vapt.layout.transformacao.escalas, e quem leva um ponto ou uma caixa
chama ponto, caixa ou levar_caixa. Uma copia nova da leitura quebra o teste. A leitura tem quatro formas:
  - get: a chamada .get('sx', falta) ou .get('sy', falta), a escala do eixo com s no lugar;
  - get1: a chamada .get('sx') ou .get('sy'), sem o valor de falta;
  - subscrito: tr['sx'] ou tr['sy'] lido. Gravar (tr['sx'] = v) nao e leitura, e o dict criado com a chave tambem
    nao;
  - in: 'sx' in tr ou 'sx' not in tr, e o mesmo com 'sy'.

A pasta vapt/ds/ fica fora: os tokens do Design system leem esc.get('sx') e dec.get('sy') de outra coisa, a escala
da camada sobre a imagem original e a decomposicao da matriz do texto, nao a transformacao do elemento.

Fora do nucleo ficam leituras conhecidas (CONHECIDAS), sem a linha, com a repeticao. Uma a mais quebra o teste.
Docstring e texto nao contam."""
import ast
from pathlib import Path

import vapt

RAIZ = Path(vapt.__file__).resolve().parent
NUCLEO = 'layout'
FORA = ('ds',)
CHAVES = ('sx', 'sy')

# As leituras de hoje fora do nucleo, ['arquivo forma chave'] em ordem. Nenhuma e copia da conta do nucleo:
#   - leitor/extrair.py le dec['sx'] e dec['sy'] da decomposicao da matriz do texto no PSD (decompor), outra coisa;
#   - render/derivado.py pergunta se a transformacao tem sx ou sy ('sx' in tr), para conferir o esticado
#     (_caixas_conferem) e barrar o texto esticado. A escala em si vem de transf.escalas.
CONHECIDAS = sorted(
    ['leitor/extrair.py subscrito sx'] + ['leitor/extrair.py subscrito sy'] * 3
    + ['render/derivado.py in sx'] * 2 + ['render/derivado.py in sy'] * 2)


def _chave(no):
    return no.value if isinstance(no, ast.Constant) and no.value in CHAVES else None


def leituras(fonte):
    """[(linha, forma, chave)] de cada leitura das escalas no codigo, em ordem."""
    saida = []
    for no in ast.walk(ast.parse(fonte)):
        if (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr == 'get'
                and len(no.args) in (1, 2) and not no.keywords and _chave(no.args[0])):
            saida.append((no.lineno, 'get' if len(no.args) == 2 else 'get1', no.args[0].value))
        elif isinstance(no, ast.Subscript) and isinstance(no.ctx, ast.Load) and _chave(no.slice):
            saida.append((no.lineno, 'subscrito', no.slice.value))
        elif isinstance(no, ast.Compare) and _chave(no.left):
            if any(isinstance(op, (ast.In, ast.NotIn)) for op in no.ops):
                saida.append((no.lineno, 'in', no.left.value))
    return sorted(saida)


def fora_do_nucleo(raiz=None):
    """['arquivo:linha forma chave'] de cada leitura fora de vapt/layout/ e de vapt/ds/, em ordem de arquivo e
    linha."""
    raiz = raiz or RAIZ
    achados = []
    for p in sorted(raiz.rglob('*.py')):
        rel = p.relative_to(raiz)
        if '__pycache__' in p.parts or rel.parts[0] == NUCLEO or rel.parts[0] in FORA:
            continue
        achados += ['%s:%d %s %s' % (rel.as_posix(), linha, forma, chave)
                    for linha, forma, chave in leituras(p.read_text(encoding='utf-8'))]
    return achados


def sem_linha(lista):
    """A lista de achados sem a linha, em ordem: ['arquivo forma chave'], com a repeticao."""
    return sorted('%s %s' % (a.split(':')[0], a.split(' ', 1)[1]) for a in lista)


def test_leitura_das_escalas_so_no_nucleo():
    achados = fora_do_nucleo()
    assert sem_linha(achados) == CONHECIDAS, achados


def test_o_nucleo_le_as_duas_escalas():
    fonte = (RAIZ / NUCLEO / 'transformacao.py').read_text(encoding='utf-8')
    assert [(forma, chave) for _linha, forma, chave in leituras(fonte)] == [('get', 'sx'), ('get', 'sy')]


def test_detector_pega_cada_forma_e_deixa_o_resto(tmp_path):
    """Um pacote plantado com cada forma da leitura, e com o que nao conta."""
    (tmp_path / 'render').mkdir()
    (tmp_path / 'render' / 'a.py').write_text(
        '"""tr.get(\'sx\', tr[\'s\']) no texto nao conta"""\n'
        "def f(tr, esc):\n"
        "    sx = tr.get('sx', tr['s'])\n"
        "    sy = float(x['transformacao'].get(\"sy\", 1.0))\n"
        "    a, b = esc.get('sx'), esc.get('sy')\n"
        "    c = 'sx' in tr and tr['sx']\n"
        "    d = 'sy' not in tr or tr['sy']\n"
        "    tr['sx'] = 1.0\n"
        "    e = {'sx': 1.0, 'sy': 2.0}\n"
        "    g = tr.get('s', 1.0), tr['s'], 's' in tr, tr.get(sx=1)\n"
        "    return sx, sy, a, b, c, d, e, g\n", encoding='utf-8')
    (tmp_path / 'layout').mkdir()
    (tmp_path / 'layout' / 't.py').write_text("def f(tr):\n    return tr.get('sx', tr['s']), tr['sy']\n",
                                              encoding='utf-8')
    (tmp_path / 'ds').mkdir()
    (tmp_path / 'ds' / 'tokens.py').write_text("def f(esc):\n    return esc.get('sx'), esc['sy']\n",
                                               encoding='utf-8')
    assert fora_do_nucleo(tmp_path) == [
        'render/a.py:3 get sx', 'render/a.py:4 get sy', 'render/a.py:5 get1 sx', 'render/a.py:5 get1 sy',
        'render/a.py:6 in sx', 'render/a.py:6 subscrito sx', 'render/a.py:7 in sy', 'render/a.py:7 subscrito sy']


def test_lista_sem_linha_guarda_a_repeticao():
    assert sem_linha(['b.py:9 in sx', 'a.py:30 get1 sy', 'a.py:4 get1 sy']) == [
        'a.py get1 sy', 'a.py get1 sy', 'b.py in sx']
