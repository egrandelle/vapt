# -*- coding: utf-8 -*-
"""As regras do texto so existem no nucleo (vapt/texto/), lidas por AST, sem importar nada.

Fora do nucleo, quem precisa de uma regra do texto chama vapt.texto.regras. Uma copia nova quebra o teste. A varredura
ignora so texto/regras.py, o dono das regras: o resto de vapt/texto/ (texto/desenho.py, o __init__) e vigiado como o
motor, e uma regra copiada ali e acusada. Cada regra tem um marcador no codigo:
  - caixa: o texto 'ALL_CAPS' ou 'SMALL_CAPS', o pedido de caixa alta do trecho (pede_caixa_alta);
  - upper: a chamada .upper() sem argumento, com o que ela recebe; a chamada str.upper(x), com o x; e o upper usado
    como valor (map(str.upper, ...)), com o nome inteiro. A caixa alta do texto e a do nucleo (caixa_alta); as outras
    .upper() do motor sao de outra coisa e ficam na lista;
  - quebra: o texto '\\r\\n', a normalizacao de CR LF (normalizar_quebras); o replace cujo primeiro argumento tem CR,
    como replace; e a regex do modulo re cujo padrao tem CR ou o escape \\r, como re.<funcao>;
  - centro: o texto 'CENTER', e a chave 'LEFT' ou 'RIGHT' de uma tabela, a ancora e o alinhamento pela justificacao
    (ANCORA, FRACAO_DA_JUSTIFICACAO);
  - milesimos: a divisao por 1000 ou por um nome que comeca com MILESIMOS, e a multiplicacao por 0.001, o espacamento
    entre letras (milesimos_em_px);
  - face: o texto com a regra CSS '@font-face{', com ou sem espaco antes da chave (css_face). A frase que so cita o
    @font-face nao conta;
  - familia: a funcao chamada familia_css (familia_css).

Fora do nucleo ficam as copias conhecidas (CONHECIDAS), sem a linha, com a repeticao. Cada uma da outro resultado que
a regra do nucleo, ou nao e regra do texto. Uma a mais quebra o teste. Docstring nao conta.

O nucleo so importa vapt.limites, vapt.vocabulario, o proprio pacote vapt.texto e a biblioteca padrao
(sys.stdlib_module_names). Recusa vapt.render, vapt.tela, vapt.derivacao, vapt.briefing, vapt.fontes, o import
relativo e a biblioteca de fora."""
import ast
import re
import sys
from pathlib import Path

import vapt

RAIZ = Path(vapt.__file__).resolve().parent
NUCLEO = 'texto'
REGRAS = 'texto/regras.py'
CAIXAS = ('ALL_CAPS', 'SMALL_CAPS')
LADOS = ('LEFT', 'RIGHT')
MILESIMO = 0.001
FUNCOES_DE_REGEX = ('compile', 'sub', 'subn', 'split', 'match', 'search', 'fullmatch', 'findall', 'finditer')
FACE = re.compile(r'@font-face\s*\{')

