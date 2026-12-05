# -*- coding: utf-8 -*-
"""Fixtures comuns. Todo material de teste e sintetico e gerado na hora."""
import json
import struct
import sys
from pathlib import Path

import pytest

from vapt import rastro

RAIZ_PLUGIN = Path(__file__).resolve().parent.parent
PASTA_MOTOR = RAIZ_PLUGIN / 'motor'
PASTA_PACOTE = PASTA_MOTOR / 'vapt'


def psd_minimo(largura=1, altura=1, rgb=(200, 0, 0)):
    """Bytes de um PSD RGB de 8 bits sem camadas, escrito a mao (cabecalho de 26 bytes, secoes vazias,
    imagem crua). Serve para os testes do job, que nunca parseiam o arquivo."""
    cabecalho = b'8BPS' + struct.pack('>H', 1) + b'\x00' * 6 + struct.pack('>HIIHH', 3, altura, largura, 8, 3)
    secoes = struct.pack('>I', 0) * 3
    pixels = b''.join(bytes([c]) * (largura * altura) for c in rgb)
    return cabecalho + secoes + struct.pack('>H', 0) + pixels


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
    Uso: execucao.renderizar(job, disparo=pessoa.exigir('render'))."""
    from vapt import humano
    monkeypatch.setattr(humano, 'console_interativo', lambda: (True, None))
    return humano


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


@pytest.fixture
def rastro_sem_job(tmp_path, monkeypatch):
    """Pasta que recebe o rastro.jsonl sem job neste teste."""
    pasta = tmp_path / 'rastro-sem-job'
    pasta.mkdir()
    monkeypatch.setenv(rastro.VARIAVEL_SEM_JOB, str(pasta))
    return pasta


def linhas_do_rastro(arquivo):
    """As linhas de rastro (as que tem 'quadros') de um JSON Lines; [] sem arquivo."""
    arquivo = Path(arquivo)
    if not arquivo.is_file():
        return []
    linhas = [json.loads(t) for t in arquivo.read_text(encoding='utf-8').splitlines() if t.strip()]
    return [linha for linha in linhas if 'quadros' in linha]


def rastro_do_job(pasta):
    return linhas_do_rastro(Path(pasta) / 'log' / 'eventos.jsonl')
