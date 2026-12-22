# -*- coding: utf-8 -*-
"""A trava, o erro e o estado do job moram em vapt.estado_do_job, e ds e entrega nao importam o job.

Cinco guardas:
  - vapt.job.nucleo reexporta os MESMOS objetos (is), porque `except nucleo.ErroJob` so pega o erro levantado pela
    camada 0 se os dois nomes forem a mesma classe;
  - o erro e a trava se comportam numa pasta temporaria com a mensagem e o o_que_fazer que o DA le;
  - nenhum outro arquivo do motor define ErroJob, Trava nem pid_da_trava (AST);
  - o job importa ds e entrega; eles nao podem importar o job de volta (AST, qualquer forma de import, no topo ou em
    funcao), e o detector achou a arvore plantada;
  - estado_do_job importa so a biblioteca padrao e tres modulos da camada 0 (AST), e um processo novo que o importa
    nao carrega nenhum modulo do job.
"""
import ast
import json
import os
import subprocess
import sys
from argparse import Namespace

import pytest

from apoio.job import PASTA_MOTOR, PASTA_PACOTE
from vapt import caminhos_do_job, estado_do_job
from vapt.job import nucleo
from vapt.resultado import Codigo

NOMES = ('ErroJob', 'Trava', 'pid_da_trava', 'conferir_job', 'ler_estado', 'caminho_estado')


# ------------------------------------------------------------------ o mesmo objeto
@pytest.mark.parametrize('nome', NOMES)
def test_o_job_reexporta_o_mesmo_objeto(nome):
    assert getattr(nucleo, nome) is getattr(estado_do_job, nome), nome


@pytest.mark.parametrize('nome', ('ErroJob', 'Trava'))
def test_a_classe_nasce_na_camada_0(nome):
    assert getattr(estado_do_job, nome).__module__ == 'vapt.estado_do_job'


def test_o_nucleo_pega_o_erro_levantado_pela_camada_0(tmp_path):
    with pytest.raises(nucleo.ErroJob):
        estado_do_job.conferir_job(tmp_path)
    with pytest.raises(estado_do_job.ErroJob):
        nucleo.ler_estado(tmp_path)


# ------------------------------------------------------------------ o comportamento, numa pasta temporaria
def _job(tmp_path):
    (tmp_path / caminhos_do_job.ESTADO).write_text('{}', encoding='utf-8')
    return tmp_path


def test_pasta_sem_estado_recusa_com_a_mensagem_do_job(tmp_path):
    with pytest.raises(estado_do_job.ErroJob) as e:
        with estado_do_job.Trava(tmp_path):
            pass  # pragma: no cover
    assert str(e.value) == 'A pasta não tem estado.json: ela não é um job do Vapt.'
    assert e.value.o_que_fazer == 'Confira a pasta do job ou peça ao Claude para criar o job.'
    assert (e.value.codigo, e.value.situacao) == (Codigo.RECUSADO, 'recusado')
    assert not (tmp_path / caminhos_do_job.TRAVA).exists()


def test_erro_do_job_leva_o_codigo_e_a_situacao_padrao():
    e = estado_do_job.ErroJob('x')
    assert (str(e), e.codigo, e.o_que_fazer, e.situacao) == ('x', Codigo.RECUSADO, None, 'recusado')
    e = estado_do_job.ErroJob('y', codigo=Codigo.OCUPADO, o_que_fazer='faca', situacao='erro')
    assert (str(e), e.codigo, e.o_que_fazer, e.situacao) == ('y', Codigo.OCUPADO, 'faca', 'erro')


def test_trava_cria_o_arquivo_com_o_pid_e_apaga_ao_sair(tmp_path):
    job = _job(tmp_path)
    arquivo = job / caminhos_do_job.TRAVA
    with estado_do_job.Trava(job) as t:
        assert t.caminho == arquivo
        assert arquivo.read_text(encoding='ascii') == str(os.getpid())
        assert estado_do_job.pid_da_trava(job) == os.getpid()
    assert not arquivo.exists()
    with estado_do_job.Trava(job):  # pode travar de novo
        pass


def test_segunda_trava_recusa_como_ocupado_e_deixa_a_primeira(tmp_path):
    job = _job(tmp_path)
    with estado_do_job.Trava(job):
        with pytest.raises(estado_do_job.ErroJob) as e:
            with estado_do_job.Trava(job):
                pass  # pragma: no cover
        assert str(e.value) == 'Outro processo do Vapt está usando este job.'
        assert e.value.codigo == Codigo.OCUPADO and e.value.situacao == 'erro'
        assert e.value.o_que_fazer == (
            'Espere o outro comando terminar. Se nenhum processo do Vapt estiver rodando, apague o arquivo %s da '
            'pasta do job e tente de novo.' % caminhos_do_job.TRAVA)
        assert e.value.__suppress_context__ is True
        assert (job / caminhos_do_job.TRAVA).read_text(encoding='ascii') == str(os.getpid())
    assert not (job / caminhos_do_job.TRAVA).exists()


