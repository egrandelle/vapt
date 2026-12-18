# -*- coding: utf-8 -*-
"""O protocolo do processo filho mora em vapt.base.protocolo e os sete filhos usam o mesmo objeto.

Cinco guardas:
  - os seis codigos, a linha de liberacao e o esquema da saida, com os valores escritos por extenso;
  - cada filho (e a plataforma, que escreve a linha de liberacao) expoe o MESMO objeto da base, e importar o modulo
    do filho nao roda o main dele;
  - nenhum outro arquivo do motor declara uma classe CodigoFilho nem atribui LINHA_LIBERAR ou ESQUEMA_SAIDA (AST);
  - a base importa so a biblioteca padrao e a propria base (AST);
  - um processo novo que importa vapt.base.protocolo nao carrega contratos nem jsonschema.
"""
import ast
import enum
import importlib
import json
import subprocess
import sys

import pytest

from apoio.job import PASTA_MOTOR, PASTA_PACOTE
from vapt import plataforma
from vapt.base import protocolo

FILHOS = ('vapt.render.filho', 'vapt.render.filho_pilhas', 'vapt.fontes.filho', 'vapt.cor.filho',
          'vapt.ds.silhueta_filho', 'vapt.leitor.filho', 'vapt.specs.filho')
NOMES_DO_PROTOCOLO = ('CodigoFilho', 'LINHA_LIBERAR', 'ESQUEMA_SAIDA')


# ------------------------------------------------------------------ os valores
def test_codigos_do_filho():
    assert issubclass(protocolo.CodigoFilho, enum.IntEnum)
    assert [(c.name, c.value) for c in protocolo.CodigoFilho] == [
        ('OK', 0), ('BUG', 1), ('ARGUMENTOS', 2), ('RECUSADO', 3), ('MEMORIA', 4), ('AUDITORIA', 5)]


def test_linha_de_liberacao_e_esquema_da_saida():
    assert protocolo.LINHA_LIBERAR == b'iniciar\n'
    assert protocolo.ESQUEMA_SAIDA == 'filho/1'


# ------------------------------------------------------------------ o mesmo objeto nos filhos
@pytest.mark.parametrize('modulo', FILHOS)
def test_filho_expoe_o_objeto_da_base(modulo):
    filho = importlib.import_module(modulo)
    for nome in NOMES_DO_PROTOCOLO:
        assert getattr(filho, nome) is getattr(protocolo, nome), (modulo, nome)


def test_plataforma_expoe_a_linha_da_base():
    assert plataforma.LINHA_LIBERAR is protocolo.LINHA_LIBERAR


# ------------------------------------------------------------------ nenhuma copia fora da base
def copias_do_protocolo(raiz):
    """['arquivo:linha o que'] de cada classe CodigoFilho e de cada atribuicao a LINHA_LIBERAR ou ESQUEMA_SAIDA nos .py
    de raiz, fora de base/protocolo.py. O import do nome da base nao conta."""
    achados = []
    for p in sorted(raiz.rglob('*.py')):
        rel = p.relative_to(raiz).as_posix()
        if '__pycache__' in p.parts or rel == 'base/protocolo.py':
            continue
        for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if isinstance(no, ast.ClassDef) and no.name == 'CodigoFilho':
                achados.append('%s:%d classe CodigoFilho' % (rel, no.lineno))
            alvos = (no.targets if isinstance(no, ast.Assign) else [no.target]
                     if isinstance(no, (ast.AnnAssign, ast.AugAssign)) else [])
            achados += ['%s:%d atribuicao a %s' % (rel, no.lineno, a.id)
                        for a in alvos if isinstance(a, ast.Name) and a.id in ('LINHA_LIBERAR', 'ESQUEMA_SAIDA')]
    return achados


def test_nenhuma_copia_do_protocolo_fora_da_base():
    assert copias_do_protocolo(PASTA_PACOTE) == []


