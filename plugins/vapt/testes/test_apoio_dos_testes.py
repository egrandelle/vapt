# -*- coding: utf-8 -*-
"""Guarda do apoio dos testes (C4): cada teste depende do pacote apoio/ e recebe a fixture do pytest pelo nome, nunca
de outro arquivo de teste. Lido por AST, sem importar nada:
  - nenhum .py da pasta de testes importa um test_*.py ou o conftest (import, from-import, importlib e __import__,
    e tambem o codigo em texto que um processo filho roda);
  - nenhuma fixture e importada de outro arquivo, nem trazida por atribuicao (modulo.fixture): a fixture de mais de um
    arquivo mora no conftest.py, e o pytest a entrega pelo nome.
Cada conferencia roda antes num texto plantado com a falha, para provar que o detector acha o que procura."""
import ast
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parent


def _arquivos():
    return sorted(p for p in PASTA.rglob('*.py') if '__pycache__' not in p.parts)


def _arvore(p):
    return ast.parse(p.read_text(encoding='utf-8'), filename=str(p))


def _de_teste(modulo):
    return any(x.startswith('test_') or x == 'conftest' for x in modulo.split('.'))


# o import no codigo em texto (python -c de um processo filho): uma linha que comeca com import ou from
IMPORT_EM_TEXTO = re.compile(r'^\s*(?:import\s+([\w.]+)|from\s+([\w.]+)\s+import\s+([\w.]+))', re.M)


def _imports_de_teste(arvore, texto=True):
    """(linha, modulo) de cada import de um test_* ou do conftest. texto: olha tambem as constantes de texto."""
    achados = []
    for no in ast.walk(arvore):
        if texto and isinstance(no, ast.Constant) and isinstance(no.value, str):
            for m in IMPORT_EM_TEXTO.finditer(no.value):
                nome = m.group(1) or m.group(2)
                if _de_teste(nome) or (m.group(3) and _de_teste(m.group(3))):
                    achados.append((no.lineno, nome if _de_teste(nome) else nome + '.' + m.group(3)))
        if isinstance(no, ast.Import):
            achados += [(no.lineno, a.name) for a in no.names if _de_teste(a.name)]
        elif isinstance(no, ast.ImportFrom):
            base = '.' * no.level + (no.module or '')
            if _de_teste(no.module or ''):
                achados.append((no.lineno, base))
            else:
                achados += [(no.lineno, base.rstrip('.') + '.' + a.name) for a in no.names if _de_teste(a.name)]
        elif isinstance(no, ast.Call) and no.args and isinstance(no.args[0], ast.Constant) \
                and isinstance(no.args[0].value, str):
            f = no.func
            nome = f.attr if isinstance(f, ast.Attribute) else getattr(f, 'id', '')
            if nome in ('import_module', '__import__') and _de_teste(no.args[0].value):
                achados.append((no.lineno, no.args[0].value))
    return achados


def _e_fixture(decorador):
    alvo = decorador.func if isinstance(decorador, ast.Call) else decorador
    return (isinstance(alvo, ast.Attribute) and alvo.attr == 'fixture') or \
        (isinstance(alvo, ast.Name) and alvo.id == 'fixture')


def _fixtures(arvore):
    return {no.name for no in ast.walk(arvore) if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef))
            and any(_e_fixture(d) for d in no.decorator_list)}


def _modulo(p):
    """Os nomes pelos quais o arquivo se importa: o caminho pontuado a partir da pasta de testes e, fora de pacote, o
    nome solto (o pytest poe a pasta do arquivo no sys.path)."""
    partes = p.relative_to(PASTA).with_suffix('').parts
    nomes = {'.'.join(partes)}
    if not (p.parent / '__init__.py').exists():
        nomes.add(partes[-1])
    if partes[-1] == '__init__':
        nomes.add('.'.join(partes[:-1]))
    return nomes


def _pacote(p):
    partes = list(p.relative_to(PASTA).with_suffix('').parts[:-1])
    return partes


def _origem(no, p):
    """O modulo de um from-import, resolvido a partir do arquivo p quando relativo."""
    if not no.level:
        return no.module or ''
    pacote = _pacote(p)
    pacote = pacote[:len(pacote) - (no.level - 1)] if no.level > 1 else pacote
    return '.'.join(pacote + ([no.module] if no.module else []))


