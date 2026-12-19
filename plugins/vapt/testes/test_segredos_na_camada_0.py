# -*- coding: utf-8 -*-
"""O detector de segredos mora em vapt.segredos, na camada 0, e quem monta saida para o Claude importa de la.

Guardas:
  - vapt.sugestao.segredos nao existe, nem como reexport: o nome nao resolve e o arquivo nao esta la;
  - os seis importadores do motor usam vapt.segredos, quatro no topo e dois dentro de funcao,
    e nenhum arquivo do motor nem dos testes importa vapt.sugestao.segredos (AST, qualquer forma de import), com o
    detector provado numa arvore plantada;
  - o modulo de cada importador guarda o MESMO objeto do dono (is), de modo que um teste que troque o nome no modulo
    do importador troca o que o codigo usa;
  - cada classe e funcao do detector tem uma definicao so, em vapt/segredos.py;
  - o dono importa so a biblioteca padrao e a camada 0 (limites e rastro no topo, contratos dentro de funcao), e em
    processo novo nao carrega a sugestao, a CLI, o humano, os contratos nem o jsonschema.
"""
import ast
import importlib
import importlib.util
import json
import subprocess
import sys

import pytest

from apoio.job import PASTA_MOTOR, PASTA_PACOTE
from vapt import segredos
from vapt.sugestao import envelope, miniaturas, pacote
from vapt.sugestao import specs as sugestao_specs

DONO = 'segredos.py'
# arquivo -> se o import fica no topo (False) ou dentro de uma funcao (True)
IMPORTADORES_DO_MOTOR = {'sugestao/envelope.py': False, 'sugestao/miniaturas.py': False, 'sugestao/pacote.py': False,
                         'sugestao/specs.py': False, 'specs/modelo.py': True, 'regressao/executar.py': True}
NOMES_DO_DETECTOR = ('Detector', 'Achado', 'Padrao', 'ErroPadrao', 'compilar', 'detector_padrao', 'gravar_bloqueios',
                     'linhas_para_o_da', 'padroes_do_registro', 'entropia_bits', 'normalizar')
# 'normalizar' e nome comum a outros modulos: so as definicoes do detector contam
NOMES_UNICOS = tuple(n for n in NOMES_DO_DETECTOR if n != 'normalizar')


# ------------------------------------------------------------------ o caminho vapt.sugestao.segredos nao existe
def test_a_sugestao_nao_tem_o_modulo_de_segredos():
    assert importlib.util.find_spec('vapt.segredos') is not None
    assert importlib.util.find_spec('vapt.sugestao.segredos') is None
    assert not (PASTA_PACOTE / 'sugestao' / 'segredos.py').exists()
    with pytest.raises(ImportError):
        importlib.import_module('vapt.sugestao.segredos')


def test_nada_na_sugestao_guarda_um_nome_do_detector():
    for modulo in (envelope, miniaturas, pacote, sugestao_specs):
        for nome in NOMES_DO_DETECTOR:
            assert not hasattr(modulo, nome), (modulo.__name__, nome)


# ------------------------------------------------------------------ o mesmo objeto
@pytest.mark.parametrize('modulo', [envelope, miniaturas, pacote, sugestao_specs], ids=lambda m: m.__name__)
def test_o_importador_guarda_o_mesmo_modulo_do_dono(modulo):
    assert modulo.segredos is segredos


@pytest.mark.parametrize('nome', NOMES_DO_DETECTOR)
def test_cada_nome_do_detector_nasce_no_dono(nome):
    objeto = getattr(segredos, nome)
    assert getattr(objeto, '__module__', 'vapt.segredos') == 'vapt.segredos', nome