def test_a_guarda_acha_a_copia(tmp_path):
    (tmp_path / 'base').mkdir()
    (tmp_path / 'base' / 'protocolo.py').write_text("LINHA_LIBERAR = b'iniciar\\n'\n", encoding='utf-8')
    (tmp_path / 'novo').mkdir()
    (tmp_path / 'novo' / 'filho.py').write_text(
        'import enum\n'
        'from vapt.base.protocolo import ESQUEMA_SAIDA, LINHA_LIBERAR\n'
        'class CodigoFilho(enum.IntEnum):\n'
        '    OK = 0\n'
        "LINHA_LIBERAR = b'iniciar\\n'\n"
        'def f():\n'
        "    ESQUEMA_SAIDA: str = 'filho/1'\n", encoding='utf-8')
    assert copias_do_protocolo(tmp_path) == [
        'novo/filho.py:3 classe CodigoFilho', 'novo/filho.py:5 atribuicao a LINHA_LIBERAR',
        'novo/filho.py:7 atribuicao a ESQUEMA_SAIDA']


# ------------------------------------------------------------------ a base so importa a biblioteca padrao
def imports_fora_da_base(fonte, modulo, pacote_init=False):
    """['linha nome'] de cada import de fonte que nao e da biblioteca padrao nem de vapt.base. O relativo e resolvido a
    partir de modulo."""
    pacote = modulo.split('.') if pacote_init else modulo.split('.')[:-1]
    achados = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            if no.level:
                origem = '.'.join(pacote[:len(pacote) - no.level + 1] + ([no.module] if no.module else []))
            else:
                origem = no.module or ''
            nomes = [origem + '.' + a.name if origem == 'vapt' else origem for a in no.names]
        else:
            continue
        achados += ['%d %s' % (no.lineno, n) for n in nomes if not _permitido(n)]
    return achados


def _permitido(nome):
    topo = nome.split('.')[0]
    return topo in sys.stdlib_module_names or nome == 'vapt.base' or nome.startswith('vapt.base.')


def test_a_base_importa_so_a_biblioteca_padrao():
    arquivos = sorted((PASTA_PACOTE / 'base').glob('*.py'))
    assert [p.name for p in arquivos] == ['__init__.py', 'protocolo.py']
    for p in arquivos:
        modulo = 'vapt.base' if p.name == '__init__.py' else 'vapt.base.' + p.stem
        assert imports_fora_da_base(p.read_text(encoding='utf-8'), modulo, p.name == '__init__.py') == [], p.name


def test_a_guarda_da_base_acha_todo_jeito_de_importar():
    fonte = ('import enum\n'
             'import vapt.limites\n'
             'from vapt import base, limites\n'
             'from vapt.base import protocolo\n'
             'from vapt.cor import filho\n'
             'from . import protocolo as p\n'
             'from .. import limites as l2\n'
             'def f():\n'
             '    import jsonschema\n'
             '    from ..contratos import gravar\n')
    assert imports_fora_da_base(fonte, 'vapt.base.protocolo') == [
        '2 vapt.limites', '3 vapt.limites', '5 vapt.cor', '7 vapt.limites', '9 jsonschema',
        '10 vapt.contratos']


# ------------------------------------------------------------------ o import da base e leve
SONDA = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import vapt.base.protocolo
nomes = sorted(n for n in sys.modules if n == 'vapt' or n.startswith(('vapt.', 'jsonschema', 'referencing')))
print(json.dumps(nomes))
'''


def test_importar_a_base_nao_carrega_contratos_nem_jsonschema():
    r = subprocess.run([sys.executable, '-I', '-B', '-c', SONDA, str(PASTA_MOTOR)], capture_output=True, text=True,
                       encoding='utf-8', timeout=120)
    assert r.returncode == 0, r.stderr
    carregados = set(json.loads(r.stdout.strip().splitlines()[-1]))
    assert carregados == {'vapt', 'vapt.base', 'vapt.base.protocolo'}