def _fixtures_importadas(arvore, p, fixtures_por_modulo):
    """(linha, modulo, nome) de cada fixture que o arquivo traz de outro modulo da pasta de testes."""
    achados = []
    apelidos = {}
    for no in ast.walk(arvore):
        if isinstance(no, ast.ImportFrom):
            origem = _origem(no, p)
            for a in no.names:
                if a.name == '*' and fixtures_por_modulo.get(origem):
                    achados.append((no.lineno, origem, '*'))
                elif a.name in fixtures_por_modulo.get(origem, ()):
                    achados.append((no.lineno, origem, a.name))
                sub = (origem + '.' if origem else '') + a.name
                if sub in fixtures_por_modulo:
                    apelidos[a.asname or a.name] = sub
        elif isinstance(no, ast.Import):
            for a in no.names:
                if a.name in fixtures_por_modulo:
                    apelidos[a.asname or a.name.split('.')[0]] = a.name if a.asname else a.name.split('.')[0]
    for no in ast.walk(arvore):
        if isinstance(no, ast.Assign) and isinstance(no.value, ast.Attribute) \
                and isinstance(no.value.value, ast.Name) and no.value.value.id in apelidos:
            origem = apelidos[no.value.value.id]
            if no.value.attr in fixtures_por_modulo.get(origem, ()):
                achados.append((no.lineno, origem, no.value.attr))
    return achados


def _mapa_de_fixtures(arvores):
    mapa = {}
    for p, arvore in arvores.items():
        nomes = _fixtures(arvore)
        for m in _modulo(p):
            mapa.setdefault(m, set()).update(nomes)
    return mapa


def test_nenhum_arquivo_importa_um_teste_ou_o_conftest():
    plantado = ast.parse('import test_x\nfrom conftest import a\nfrom e2e import test_y\nfrom . import conftest\n'
                         'import importlib\nimportlib.import_module("test_z")\nfrom apoio import pagina\n'
                         'from apoio.job import gravar\n'
                         'codigo = "import sys" + chr(10) + "import test_w as t"\n')
    assert sorted(m for _l, m in _imports_de_teste(plantado)) == sorted(
        ['test_x', 'conftest', 'e2e.test_y', '.conftest', 'test_z', 'test_w'])
    arquivos = _arquivos()
    assert len(arquivos) > 100 and PASTA / 'conftest.py' in arquivos and PASTA / 'apoio' / 'pagina.py' in arquivos
    # este arquivo leva o texto plantado: so os imports de verdade dele contam
    achados = ['%s:%d %s' % (p.relative_to(PASTA).as_posix(), linha, m)
               for p in arquivos for linha, m in _imports_de_teste(_arvore(p), texto=p != Path(__file__).resolve())]
    assert not achados, achados


def test_nenhuma_fixture_vem_de_outro_arquivo():
    arvores = {PASTA / 'conftest.py': ast.parse('import pytest\n@pytest.fixture\ndef job(): pass\n'),
               PASTA / 'apoio' / 'x.py': ast.parse('from pytest import fixture\n@fixture(scope="module")\n'
                                                     'def pagina(): pass\ndef abrir(): pass\n'),
               PASTA / 'test_plantado.py': ast.parse('from conftest import job\nfrom apoio.x import abrir\n'
                                                     'from apoio import x as ax\npagina = ax.pagina\n')}
    mapa = _mapa_de_fixtures(arvores)
    achados = _fixtures_importadas(arvores[PASTA / 'test_plantado.py'], PASTA / 'test_plantado.py', mapa)
    assert [(m, n) for _l, m, n in achados] == [('conftest', 'job'), ('apoio.x', 'pagina')]
    arvores = {p: _arvore(p) for p in _arquivos()}
    mapa = _mapa_de_fixtures(arvores)
    assert 'pw' in mapa['conftest'] and 'pessoa' in mapa['conftest']
    achados = ['%s:%d %s.%s' % (p.relative_to(PASTA).as_posix(), linha, m, n)
               for p, arvore in arvores.items() for linha, m, n in _fixtures_importadas(arvore, p, mapa)]
    assert not achados, achados