# As copias de hoje fora do nucleo, ['arquivo marcador detalhe'] em ordem:
#   - fontes/casamento.py upper t e upper texto: texto_do_trecho e caracteres_que_faltam usam str.upper, que muda o
#     tamanho do texto ('ß' vira 'SS', 'ﬁ' vira 'FI'); o render desenha caixa_alta, que guarda o 'ß' e o 'ﬁ'. A
#     divergencia e pergunta ao Duda (test_texto_corpus.py, os xfail da caixa alta);
#   - derivacao/quebras.py centro e fontes/medicao.py centro: caixa_medida e tinta_do_bloco decidem pela justificacao
#     com startswith('CENTER') e startswith('RIGHT'), que difere da tabela para 'CENTER_X' ou 'RIGHT_X';
#   - tela/estado.py centro CENTER, LEFT e RIGHT: ALINHAMENTOS, a tabela do palco, lida sem maiusculas e sem str():
#     'center' fica a esquerda no palco e no centro em alinhamento_da_justificacao;
#   - tela/estado.py quebra re.compile: SEPARADOR_DE_LINHA divide CR LF em duas quebras, e normalizar_quebras faz
#     dele uma so. Hoje nenhum codigo o usa;
#   - specs/digitados.py quebra re.compile: SEPARADOR, a lista de valores colada pelo DA (virgula, ponto e virgula ou
#     uma por linha), espelhada em JavaScript. Nao e texto de camada;
#   - specs/filho.py quebra replace: o trecho da folha de spec lido do PDF vira uma linha so, com CR e LF trocados por
#     espaco. Nao e texto de camada;
#   - ds/tokens.py milesimos: o tracking em em, arredondado em 6 casas, para os tokens do Design system;
#   - doctor/chromium.py face: a pagina do teste da fonte sintetica, com o peso 400 fixo e sem font-style;
#   - tela/estatico.py face e familia: a folha da tela, com a familia 'dsd-' + id, aspas duplas e o peso normal;
#   - as outras upper nao sao caixa alta do texto: a primeira letra da frase (diferenca, familia, galeria, estado,
#     funcoes), a justificacao (quebras.caixa_medida e medicao._just_da_linha), a sigla de UF (specs), o hexadecimal
#     do segredo (regressao) e a variavel de ambiente (tela/__init__).
CONHECIDAS = sorted([
    'derivacao/diferenca.py upper t[:1]',
    'derivacao/familia.py upper texto[0]',
    'derivacao/galeria.py upper texto[0]',
    'derivacao/quebras.py centro CENTER',
    "derivacao/quebras.py upper (camada.get('texto') or {}).get('justificacao') or 'LEFT'",
    'doctor/chromium.py face @font-face{',
    'ds/tokens.py milesimos MILESIMOS_DE_EM',
    'fontes/casamento.py upper t',
    'fontes/casamento.py upper texto',
    'fontes/medicao.py centro CENTER',
    "fontes/medicao.py upper justificacao or 'LEFT'",
    'regressao/executar.py upper trecho.hex()',
    'specs/digitados.py quebra re.compile',
    'specs/extrair.py upper p',
    'specs/extrair.py upper p',
    'specs/filho.py quebra replace',
    'tela/__init__.py upper k',
    'tela/estado.py centro CENTER',
    'tela/estado.py centro LEFT',
    'tela/estado.py centro RIGHT',
    'tela/estado.py quebra re.compile',
    'tela/estado.py upper frase[0]',
    'tela/estatico.py face @font-face{',
    'tela/estatico.py familia familia_css',
    'tela/funcoes.py upper t[:1]',
])


def _docstrings(arvore):
    """ids dos nos de docstring do modulo, das classes e das funcoes."""
    saida = set()
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            primeiro = no.body[0]
            if isinstance(primeiro, ast.Expr) and isinstance(primeiro.value, ast.Constant) \
                    and isinstance(primeiro.value.value, str):
                saida.add(id(primeiro.value))
    return saida


def _nome(no):
    if isinstance(no, ast.Name):
        return no.id
    if isinstance(no, ast.Attribute):
        return no.attr
    return ''


def _texto(no):
    """O valor do texto constante, ou None."""
    return no.value if isinstance(no, ast.Constant) and isinstance(no.value, str) else None


def _numero(no):
    return isinstance(no, ast.Constant) and isinstance(no.value, (int, float)) and not isinstance(no.value, bool)


def _marca_da_chamada(no):
    """(marcador, detalhe) da chamada que copia uma regra, ou None: str.upper(x), .upper() sem argumento, o replace
    de CR e a regex de CR. O '\\r\\n' sozinho ja conta como texto e fica fora daqui."""
    f = no.func
    if not isinstance(f, ast.Attribute):
        return None
    primeiro = _texto(no.args[0]) if no.args else None
    do_modulo = isinstance(f.value, ast.Name) and f.value.id
    if f.attr == 'upper' and not no.keywords:
        if not no.args:
            return 'upper', ast.unparse(f.value)
        if do_modulo == 'str' and len(no.args) == 1:
            return 'upper', ast.unparse(no.args[0])
        return None
    if primeiro is None or primeiro == '\r\n':
        return None
    if f.attr == 'replace' and '\r' in primeiro:
        return 'quebra', 'replace'
    if do_modulo == 're' and f.attr in FUNCOES_DE_REGEX and ('\r' in primeiro or '\\r' in primeiro):
        return 'quebra', 're.' + f.attr
    return None