def test_a_trava_sai_ate_com_o_arquivo_ja_apagado(tmp_path):
    job = _job(tmp_path)
    with estado_do_job.Trava(job):
        (job / caminhos_do_job.TRAVA).unlink()


def test_a_trava_solta_quando_o_corpo_levanta(tmp_path):
    job = _job(tmp_path)
    with pytest.raises(RuntimeError):
        with estado_do_job.Trava(job):
            raise RuntimeError('corpo')
    assert not (job / caminhos_do_job.TRAVA).exists()


def test_pid_da_trava_sem_arquivo_e_com_lixo(tmp_path):
    job = _job(tmp_path)
    with pytest.raises(OSError):
        estado_do_job.pid_da_trava(job)
    (job / caminhos_do_job.TRAVA).write_text('nao e numero', encoding='ascii')
    with pytest.raises(ValueError):
        estado_do_job.pid_da_trava(job)
    (job / caminhos_do_job.TRAVA).write_text(' 77 \n', encoding='ascii')
    assert estado_do_job.pid_da_trava(job) == 77


def test_caminho_do_estado(tmp_path):
    assert estado_do_job.caminho_estado(tmp_path) == tmp_path / 'estado.json'
    assert str(estado_do_job.caminho_estado(str(tmp_path))) == str(tmp_path / 'estado.json')


def test_o_comando_do_ds_recusa_job_ocupado_pelo_erro_da_camada_0(tmp_path):
    """O comando ds parametros-cor trava pela camada 0: com a trava presa, devolve o erro de ocupado."""
    from vapt import ds
    job = _job(tmp_path)
    args = Namespace(pasta_job=str(job), intent=None, compensacao_ponto_preto=None, perfil_embutido=None)
    with estado_do_job.Trava(job):
        r = ds._parametros_cor(args)
    assert (r.codigo, r.situacao) == (int(Codigo.OCUPADO), 'erro')
    assert r.linhas_humanas == ['Outro processo do Vapt está usando este job.']


# ------------------------------------------------------------------ nenhuma segunda definicao
NOMES_UNICOS = ('ErroJob', 'Trava', 'pid_da_trava')


