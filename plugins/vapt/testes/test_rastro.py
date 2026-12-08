# -*- coding: utf-8 -*-
"""vapt.rastro: a linha que a falha engolida deixa, o destino, os tetos e a garantia de nunca lancar."""
import json
import linecache
import os
import subprocess
import sys
import types
from datetime import datetime
from pathlib import Path

import pytest

from apoio.job import PASTA_MOTOR, RAIZ_PLUGIN

from apoio.leitura import linhas_do_rastro, rastro_do_job
from vapt import __version__, contratos, rastro
from vapt.job import nucleo
from vapt.leitor import auditoria

SENTINELA = 'TEXTO-DA-PECA-123'


def _job(tmp_path, nome='job'):
    pasta = tmp_path / nome
    pasta.mkdir()
    (pasta / 'estado.json').write_text('{}', encoding='utf-8')
    return pasta


def _falha(evento, pasta, erro=None, **kw):
    """Lanca e pega a excecao aqui; o onde e 'test_rastro:_falha'."""
    try:
        raise erro if erro is not None else RuntimeError(SENTINELA)
    except Exception as e:
        return rastro.registrar(evento, e, pasta, **kw)


class ErroDeTeste(Exception):
    pass


class Dono:
    def com_gancho(self, pasta):
        g = auditoria.Gancho(pasta / 'entrada.bin', pasta / 'saida', [])
        try:
            g('open', (str(pasta / 'fora.txt'), 'w', os.O_WRONLY | os.O_CREAT))
        except PermissionError as e:
            rastro.registrar('gancho_barrou', e, pasta)

    def com_causa(self, pasta):
        try:
            try:
                raise OSError(SENTINELA)
            except OSError as interno:
                raise ErroDeTeste(SENTINELA) from interno
        except ErroDeTeste as e:
            rastro.registrar('erro_com_causa', e, pasta)


# ------------------------------------------------------------------ destino
def test_grava_no_log_do_job_e_mantem_os_eventos(tmp_path):
    job = _job(tmp_path)
    nucleo.registrar_evento(job, 'job_criado', codigo=0)
    assert _falha('falha_de_teste', job) is None
    texto = (job / rastro.ARQUIVO_JOB).read_text(encoding='utf-8').splitlines()
    assert len(texto) == 2
    assert json.loads(texto[0])['evento'] == 'job_criado'
    linhas = rastro_do_job(job)
    assert [linha['evento'] for linha in linhas] == ['falha_de_teste']


def test_pasta_sem_estado_cai_no_sem_job(tmp_path, rastro_sem_job):
    pasta = tmp_path / 'nao-e-job'
    pasta.mkdir()
    _falha('falha_de_teste', pasta)
    assert not (pasta / 'log').exists()
    assert [linha['evento'] for linha in linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB)] == [
        'falha_de_teste']


def _venv_falso(tmp_path, monkeypatch, com_interpretador=True):
    dados = tmp_path / 'dados'
    venv = dados / 'venv'
    venv.mkdir(parents=True)
    if com_interpretador:
        (dados / rastro.NOME_INTERPRETADOR).write_text('{}', encoding='utf-8')
    monkeypatch.setattr(sys, 'prefix', str(venv))
    monkeypatch.setattr(sys, 'base_prefix', str(tmp_path / 'base'))
    return dados


def test_desligado_nao_grava_nada(tmp_path, monkeypatch):
    assert os.environ[rastro.VARIAVEL_SEM_JOB] == rastro.DESLIGADO
    _venv_falso(tmp_path, monkeypatch)
    _falha('falha_de_teste', None)
    _falha('falha_de_teste', tmp_path)
    assert list(tmp_path.rglob(rastro.ARQUIVO_SEM_JOB)) == []
    assert not (tmp_path / 'log').exists()


def test_sem_job_grava_na_pasta_da_variavel(rastro_sem_job):
    _falha('falha_de_teste', None)
    linhas = linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB)
    assert [linha['evento'] for linha in linhas] == ['falha_de_teste']


