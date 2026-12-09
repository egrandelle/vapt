# -*- coding: utf-8 -*-
"""O rascunho da tela e lido uma vez por conta do estado (vapt.tela.estado), sem Chromium.

montar() le o rascunho uma vez, sob a Trava, e passa o par lido (vapt.tela.rascunho.par_lido) a cada consumidor. O
recarregar e o atualizar tambem leem uma vez cada. Assim o estado sai de um retrato so do arquivo, mesmo com o
autosave gravando no meio. Os dados lidos sao de todos os consumidores: nenhum deles pode muda-los.

A conta e a de vapt.tela.rascunho.ler, que todos os leitores chamam pelo modulo. Dois dos jobs sinteticos de
apoio.estado_da_tela, cada caso numa copia nova:
  - o job novo, sem briefing, com o passo 2 pela metade no rascunho: o passo 3 espera;
  - o KV da diagonal com o briefing salvo e depois o passo 2 mudado sem fechar: as familias da tela, a situacao do
    briefing e o atalho do passo 3 leem o rascunho.
"""
import copy

import pytest

from apoio import estado_da_tela as aest
from apoio import servidor as asrv
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


@pytest.fixture
def leituras(monkeypatch):
    """Cada leitura do rascunho: o par devolvido e uma copia funda dos dados na hora da leitura."""
    vistas = []
    real = tr.ler

    def contar(*a, **k):
        par = real(*a, **k)
        vistas.append((par, copy.deepcopy(par[0])))
        return par
    monkeypatch.setattr(tr, 'ler', contar)
    return vistas


@pytest.fixture
def montagens(monkeypatch):
    """Quantas vezes a tela foi montada de novo (te.montar, que o atualizar chama pelo nome do modulo)."""
    contas = []
    real = te.montar

    def contar(*a, **k):
        contas.append(1)
        return real(*a, **k)
    monkeypatch.setattr(te, 'montar', contar)
    return contas


def uma_leitura_intacta(leituras):
    """Uma leitura so, e os dados dela iguais aos da hora da leitura: nenhum consumidor os mudou."""
    assert len(leituras) == 1, len(leituras)
    (par, antes), = leituras
    assert par[0] == antes


# ------------------------------------------------------------------ o job na espera do passo 2
def test_espera_le_o_rascunho_uma_vez(job_estado_espera, leituras, montagens):
    """Na espera do passo 3: a montagem, o atualizar sem mudanca, o atalho do passo 3 e o recarregar leem o rascunho
    uma vez cada, e nenhum muda os dados lidos."""
    job, funcoes = job_estado_espera
    s = asrv.servidor_tela(job, te.montar(job))
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    leituras.clear()
    conteudo = te.montar(job)
    assert conteudo['estado']['passo_3']['aguarda_passo_2'] is True
    assert leituras[0][1]['funcoes']
    uma_leitura_intacta(leituras)
    leituras.clear()
    assert conteudo['atualizar']() is None
    uma_leitura_intacta(leituras)
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes, 2)
    finally:
        s.parar()
    leituras.clear()
    montagens.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and montagens == []
    uma_leitura_intacta(leituras)
    leituras.clear()
    novo['recarregar']()
    uma_leitura_intacta(leituras)


# ------------------------------------------------------------------ o job com o briefing salvo e o passo 2 mudado
def test_salvo_le_o_rascunho_uma_vez(job_estado_salvo, leituras, montagens):
    """Com familias na tela e o briefing salvo: a montagem, o atualizar sem mudanca, o atalho do passo 3 e o
    recarregar leem o rascunho uma vez cada, e nenhum muda os dados lidos (as familias conhecidas, as confirmadas, a
    situacao do briefing e a frase de cada familia saem do mesmo retrato)."""
    job, funcoes = job_estado_salvo
    leituras.clear()
    conteudo = te.montar(job)
    assert conteudo['familias'] and conteudo['estado']['passo_3']['aguarda_passo_2'] is False
    assert leituras[0][1]['familias'] and leituras[0][1]['funcoes']
    uma_leitura_intacta(leituras)
    leituras.clear()
    assert conteudo['atualizar']() is None
    uma_leitura_intacta(leituras)
    leituras.clear()
    conteudo['recarregar']()
    uma_leitura_intacta(leituras)
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2(s, job, funcoes, sorted(funcoes)[1])
    finally:
        s.parar()
    leituras.clear()
    montagens.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and montagens == []
    uma_leitura_intacta(leituras)
    leituras.clear()
    novo['recarregar']()
    uma_leitura_intacta(leituras)