def marcas(fonte):
    """[(linha, marcador, detalhe)] de cada marca de regra do texto no codigo, em ordem."""
    arvore = ast.parse(fonte)
    docs = _docstrings(arvore)
    chamadas = {id(no.func) for no in ast.walk(arvore) if isinstance(no, ast.Call)}
    saida = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Constant) and isinstance(no.value, str) and id(no) not in docs:
            if no.value in CAIXAS:
                saida.append((no.lineno, 'caixa', no.value))
            elif no.value == '\r\n':
                saida.append((no.lineno, 'quebra', '\\r\\n'))
            elif no.value == 'CENTER':
                saida.append((no.lineno, 'centro', no.value))
            elif FACE.search(no.value):
                saida.append((no.lineno, 'face', '@font-face{'))
        elif isinstance(no, ast.Call):
            marca = _marca_da_chamada(no)
            if marca:
                saida.append((no.lineno,) + marca)
        elif isinstance(no, ast.Attribute) and no.attr == 'upper' and id(no) not in chamadas:
            saida.append((no.lineno, 'upper', ast.unparse(no)))
        elif isinstance(no, ast.BinOp) and isinstance(no.op, ast.Div):
            d = no.right
            if (_numero(d) and d.value == 1000) or _nome(d).startswith('MILESIMOS'):
                saida.append((no.lineno, 'milesimos', ast.unparse(d)))
        elif isinstance(no, ast.BinOp) and isinstance(no.op, ast.Mult):
            saida += [(no.lineno, 'milesimos', ast.unparse(lado)) for lado in (no.left, no.right)
                      if _numero(lado) and lado.value == MILESIMO]
        elif isinstance(no, ast.Dict):
            saida += [(k.lineno, 'centro', k.value) for k in no.keys if _texto(k) in LADOS]
        elif isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef)) and no.name == 'familia_css':
            saida.append((no.lineno, 'familia', no.name))
    return sorted(saida)


def fora_do_nucleo(raiz=None):
    """['arquivo:linha marcador detalhe'] de cada marca fora de vapt/texto/regras.py, em ordem de arquivo e linha."""
    raiz = raiz or RAIZ
    achados = []
    for p in sorted(raiz.rglob('*.py')):
        rel = p.relative_to(raiz)
        if '__pycache__' in p.parts or rel.as_posix() == REGRAS:
            continue
        achados += ['%s:%d %s %s' % (rel.as_posix(), linha, marcador, detalhe)
                    for linha, marcador, detalhe in marcas(p.read_text(encoding='utf-8'))]
    return achados


def sem_linha(lista):
    """A lista de achados sem a linha, em ordem: ['arquivo marcador detalhe'], com a repeticao."""
    return sorted('%s %s' % (a.split(':')[0], a.split(' ', 1)[1]) for a in lista)


def test_regras_do_texto_so_no_nucleo():
    achados = fora_do_nucleo()
    assert sem_linha(achados) == CONHECIDAS, achados


def test_o_nucleo_tem_cada_regra():
    fonte = (RAIZ / NUCLEO / 'regras.py').read_text(encoding='utf-8')
    achadas = {marcador for _linha, marcador, _detalhe in marcas(fonte)}
    assert achadas == {'caixa', 'upper', 'quebra', 'centro', 'milesimos', 'face', 'familia'}, achadas


def _importados(fonte):
    """[nome do modulo] de cada import do codigo; o import relativo sai como '.', e o from vapt import x como
    vapt.x."""
    saida = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.Import):
            saida += [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom) and no.level:
            saida.append('.')
        elif isinstance(no, ast.ImportFrom):
            saida += ['vapt.' + a.name for a in no.names] if no.module == 'vapt' else [no.module]
    return saida