# ------------------------------------------------------------------ quem importa
def _importacoes(fonte, pacote_do_arquivo):
    """[(linha, nome importado, dentro de funcao)] de todo import, com o relativo resolvido a partir de
    pacote_do_arquivo (lista de partes do pacote do arquivo)."""
    saida = []

    def visitar(no, em_funcao):
        em_funcao = em_funcao or isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda))
        if isinstance(no, ast.Import):
            saida.extend((no.lineno, a.name, em_funcao) for a in no.names)
        elif isinstance(no, ast.ImportFrom):
            if no.level:
                base = pacote_do_arquivo[:len(pacote_do_arquivo) - no.level + 1]
                origem = '.'.join(base + ([no.module] if no.module else []))
            else:
                origem = no.module or ''
            saida.extend((no.lineno, origem + '.' + a.name, em_funcao) for a in no.names)
        for filho in ast.iter_child_nodes(no):
            visitar(filho, em_funcao)
    visitar(ast.parse(fonte), False)
    return saida


def importadores_do_dono(raiz, pelo_caminho_removido=False):
    """['arquivo:linha nome'] de cada import de vapt.segredos nos .py de raiz, na ordem de arquivo e linha. Com
    pelo_caminho_removido, o alvo e vapt.sugestao.segredos."""
    alvo = 'vapt.sugestao.segredos' if pelo_caminho_removido else 'vapt.segredos'
    achados = []
    for p in sorted(raiz.rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        rel = p.relative_to(raiz)
        pacote_do_arquivo = ['vapt'] + list(rel.with_suffix('').parts)[:-1]
        for linha, nome, _dentro in _importacoes(p.read_text(encoding='utf-8'), pacote_do_arquivo):
            if nome == alvo or nome.startswith(alvo + '.'):
                achados.append('%s:%d %s' % (rel.as_posix(), linha, nome))
    return sorted(achados)


def test_o_detector_acha_todo_jeito_de_importar_o_dono_e_o_caminho_removido(tmp_path):
    (tmp_path / 'sugestao').mkdir()
    (tmp_path / 'sugestao' / '__init__.py').write_text('', encoding='utf-8')
    (tmp_path / 'sugestao' / 'a.py').write_text(
        '"""from vapt.sugestao import segredos no texto nao conta"""\n'
        'TEXTO = "import vapt.sugestao.segredos"\n'
        'from vapt.sugestao import segredos\n'
        'from vapt.sugestao import segredos as s\n'
        'import vapt.sugestao.segredos\n'
        'from . import segredos as r\n'
        'from .segredos import Detector\n'
        'from vapt import segredos as novo\n'
        'from vapt.segredos import Detector as D\n'
        'def f():\n'
        '    from .. import segredos as tambem_novo\n'
        '    from vapt.sugestao import segredos_extra\n', encoding='utf-8')
    (tmp_path / 'b.py').write_text('from vapt.sugestao import envelope\nimport vapt.segredos\n', encoding='utf-8')
    assert importadores_do_dono(tmp_path, pelo_caminho_removido=True) == [
        'sugestao/a.py:3 vapt.sugestao.segredos', 'sugestao/a.py:4 vapt.sugestao.segredos',
        'sugestao/a.py:5 vapt.sugestao.segredos', 'sugestao/a.py:6 vapt.sugestao.segredos',
        'sugestao/a.py:7 vapt.sugestao.segredos.Detector']
    assert importadores_do_dono(tmp_path) == [
        'b.py:2 vapt.segredos', 'sugestao/a.py:11 vapt.segredos', 'sugestao/a.py:8 vapt.segredos',
        'sugestao/a.py:9 vapt.segredos.Detector']


def test_nenhum_arquivo_do_motor_nem_dos_testes_importa_o_caminho_removido():
    assert importadores_do_dono(PASTA_PACOTE, pelo_caminho_removido=True) == []
    assert importadores_do_dono(PASTA_MOTOR.parent / 'testes', pelo_caminho_removido=True) == []


def test_os_seis_importadores_do_motor_usam_o_dono_no_topo_ou_dentro_da_funcao_certos():
    for rel, em_funcao in IMPORTADORES_DO_MOTOR.items():
        pacote_do_arquivo = ['vapt'] + list(PASTA_PACOTE.joinpath(rel).relative_to(PASTA_PACOTE)
                                            .with_suffix('').parts)[:-1]
        usos = [(linha, dentro) for linha, nome, dentro in _importacoes(
            (PASTA_PACOTE / rel).read_text(encoding='utf-8'), pacote_do_arquivo) if nome == 'vapt.segredos']
        assert len(usos) == 1, (rel, usos)
        assert usos[0][1] is em_funcao, (rel, usos)


def test_so_os_seis_importam_o_dono_no_motor():
    achados = {a.split(':')[0] for a in importadores_do_dono(PASTA_PACOTE)}
    assert achados == set(IMPORTADORES_DO_MOTOR)


# ------------------------------------------------------------------ uma definicao so
def definicoes(raiz, nomes=NOMES_UNICOS, dono=DONO):
    """['arquivo:linha classe|def nome'] de cada classe ou funcao com um dos nomes nos .py de raiz, fora de dono."""
    achados = []
    for p in sorted(raiz.rglob('*.py')):
        rel = p.relative_to(raiz).as_posix()
        if '__pycache__' in p.parts or rel == dono:
            continue
        for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if isinstance(no, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.name in nomes:
                achados.append('%s:%d %s %s' % (rel, no.lineno, 'classe' if isinstance(no, ast.ClassDef) else 'def',
                                                no.name))
    return sorted(achados)


def test_nenhuma_segunda_definicao_do_detector_no_motor():
    assert definicoes(PASTA_PACOTE) == []
    assert definicoes(PASTA_PACOTE, dono='nao_existe.py') != []  # o dono tem todas


def test_a_guarda_de_definicoes_acha_a_copia(tmp_path):
    (tmp_path / 'sugestao').mkdir()
    (tmp_path / 'sugestao' / 'segredos.py').write_text('class Detector:\n    pass\n'
                                                       'class Outra:\n    def gravar_bloqueios(self):\n        pass\n'
                                                       'def compilar(x):\n    return x\n', encoding='utf-8')
    (tmp_path / 'segredos.py').write_text('class Detector:\n    pass\n', encoding='utf-8')
    assert definicoes(tmp_path) == ['sugestao/segredos.py:1 classe Detector',
                                    'sugestao/segredos.py:4 def gravar_bloqueios',
                                    'sugestao/segredos.py:6 def compilar']


# ------------------------------------------------------------------ o dono e de camada 0
def _imports_do_dono():
    fonte = (PASTA_PACOTE / DONO).read_text(encoding='utf-8')
    return [(nome, dentro) for _linha, nome, dentro in _importacoes(fonte, ['vapt'])]


def test_o_dono_importa_so_a_biblioteca_padrao_e_a_camada_0():
    de_fora = [(n, d) for n, d in _imports_do_dono() if n.split('.')[0] not in sys.stdlib_module_names]
    assert sorted(de_fora) == [('vapt.contratos', True), ('vapt.limites', False), ('vapt.rastro', False)]


SONDA = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import importlib
importlib.import_module(sys.argv[2])
print(json.dumps(sorted(n for n in sys.modules if n == 'vapt' or n.startswith(('vapt.', 'jsonschema')))))
'''


def _carregados(modulo):
    r = subprocess.run([sys.executable, '-I', '-B', '-c', SONDA, str(PASTA_MOTOR), modulo], capture_output=True,
                       text=True, encoding='utf-8', timeout=120)
    assert r.returncode == 0, r.stderr
    return set(json.loads(r.stdout.strip().splitlines()[-1]))


def test_importar_o_dono_em_processo_novo_carrega_so_o_dono_o_limites_e_o_rastro():
    carregados = _carregados('vapt.segredos')
    assert carregados == _carregados('vapt.limites') | _carregados('vapt.rastro') | {'vapt.segredos'}
    for nome in carregados:
        assert not nome.startswith(('vapt.sugestao', 'vapt.cli', 'vapt.humano', 'vapt.contratos', 'jsonschema')), nome