def definicoes(raiz, nomes=NOMES_UNICOS, dono='estado_do_job.py'):
    """['arquivo:linha classe|def nome'] de cada classe ou funcao com um dos nomes nos .py de raiz, fora de dono."""
    achados = []
    for p in sorted(raiz.rglob('*.py')):
        rel = p.relative_to(raiz).as_posix()
        if '__pycache__' in p.parts or rel == dono:
            continue
        for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if isinstance(no, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.name in nomes:
                tipo = 'classe' if isinstance(no, ast.ClassDef) else 'def'
                achados.append('%s:%d %s %s' % (rel, no.lineno, tipo, no.name))
    return achados


def test_nenhuma_segunda_definicao_no_motor():
    assert definicoes(PASTA_PACOTE) == []
    assert definicoes(PASTA_PACOTE, dono='nao_existe.py') != []  # o dono tem as tres


def test_a_guarda_de_definicoes_acha_a_copia(tmp_path):
    (tmp_path / 'job').mkdir()
    (tmp_path / 'job' / 'nucleo.py').write_text(
        'class ErroJob(Exception):\n'
        '    pass\n'
        'class Outra:\n'
        '    class Trava:\n'
        '        pass\n'
        'def f():\n'
        '    def pid_da_trava(p):\n'
        '        return 1\n'
        'from vapt.estado_do_job import ErroJob as E\n', encoding='utf-8')
    (tmp_path / 'estado_do_job.py').write_text('class ErroJob(Exception):\n    pass\n', encoding='utf-8')
    assert definicoes(tmp_path) == ['job/nucleo.py:1 classe ErroJob', 'job/nucleo.py:4 classe Trava',
                                    'job/nucleo.py:7 def pid_da_trava']


# ------------------------------------------------------------------ ds, specs, fontes e entrega nao importam o job
PACOTES_SEM_O_JOB = ('ds', 'specs', 'fontes', 'entrega')


def imports_do_job(raiz, pacotes=PACOTES_SEM_O_JOB):
    """['arquivo:linha nome'] de cada import de vapt.job (ou de um modulo dele) nos pacotes de raiz: o do topo e o de
    dentro de funcao, absoluto (import vapt.job.nucleo, from vapt.job import x, from vapt import job) e relativo."""
    achados = []
    for pacote in pacotes:
        for p in sorted((raiz / pacote).rglob('*.py')):
            if '__pycache__' in p.parts:
                continue
            pacote_do_arquivo = ['vapt'] + list(p.relative_to(raiz).with_suffix('').parts)[:-1]
            rel = p.relative_to(raiz).as_posix()
            for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
                for nome in _nomes_importados(no, pacote_do_arquivo):
                    if nome == 'vapt.job' or nome.startswith('vapt.job.'):
                        achados.append('%s:%d %s' % (rel, no.lineno, nome))
    return sorted(achados)


def _nomes_importados(no, pacote):
    """Os nomes de modulo que o no importa, com o relativo resolvido a partir de pacote (lista de partes)."""
    if isinstance(no, ast.Import):
        return [a.name for a in no.names]
    if not isinstance(no, ast.ImportFrom):
        return []
    if no.level:
        origem = '.'.join(pacote[:len(pacote) - no.level + 1] + ([no.module] if no.module else []))
    else:
        origem = no.module or ''
    return [origem + '.' + a.name for a in no.names]


def test_pacotes_sem_o_job_nao_importam_o_job():
    """O job importa ds, specs e fontes; nenhum deles importa o job de volta, nem a entrega. Os atos do DA
    em specs e fontes recebem de quem chama a medida das fases (job.nucleo.FasesEmDia)."""
    assert imports_do_job(PASTA_PACOTE) == []


def test_o_detector_acha_todo_jeito_de_importar_o_job(tmp_path):
    (tmp_path / 'ds').mkdir()
    (tmp_path / 'entrega').mkdir()
    (tmp_path / 'ds' / '__init__.py').write_text(
        '"""import vapt.job no texto nao conta"""\n'
        'TEXTO = "from vapt.job import x"\n'
        'def f():\n'
        '    from vapt.job import nucleo\n'
        '    from .. import job\n', encoding='utf-8')
    (tmp_path / 'ds' / 'a.py').write_text(
        'import vapt.job.nucleo\n'
        'from vapt import job\n'
        'from vapt import jobs\n'
        'from vapt import estado_do_job, arquivos_do_job\n'
        'from ..job import fases\n'
        'from ..job.nucleo import Trava\n', encoding='utf-8')
    (tmp_path / 'entrega' / '__init__.py').write_text('from vapt.job import nucleo\n', encoding='utf-8')
    (tmp_path / 'entrega' / 'sub').mkdir()
    (tmp_path / 'entrega' / 'sub' / 'b.py').write_text('from ...job import nucleo as n\nimport vapt.jobs\n',
                                                       encoding='utf-8')
    assert imports_do_job(tmp_path) == [
        'ds/__init__.py:4 vapt.job.nucleo', 'ds/__init__.py:5 vapt.job', 'ds/a.py:1 vapt.job.nucleo',
        'ds/a.py:2 vapt.job', 'ds/a.py:5 vapt.job.fases', 'ds/a.py:6 vapt.job.nucleo.Trava',
        'entrega/__init__.py:1 vapt.job.nucleo', 'entrega/sub/b.py:1 vapt.job.nucleo']
    assert imports_do_job(tmp_path, ('entrega',)) == [
        'entrega/__init__.py:1 vapt.job.nucleo', 'entrega/sub/b.py:1 vapt.job.nucleo']


# ------------------------------------------------------------------ o modulo e de camada 0
PERMITIDOS_DA_CAMADA_0 = ('vapt.arquivos_do_job', 'vapt.caminhos_do_job', 'vapt.resultado')


def imports_fora_da_camada_0(fonte):
    """['linha nome'] de cada import que nao e da biblioteca padrao nem de um dos tres modulos de camada 0."""
    achados = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, ast.Import):
            nomes = [a.name for a in no.names]
        elif isinstance(no, ast.ImportFrom):
            if no.level:
                nomes = ['.' * no.level + (no.module or '')]
            else:
                origem = no.module or ''
                nomes = [origem + '.' + a.name if origem == 'vapt' else origem for a in no.names]
        else:
            continue
        achados += ['%d %s' % (no.lineno, n) for n in nomes
                    if n.split('.')[0] not in sys.stdlib_module_names and n not in PERMITIDOS_DA_CAMADA_0]
    return achados


def test_estado_do_job_importa_so_stdlib_e_camada_0():
    fonte = (PASTA_PACOTE / 'estado_do_job.py').read_text(encoding='utf-8')
    assert imports_fora_da_camada_0(fonte) == []


def test_a_guarda_de_camada_0_acha_o_job_os_contratos_e_o_relativo():
    fonte = ('import os\n'
             'from pathlib import Path\n'
             'from vapt import arquivos_do_job, caminhos_do_job\n'
             'from vapt.resultado import Codigo\n'
             'from vapt import job\n'
             'from vapt.contratos import ler\n'
             'import jsonschema\n'
             'from . import resultado\n'
             'def f():\n'
             '    from vapt.job import nucleo\n')
    assert imports_fora_da_camada_0(fonte) == [
        '5 vapt.job', '6 vapt.contratos', '7 jsonschema', '8 .', '10 vapt.job']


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


def test_importar_estado_do_job_nao_carrega_o_job():
    """Nem o job nem nada que so ele carregue. Os contratos e o jsonschema chegam por vapt.arquivos_do_job, que
    ler_estado usa, e por nada mais: o conjunto e o de arquivos_do_job mais o proprio modulo e vapt.resultado."""
    carregados = _carregados('vapt.estado_do_job')
    assert not [n for n in carregados if n == 'vapt.job' or n.startswith('vapt.job.')]
    assert carregados == _carregados('vapt.arquivos_do_job') | {'vapt.estado_do_job', 'vapt.resultado'}
