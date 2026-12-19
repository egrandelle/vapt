# -*- coding: utf-8 -*-
"""Fixtures comuns. Todo material de teste e sintetico e gerado na hora."""
import shutil
import sys
import tempfile
from pathlib import Path

import pytest

from vapt import humano, modo_envelope, rastro

from apoio import aprovar as aapr
from apoio import ato_render as aren
from apoio import derivacao_job as ajder
from apoio import disparo as adis
from apoio import escala as aesc
from apoio import estado_da_tela as aest
from apoio import galeria as agal
from apoio import grupo as agru
from apoio import jobs_da_tela as ajt
from apoio import kv_hostil as ahos
from apoio import lido as alid
from apoio import medida as amed
from apoio import nao_mexido as anm
from apoio import palco as apal
from apoio import relato as arel
from apoio import sangria as asan
from apoio import sem_confirmacao as asem
from apoio import texto_editado as atex
from apoio.material import psd_minimo


@pytest.fixture
def kv_psd(tmp_path):
    caminho = tmp_path / 'origem' / 'kv-teste.psd'
    caminho.parent.mkdir(parents=True)
    caminho.write_bytes(psd_minimo())
    return caminho


@pytest.fixture
def python():
    return sys.executable


@pytest.fixture
def pessoa(monkeypatch):
    """O DA num console interativo: so a conferencia do console fica simulada (o caminho do Disparo e o de verdade).
    Uso: execucao.renderizar(job, disparo=pessoa.exigir('render')). Pelo monkeypatch do teste, para uma recusa de
    console posta no teste valer e ser desfeita na ordem certa."""
    return adis.simular_console(monkeypatch)


@pytest.fixture(scope='session', autouse=True)
def _rastro_sem_job_desligado_na_sessao():
    """O rastro sem job fica desligado desde o comeco da sessao. O pytest monta os fixtures de sessao e de modulo
    antes dos de funcao, e eles criam jobs, rodam fases em subprocesso e abrem a tela. O valor 'desligado' (o vazio
    nao chega ao filho no Windows) vale tambem para esses subprocessos."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv(rastro.VARIAVEL_SEM_JOB, rastro.DESLIGADO)
        yield


@pytest.fixture(autouse=True)
def _rastro_isolado():
    """Nenhum teste grava rastro sem job: o desligamento vale desde o comeco da sessao (fixture acima) e e posto de
    novo aqui, caso um teste anterior o tenha trocado. A contagem por chave e o desligamento recomecam a cada teste.

    Usa um MonkeyPatch proprio: pedir o fixture monkeypatch aqui o montaria antes dos fixtures do teste, e ele so
    desfaria as trocas do teste depois da limpeza deles (test_tela_janela troca shutil.rmtree)."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv(rastro.VARIAVEL_SEM_JOB, rastro.DESLIGADO)
        mp.setattr(rastro, '_gravadas_por_chave', {})
        mp.setattr(rastro, '_desligado', False)
        yield


@pytest.fixture(autouse=True)
def _modo_envelope_desligado():
    """O modo envelope e estado do processo: um cli.principal(['--envelope', ...]) liga e nada desliga. O teste
    comeca com o modo desligado (o padrao do processo) e o deixa desligado, para a chamada de um teste nao recusar
    o ato humano de outro."""
    modo_envelope.definir(False)
    yield
    modo_envelope.definir(False)


@pytest.fixture
def rastro_sem_job(tmp_path, monkeypatch):
    """Pasta que recebe o rastro.jsonl sem job neste teste."""
    pasta = tmp_path / 'rastro-sem-job'
    pasta.mkdir()
    monkeypatch.setenv(rastro.VARIAVEL_SEM_JOB, str(pasta))
    return pasta


# ------------------------------------------------------------------ fixtures de mais de um arquivo
@pytest.fixture(scope='module')
def job_der(tmp_path_factory):
    return ajder.job_der(tmp_path_factory)


@pytest.fixture
def espiao(monkeypatch):
    yield from amed.espiao(monkeypatch)


@pytest.fixture
def sem_familia(job_hostil, modelo_hostil):
    return asem.sem_familia(job_hostil, modelo_hostil)


@pytest.fixture(scope='module')
def modelo_duas_linhas(tmp_path_factory):
    return atex.modelo(tmp_path_factory)


@pytest.fixture
def job_duas_linhas_copia(modelo_duas_linhas, tmp_path):
    return atex.job(modelo_duas_linhas, tmp_path)