@pytest.mark.parametrize('valor', [None, ''])
def test_sem_variavel_grava_na_pasta_de_dados(tmp_path, monkeypatch, valor):
    if valor is None:
        monkeypatch.delenv(rastro.VARIAVEL_SEM_JOB)
    else:
        monkeypatch.setenv(rastro.VARIAVEL_SEM_JOB, valor)
    dados = _venv_falso(tmp_path, monkeypatch)
    _falha('falha_de_teste', None)
    assert [linha['evento'] for linha in linhas_do_rastro(dados / rastro.ARQUIVO_SEM_JOB)] == ['falha_de_teste']


def test_sem_variavel_e_sem_interpretador_nao_grava(tmp_path, monkeypatch):
    monkeypatch.delenv(rastro.VARIAVEL_SEM_JOB)
    dados = _venv_falso(tmp_path, monkeypatch, com_interpretador=False)
    _falha('falha_de_teste', None)
    assert not (dados / rastro.ARQUIVO_SEM_JOB).exists()
    assert list(tmp_path.rglob(rastro.ARQUIVO_SEM_JOB)) == []


def test_desligado_chega_ao_filho_que_herda_o_ambiente():
    r = subprocess.run([sys.executable, '-I', '-c', 'import os; print(os.environ.get(%r))' % rastro.VARIAVEL_SEM_JOB],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0
    assert r.stdout.strip() == rastro.DESLIGADO


# ------------------------------------------------------------------ a linha
def test_formato_ordem_onde_tipo_e_quadros(tmp_path):
    job = _job(tmp_path)
    Dono().com_gancho(job)
    [linha] = rastro_do_job(job)
    assert list(linha) == ['quando', 'evento', 'onde', 'tipo', 'quadros', 'motor']
    assert datetime.fromisoformat(linha['quando']).tzinfo is not None
    assert linha['evento'] == 'gancho_barrou'
    assert linha['onde'] == '%s:Dono.com_gancho' % __name__
    assert linha['tipo'] == 'PermissionError'
    assert linha['motor'] == __version__
    quadros = linha['quadros']
    assert all(isinstance(a, str) and isinstance(n, int) and isinstance(f, str) for a, n, f in quadros)
    assert quadros[0][2] == 'Dono.com_gancho'
    assert quadros[-1][0] == 'vapt/leitor/auditoria.py'
    assert quadros[-1][2] == 'Gancho._barrar'
    assert 'Gancho.__call__' in [f for _a, _n, f in quadros]
    for arquivo, _n, _f in quadros:
        assert not Path(arquivo).is_absolute()
        assert '\\' not in arquivo


def test_tipo_com_modulo_e_causa(tmp_path):
    job = _job(tmp_path)
    Dono().com_causa(job)
    [linha] = rastro_do_job(job)
    assert list(linha) == ['quando', 'evento', 'onde', 'tipo', 'causa', 'quadros', 'motor']
    assert linha['onde'] == '%s:Dono.com_causa' % __name__
    assert linha['tipo'] == '%s.ErroDeTeste' % __name__
    assert linha['causa'] == 'OSError'


def test_erro_do_contrato_sai_com_o_modulo_e_sem_causa_suprimida(tmp_path):
    job = _job(tmp_path)
    ruim = job / 'ruim.json'
    ruim.write_text('{ruim', encoding='utf-8')
    _falha_do_contrato(ruim, job)
    [linha] = rastro_do_job(job)
    assert linha['tipo'] == 'vapt.contratos.ErroContrato'
    assert 'causa' not in linha
    assert ['vapt/contratos/__init__.py', 'ler'] in [[a, f] for a, _n, f in linha['quadros']]


def _falha_do_contrato(caminho, pasta, **kw):
    try:
        contratos.ler(caminho, 'estado/1')
    except contratos.ErroContrato as e:
        rastro.registrar('contrato_de_teste', e, pasta, **kw)


def test_sem_traceback_usa_o_frame_de_quem_chamou(tmp_path):
    job = _job(tmp_path)

    def chamador():
        rastro.registrar('nunca_lancada', RuntimeError(SENTINELA), job)

    chamador()
    [linha] = rastro_do_job(job)
    assert linha['onde'] == '%s:test_sem_traceback_usa_o_frame_de_quem_chamou.<locals>.chamador' % __name__
    assert linha['quadros'] == []


def test_onde_usa_o_spec_quando_o_modulo_e_main(tmp_path):
    job = _job(tmp_path)
    codigo = ('def f(pasta):\n'
              '    try:\n'
              '        raise ValueError("x")\n'
              '    except ValueError as e:\n'
              '        registrar("evento_do_main", e, pasta)\n')
    g = {'__name__': '__main__', '__spec__': types.SimpleNamespace(name='vapt.x.y'), 'registrar': rastro.registrar}
    exec(compile(codigo, '<teste>', 'exec'), g)
    g['f'](job)
    [linha] = rastro_do_job(job)
    assert linha['onde'] == 'vapt.x.y:f'
    assert linha['quadros'] == [['<teste>', 3, 'f']]


def test_a_mensagem_e_o_caminho_nunca_vao_ao_arquivo(tmp_path, rastro_sem_job):
    job = _job(tmp_path)
    caminho_do_cliente = tmp_path / 'cliente' / 'peca-do-cliente.psd'
    _falha('com_job', job, OSError('%s %s' % (SENTINELA, caminho_do_cliente)))
    _falha('sem_job', None, OSError('%s %s' % (SENTINELA, caminho_do_cliente)))
    ruim = job / ('%s.json' % SENTINELA)
    ruim.write_text('{ruim', encoding='utf-8')
    _falha_do_contrato(ruim, job)
    for arquivo in (job / rastro.ARQUIVO_JOB, rastro_sem_job / rastro.ARQUIVO_SEM_JOB):
        texto = arquivo.read_text(encoding='utf-8')
        assert texto
        assert SENTINELA not in texto
        assert 'peca-do-cliente' not in texto
        for proibido in (str(tmp_path), str(RAIZ_PLUGIN), str(PASTA_MOTOR)):
            assert proibido not in texto
            assert json.dumps(proibido)[1:-1] not in texto
    assert len(rastro_do_job(job)) == 2


# ------------------------------------------------------------------ pular_ausente
def test_pular_ausente_nao_grava_o_arquivo_que_falta(tmp_path):
    job = _job(tmp_path)
    _falha('ausente', job, FileNotFoundError(SENTINELA), pular_ausente=True)
    _falha_do_contrato(job / 'falta.json', job, pular_ausente=True)
    assert rastro_do_job(job) == []


def test_pular_ausente_grava_as_outras_falhas(tmp_path):
    job = _job(tmp_path)
    ruim = job / 'ruim.json'
    ruim.write_text('{ruim', encoding='utf-8')
    _falha_do_contrato(ruim, job, pular_ausente=True)
    _falha('permissao', job, PermissionError(SENTINELA), pular_ausente=True)
    _falha('ausente_sem_pular', job, FileNotFoundError(SENTINELA))
    assert [linha['evento'] for linha in rastro_do_job(job)] == [
        'contrato_de_teste', 'permissao', 'ausente_sem_pular']


# ------------------------------------------------------------------ tetos
def test_limite_por_chave(tmp_path):
    job = _job(tmp_path)
    for _ in range(rastro.LIMITE_POR_CHAVE + 5):
        _falha('repetida', job)
    _falha('outra', job)
    eventos = [linha['evento'] for linha in rastro_do_job(job)]
    assert eventos.count('repetida') == rastro.LIMITE_POR_CHAVE
    assert eventos.count('outra') == 1


def _recursao(n):
    if n == 0:
        raise RecursionError(SENTINELA)
    _recursao(n - 1)


def test_limite_de_quadros(tmp_path):
    job = _job(tmp_path)
    try:
        _recursao(rastro.LIMITE_QUADROS + 10)
    except RecursionError as e:
        rastro.registrar('funda', e, job)
    [linha] = rastro_do_job(job)
    assert len(linha['quadros']) == rastro.LIMITE_QUADROS
    assert all(f == '_recursao' for _a, _n, f in linha['quadros'])
    assert linha['onde'] == '%s:test_limite_de_quadros' % __name__


def test_teto_de_bytes_sem_job(rastro_sem_job):
    arquivo = rastro_sem_job / rastro.ARQUIVO_SEM_JOB
    arquivo.write_bytes(b'x' * (rastro.LIMITE_BYTES_SEM_JOB - 1))
    _falha('cabe', None)
    tamanho = arquivo.stat().st_size
    assert tamanho > rastro.LIMITE_BYTES_SEM_JOB - 1
    _falha('nao_cabe', None)
    assert arquivo.stat().st_size == tamanho


# ------------------------------------------------------------------ nunca lanca
def test_destino_que_e_arquivo_nao_lanca(tmp_path, monkeypatch):
    no_lugar_da_pasta = tmp_path / 'arquivo'
    no_lugar_da_pasta.write_text('x', encoding='utf-8')
    monkeypatch.setenv(rastro.VARIAVEL_SEM_JOB, str(no_lugar_da_pasta))
    assert _falha('sem_destino', None) is None
    job = _job(tmp_path)
    (job / 'log').write_text('x', encoding='utf-8')
    assert _falha('log_e_arquivo', job) is None
    assert (job / 'log').read_text(encoding='utf-8') == 'x'


def test_open_que_lanca_nao_lanca(tmp_path, monkeypatch):
    job = _job(tmp_path)

    def quebra(*_a, **_k):
        raise PermissionError(SENTINELA)

    monkeypatch.setattr(rastro, 'open', quebra, raising=False)
    assert _falha('open_quebrou', job) is None
    assert rastro.registrar('nao_e_excecao', 'texto qualquer', job) is None
    assert rastro.registrar(object(), RuntimeError(), job) is None


def test_nao_escreve_no_stdout_nem_no_stderr(tmp_path, capsys, rastro_sem_job):
    job = _job(tmp_path)
    _falha('com_job', job)
    _falha('sem_job', None)
    _falha('sem_job_ausente', None, FileNotFoundError(SENTINELA), pular_ausente=True)
    rastro.registrar(object(), RuntimeError(), job)
    assert capsys.readouterr() == ('', '')


def test_nao_le_o_codigo_fonte(tmp_path, monkeypatch):
    job = _job(tmp_path)

    def quebra(*_a, **_k):
        raise AssertionError('o rastro leu o codigo-fonte')

    monkeypatch.setattr(linecache, 'getline', quebra)
    monkeypatch.setattr(linecache, 'getlines', quebra)
    Dono().com_gancho(job)
    [linha] = rastro_do_job(job)
    assert linha['quadros'][-1][2] == 'Gancho._barrar'


# ------------------------------------------------------------------ desligar sob o gancho
SONDA_DO_GANCHO = '''
import sys
sys.path.insert(0, sys.argv[1])
from pathlib import Path
from vapt import rastro
from vapt.leitor import auditoria
entrada, saida, job = Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
gancho = auditoria.Gancho(entrada, saida, [])
gancho.instalar()
if sys.argv[5] == 'religar':
    rastro._desligado = False
try:
    raise RuntimeError('x')
except RuntimeError as e:
    rastro.registrar('sob_o_gancho', e, job)
print(len(gancho.bloqueios))
'''


def _sob_o_gancho(tmp_path, modo):
    base = tmp_path / modo
    base.mkdir()
    entrada = base / 'entrada.bin'
    entrada.write_bytes(b'x')
    saida = base / 'saida'
    saida.mkdir()
    job = _job(base)
    # -I ignora PYTHONPATH: a pasta do motor vai pelo argumento
    r = subprocess.run([sys.executable, '-I', '-c', SONDA_DO_GANCHO, str(PASTA_MOTOR), str(entrada), str(saida),
                        str(job), modo], capture_output=True, text=True, timeout=120)
    assert r.stdout.strip(), r.stderr
    return int(r.stdout.strip().splitlines()[-1]), job


def test_sob_o_gancho_o_rastro_fica_desligado(tmp_path):
    bloqueios, job = _sob_o_gancho(tmp_path, 'desligado')
    assert bloqueios == 0
    assert not (job / 'log').exists()


def test_sob_o_gancho_religado_o_registro_seria_barrado(tmp_path):
    bloqueios, job = _sob_o_gancho(tmp_path, 'religar')
    assert bloqueios >= 1
    assert not (job / 'log').exists()