def imports_fora_da_regra(raiz=None):
    """['arquivo nome'] de cada import do nucleo fora da regra: o relativo, o do vapt que nao e limites, vocabulario
    nem o proprio vapt.texto, e o de fora da biblioteca padrao."""
    raiz = raiz or RAIZ
    saida = []
    for p in sorted((raiz / NUCLEO).rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        for nome in _importados(p.read_text(encoding='utf-8')):
            partes = nome.split('.')
            if partes[0] == 'vapt':
                certo = partes[1:2] in (['limites'], ['vocabulario'], [NUCLEO])
            else:
                certo = nome != '.' and partes[0] in sys.stdlib_module_names
            if not certo:
                saida.append('%s %s' % (p.relative_to(raiz).as_posix(), nome))
    return saida


def test_o_nucleo_so_importa_limites_vocabulario_o_proprio_pacote_e_a_biblioteca_padrao():
    assert imports_fora_da_regra() == []


def test_guarda_dos_imports_acha_cada_import_fora_da_regra(tmp_path):
    (tmp_path / NUCLEO).mkdir()
    (tmp_path / NUCLEO / 'regras.py').write_text(
        'import json\n'
        'import os.path\n'
        'from collections import abc\n'
        'from vapt import limites\n'
        'from vapt.vocabulario import motivos as vmot\n'
        'from vapt.texto import regras\n'
        'from vapt.texto.regras import ANCORA\n'
        'from vapt import texto\n'
        'import vapt.texto.desenho\n'
        'import numpy\n'
        'from PIL import Image\n'
        'from . import outro\n'
        'from vapt.render import execucao\n'
        'from vapt.fontes import casamento\n'
        'def f():\n'
        '    import fontTools\n'
        '    from vapt.tela import estado\n'
        '    return fontTools\n', encoding='utf-8')
    assert imports_fora_da_regra(tmp_path) == [
        'texto/regras.py numpy', 'texto/regras.py PIL', 'texto/regras.py .', 'texto/regras.py vapt.render',
        'texto/regras.py vapt.fontes', 'texto/regras.py fontTools', 'texto/regras.py vapt.tela']


def test_detector_pega_cada_marca_e_deixa_o_resto(tmp_path):
    """Um pacote plantado com cada copia da regra, e com o que nao conta."""
    (tmp_path / 'render').mkdir()
    (tmp_path / 'render' / 'a.py').write_text(
        '"""\'ALL_CAPS\', \'\\r\\n\', \'CENTER\', @font-face{ e s.upper() no texto nao contam"""\n'
        'def f(r, s, t):\n'
        '    """r.get(\'font_caps\') in (\'ALL_CAPS\', \'SMALL_CAPS\') na docstring nao conta"""\n'
        "    caps = r.get('font_caps') in ('ALL_CAPS', 'SMALL_CAPS')\n"
        "    u = s.upper() if caps else s.lower()\n"
        "    v = s.replace('\\r\\n', '\\n')\n"
        "    w = {'CENTER': 'middle'}.get(t, 'start')\n"
        "    x = float(r['tracking']) / 1000.0 * 2, r['kerning'] / MILESIMOS, r['k'] / 100\n"
        "    y = \"@font-face{font-family:'%s'}\" % t\n"
        "    z = s.upper('x'), 'ALL_CAPS ', 1000 / s\n"
        "    return caps, u, v, w, x, y, z\n"
        'def familia_css(p, i):\n'
        "    return p + i\n"
        'def g(s, t, xs):\n'
        "    a = str.upper(s), list(map(str.upper, xs)), t.upper\n"
        "    b = s.replace('\\r', '\\n'), re.split('[\\r\\n]', s), re.sub(r'\\r\\n?', ' ', s)\n"
        "    c = r['tracking'] * 0.001 * t, 1e-3 * t\n"
        "    d = {'LEFT': 'start', 'RIGHT': 'end'}, \"@font-face {src:url(x)}\"\n"
        "    e = s.replace('\\n', ' '), re.compile('[,;]'), s.split('\\r'), t * 0.01, {'TOP': 1}, 'LEFT'\n"
        "    h = 'o @font-face da face', str.upper(s, t), s.upper(t)\n"
        "    return a, b, c, d, e, h\n", encoding='utf-8')
    (tmp_path / 'texto').mkdir()
    (tmp_path / 'texto' / 'regras.py').write_text(
        "def f(r, s):\n    return r.get('font_caps') in ('ALL_CAPS',), s.upper(), s.replace('\\r\\n', '\\n')\n",
        encoding='utf-8')
    assert fora_do_nucleo(tmp_path) == [
        'render/a.py:4 caixa ALL_CAPS', 'render/a.py:4 caixa SMALL_CAPS', 'render/a.py:5 upper s',
        'render/a.py:6 quebra \\r\\n', 'render/a.py:7 centro CENTER', 'render/a.py:8 milesimos 1000.0',
        'render/a.py:8 milesimos MILESIMOS', 'render/a.py:9 face @font-face{', 'render/a.py:12 familia familia_css',
        'render/a.py:15 upper s', 'render/a.py:15 upper str.upper', 'render/a.py:15 upper t.upper',
        'render/a.py:16 quebra re.split', 'render/a.py:16 quebra re.sub', 'render/a.py:16 quebra replace',
        'render/a.py:17 milesimos 0.001', 'render/a.py:17 milesimos 0.001', 'render/a.py:18 centro LEFT',
        'render/a.py:18 centro RIGHT', 'render/a.py:18 face @font-face{']


# Cada forma de copiar uma regra, (marcador, codigo). A forma nova de cada regra tem a sua linha.
COPIAS = [
    ('caixa', "def _c(r):\n    return r.get('font_caps') == 'ALL_CAPS'\n"),
    ('upper', "def _c(s):\n    return s.upper()\n"),
    ('upper', "def _c(s):\n    return str.upper(s)\n"),
    ('upper', "def _c(xs):\n    return list(map(str.upper, xs))\n"),
    ('quebra', "def _c(s):\n    return s.replace('\\r\\n', '\\n')\n"),
    ('quebra', "def _c(s):\n    return s.replace('\\r', '\\n')\n"),
    ('quebra', "def _c(s):\n    import re\n    return re.split('[\\r\\n]', s)\n"),
    ('quebra', "def _c(s):\n    import re\n    return re.sub(r'\\r\\n?', '\\n', s)\n"),
    ('centro', "def _c(j):\n    return {'LEFT': 0.0, 'CENTER': 0.5}.get(j, 0.0)\n"),
    ('centro', "def _c(j):\n    return {'LEFT': 'start', 'RIGHT': 'end'}.get(j, 'start')\n"),
    ('milesimos', "def _c(t, c):\n    return t / 1000 * c\n"),
    ('milesimos', "def _c(t, c):\n    return t * 0.001 * c\n"),
    ('face', "def _c(f):\n    return \"@font-face{font-family:'%s'}\" % f\n"),
    ('face', "def _c(f):\n    return \"@font-face {font-family:'%s'}\" % f\n"),
    ('familia', "def familia_css(p, i):\n    return '%s-%s' % (p, i)\n"),
]


def test_uma_copia_nova_quebra_a_guarda(tmp_path):
    """A arvore do motor copiada, com uma copia nova de cada regra num arquivo de fora do nucleo: cada uma aparece a
    mais na lista, so com o marcador dela, e a guarda deixa de bater com CONHECIDAS."""
    for p in sorted(RAIZ.rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        alvo = tmp_path / p.relative_to(RAIZ)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(p.read_bytes())
    assert sem_linha(fora_do_nucleo(tmp_path)) == CONHECIDAS
    arquivo = tmp_path / 'render' / 'execucao.py'
    original = arquivo.read_bytes()
    for marcador, codigo in COPIAS:
        arquivo.write_bytes(original + b'\n' + codigo.encode('utf-8'))
        novos = [a for a in sem_linha(fora_do_nucleo(tmp_path)) if a.startswith('render/execucao.py ')]
        assert novos and {a.split(' ')[1] for a in novos} == {marcador}, (marcador, codigo, novos)
        assert sem_linha(fora_do_nucleo(tmp_path)) != CONHECIDAS, (marcador, codigo)
    arquivo.write_bytes(original)
    assert sem_linha(fora_do_nucleo(tmp_path)) == CONHECIDAS


def test_copia_nova_em_desenho_e_acusada_e_em_regras_nao(tmp_path):
    """A arvore do motor copiada: cada copia de COPIAS, posta no fim de texto/desenho.py, aparece na lista so com o
    marcador dela. A mesma copia no fim de texto/regras.py, o dono da regra, nao aparece."""
    for p in sorted(RAIZ.rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        alvo = tmp_path / p.relative_to(RAIZ)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(p.read_bytes())
    assert sem_linha(fora_do_nucleo(tmp_path)) == CONHECIDAS
    desenho = tmp_path / NUCLEO / 'desenho.py'
    regras = tmp_path / NUCLEO / 'regras.py'
    do_desenho, das_regras = desenho.read_bytes(), regras.read_bytes()
    for marcador, codigo in COPIAS:
        desenho.write_bytes(do_desenho + b'\n' + codigo.encode('utf-8'))
        novos = [a for a in sem_linha(fora_do_nucleo(tmp_path)) if a.startswith(NUCLEO + '/desenho.py ')]
        assert novos and {a.split(' ')[1] for a in novos} == {marcador}, (marcador, codigo, novos)
        desenho.write_bytes(do_desenho)
        regras.write_bytes(das_regras + b'\n' + codigo.encode('utf-8'))
        assert sem_linha(fora_do_nucleo(tmp_path)) == CONHECIDAS, (marcador, codigo)
        regras.write_bytes(das_regras)


def test_lista_sem_linha_guarda_a_repeticao():
    assert sem_linha(['b.py:9 upper s', 'a.py:30 centro CENTER', 'a.py:4 centro CENTER']) == [
        'a.py centro CENTER', 'a.py centro CENTER', 'b.py upper s']