@pytest.fixture(scope='module')
def renderizado(tmp_path_factory):
    return aapr.renderizado(tmp_path_factory)


@pytest.fixture(scope='module')
def modelo_ato_render(tmp_path_factory):
    return aren.modelo(tmp_path_factory)


@pytest.fixture(scope='module')
def job_escala(tmp_path_factory):
    return aesc.job_escala(tmp_path_factory)


@pytest.fixture(scope='module')
def conteudo_escala(job_escala):
    return aesc.conteudo_escala(job_escala)


@pytest.fixture
def ambiente_limpo(monkeypatch):
    return adis.ambiente_limpo(monkeypatch)


@pytest.fixture(scope='module')
def job_galeria(tmp_path_factory):
    return agal.job_galeria(tmp_path_factory)


@pytest.fixture(scope='module')
def job_grupo(tmp_path_factory):
    return agru.job_grupo(tmp_path_factory)


@pytest.fixture(scope='module')
def conteudo_grupo(job_grupo):
    return agru.conteudo_grupo(job_grupo)


@pytest.fixture
def job_spec(tmp_path):
    return alid.job_spec(tmp_path)


@pytest.fixture
def job_divergente(tmp_path):
    return alid.job_divergente(tmp_path)


@pytest.fixture(scope='module')
def job_palco(tmp_path_factory):
    return apal.job_palco(tmp_path_factory)


@pytest.fixture(scope='module')
def relato(tmp_path_factory):
    return arel.relato(tmp_path_factory)


@pytest.fixture(scope='module')
def modelo_hostil(tmp_path_factory):
    return ahos.modelo(tmp_path_factory)


@pytest.fixture
def job_hostil(modelo_hostil, tmp_path):
    return ahos.job(modelo_hostil, tmp_path)


@pytest.fixture(scope='module')
def job_sangria(tmp_path_factory):
    return asan.job_sangria(tmp_path_factory)


# os tres jobs das provas do estado da tela (apoio.estado_da_tela), cada caso numa copia nova
@pytest.fixture(scope='module')
def modelo_estado_espera(tmp_path_factory):
    return aest.modelo_espera(tmp_path_factory.mktemp('estado-espera'))


@pytest.fixture
def job_estado_espera(modelo_estado_espera, tmp_path):
    return aest.espera(modelo_estado_espera, tmp_path)


@pytest.fixture(scope='module')
def modelo_estado_derivado(tmp_path_factory):
    return aest.modelo_derivado(tmp_path_factory.mktemp('estado-derivado'))


@pytest.fixture
def job_estado_derivado(modelo_estado_derivado, tmp_path):
    return aest.derivado(modelo_estado_derivado, tmp_path)


@pytest.fixture(scope='module')
def modelo_estado_salvo(tmp_path_factory):
    return aest.modelo_salvo(tmp_path_factory.mktemp('estado-salvo'))


@pytest.fixture
def job_estado_salvo(modelo_estado_salvo, tmp_path):
    return aest.salvo(modelo_estado_salvo, tmp_path)


@pytest.fixture(scope='module')
def base_da_tela(tmp_path_factory):
    return ajt.base_da_tela(tmp_path_factory.mktemp('base-da-tela'))


@pytest.fixture(scope='module')
def job95(tmp_path_factory):
    return anm.job(tmp_path_factory.mktemp('nao-mexido'))


@pytest.fixture(scope='module')
def conteudo95(job95):
    return anm.conteudo(job95)


@pytest.fixture
def pw():
    """O driver do Playwright, um por teste."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        yield p


@pytest.fixture
def selos(monkeypatch):
    """Os Disparos que a tela emitiu, na ordem (o caminho de verdade, so anotado)."""
    emitidos = []
    original = humano.exigir_tela

    def anotar(*a, **k):
        d = original(*a, **k)
        emitidos.append(d)
        return d
    monkeypatch.setattr(humano, 'exigir_tela', anotar)
    return emitidos


@pytest.fixture
def temp_curta():
    """Pasta curta na pasta temporaria do sistema, no lugar dela nos testes (a do pytest passa de 220 caracteres)."""
    pasta = Path(tempfile.mkdtemp(prefix='dsdt-'))
    yield pasta
    shutil.rmtree(pasta, ignore_errors=True)


@pytest.fixture
def srv_imagens(job):
    """O servidor da tela do job renderizado, de pe durante o teste (job e a fixture do arquivo que pede)."""
    s = aren.servidor(job).iniciar()
    yield s
    s.parar()
