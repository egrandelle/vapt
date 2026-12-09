# -*- coding: utf-8 -*-
"""O estado da tela sai de um caminho so (vapt.tela.estado), sem Chromium.

montar() e a base (a parte cara: derivacao, previas, galerias, abas, Editor e familias) mais o estado (a parte
barata). O recarregar refaz so o estado, sobre a mesma base, com o rascunho de agora. O atualizar compara a chave da
base: igual, refaz so o estado quando as escolhas do rascunho mudaram; diferente, monta de novo.

Tres provas:
  - o recarregar da o mesmo estado que uma montagem nova no mesmo momento, sem nada mudar no disco entre os dois;
  - o recarregar e o atalho do passo 3 nao derivam (nd.derivar_em_memoria); o passo 2 que fecha monta de novo, com
    derivacao, e depois dele o atualizar sem mudanca devolve None;
  - o atualizar sem mudanca e barato: nao roda a conferencia do passo 2 nem monta o contexto dele, logo depois da
    montagem e logo depois do atalho do passo 3.

Os tres jobs sinteticos de apoio.estado_da_tela, cada caso numa copia nova: o job novo que espera o passo 2, o KV da
diagonal com a familia horizontal confirmada e o mesmo KV com o briefing salvo e o passo 2 mudado sem fechar.
"""
import pytest

from apoio import estado_da_tela as aest
from apoio import leitura as alei
from apoio import servidor as asrv
from apoio.previa import ato
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


@pytest.fixture
def derivacoes(monkeypatch):
    """Quantas vezes a tela derivou (nd.derivar_em_memoria)."""
    contas = []
    real = nd.derivar_em_memoria

    def contar(*a, **k):
        contas.append(1)
        return real(*a, **k)
    monkeypatch.setattr(nd, 'derivar_em_memoria', contar)
    return contas


@pytest.fixture
def montagens(monkeypatch):
    """Quantas vezes a tela foi montada (te.montar, que o atualizar chama pelo nome do modulo)."""
    contas = []
    real = te.montar

    def contar(*a, **k):
        contas.append(1)
        return real(*a, **k)
    monkeypatch.setattr(te, 'montar', contar)
    return contas


@pytest.fixture
def custo_do_passo_2(monkeypatch):
    """Cada chamada a conferencia do passo 2 (te.conferencia_do_passo_2, chamada pelo nome do modulo) e a montagem de
    um contexto (nd.contexto): a parte cara de saber se o passo 2 do rascunho entra."""
    contas = []
    for modulo, nome in ((te, 'conferencia_do_passo_2'), (nd, 'contexto')):
        real = getattr(modulo, nome)

        def contar(*a, _real=real, _nome=nome, **k):
            contas.append(_nome)
            return _real(*a, **k)
        monkeypatch.setattr(modulo, nome, contar)
    return contas


def igual_a_montagem_nova(conteudo, job):
    """O recarregar e uma montagem nova no mesmo momento dao o mesmo estado."""
    estado = conteudo['recarregar']()
    assert estado == te.montar(job)['estado']
    return estado


def test_espera_recarregar_e_a_montagem_nova(job_estado_espera):
    """Na espera do passo 3: logo depois da montagem e depois do autosave do passo 2 pela metade, que muda o passo 3
    (passo_2_aplicado)."""
    job, funcoes = job_estado_espera
    conteudo = te.montar(job)
    assert igual_a_montagem_nova(conteudo, job) == conteudo['estado']
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    estado = igual_a_montagem_nova(conteudo, job)
    assert estado['passo_3']['passo_2_aplicado'] is False
    assert conteudo['estado']['passo_3']['passo_2_aplicado'] is True


def test_derivado_recarregar_e_a_montagem_nova(job_estado_derivado, modelo_estado_derivado):
    """Com familias derivadas: depois do ato "Confirmar familia" na vertical, as confirmadas, o que falta, o painel e
    a frase de cada familia do recarregar sao os de uma montagem nova."""
    job = job_estado_derivado
    conteudo = te.montar(job)
    assert igual_a_montagem_nova(conteudo, job) == conteudo['estado']
    vertical = alei.familia_de(conteudo, 'f1080x1920')
    f = tr.ler(job, tr.laudo_sha256(job))[0]['familias'][vertical]
    s = asrv.servidor_tela(job, conteudo)
    try:
        ato(s, asrv.entrar(s), 'familia', {'familia': vertical, 'versao': f['versao'], 'edicoes': [], 'quebras': []})
    finally:
        s.parar()
    estado = igual_a_montagem_nova(conteudo, job)
    assert estado['confirmadas'] == sorted([modelo_estado_derivado['horizontal'], vertical])


def test_espera_recarregar_e_atalho_nao_derivam(job_estado_espera, derivacoes, montagens):
    """Na espera do passo 3: o passo 2 que muda e segue sem fechar refaz so o estado. Nem o atalho nem o recarregar
    montam de novo ou derivam."""
    job, funcoes = job_estado_espera
    conteudo = te.montar(job)
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    montagens.clear()
    derivacoes.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and novo['estado']['passo_3']['passo_2_aplicado'] is False
    novo['recarregar']()
    conteudo['recarregar']()
    assert montagens == [] and derivacoes == []
    assert novo['atualizar']() is None


def test_salvo_atalho_nao_deriva_e_o_passo_2_que_fecha_monta_de_novo(job_estado_salvo, derivacoes, montagens):
    """Com o briefing salvo e o passo 2 mudado sem fechar: o atalho e o recarregar nao derivam. O passo 2 que fecha
    entra no contexto e muda a chave da base: a tela e montada de novo, com derivacao, e o passo 3 diz que o passo 2
    entrou. Logo depois, sem mudanca, o atualizar devolve None."""
    job, funcoes = job_estado_salvo
    conteudo = te.montar(job)
    assert conteudo['estado']['passo_3']['passo_2_aplicado'] is False
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2(s, job, funcoes, sorted(funcoes)[1])
    finally:
        s.parar()
    montagens.clear()
    derivacoes.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and novo['familias'] is conteudo['familias']
    novo['recarregar']()
    assert montagens == [] and derivacoes == []
    assert igual_a_montagem_nova(novo, job) == novo['estado']
    assert derivacoes, 'a montagem nova da prova deriva'
    montagens.clear()
    derivacoes.clear()
    # o passo 2 inteiro: a conferencia do motor passa, e o passo 2 entra no contexto
    s = asrv.servidor_tela(job, novo)
    try:
        aest.passo_2(s, job, funcoes)
    finally:
        s.parar()
    montada = novo['atualizar']()
    assert montagens == [1] and derivacoes
    assert montada['estado']['passo_3']['passo_2_aplicado'] is True
    montagens.clear()
    derivacoes.clear()
    assert montada['atualizar']() is None
    montada['recarregar']()
    assert montagens == [] and derivacoes == []


def sem_custo(atualizar, custo_do_passo_2):
    """O atualizar sem nada mudado no job devolve None sem conferir o passo 2 nem montar contexto."""
    custo_do_passo_2.clear()
    assert atualizar() is None
    assert custo_do_passo_2 == []


def test_espera_atualizar_sem_mudanca_nao_confere(job_estado_espera, custo_do_passo_2):
    """Na espera do passo 3: o atualizar sem mudanca logo depois da montagem e logo depois do atalho do passo 3. O
    atalho em si confere o passo 2 novo (a conta pega a chamada)."""
    job, funcoes = job_estado_espera
    conteudo = te.montar(job)
    sem_custo(conteudo['atualizar'], custo_do_passo_2)
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    custo_do_passo_2.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and 'conferencia_do_passo_2' in custo_do_passo_2
    sem_custo(novo['atualizar'], custo_do_passo_2)


def test_derivado_atualizar_sem_mudanca_nao_confere(job_estado_derivado, custo_do_passo_2):
    """Com o passo 2 que entrou no contexto: o atualizar sem mudanca logo depois da montagem."""
    conteudo = te.montar(job_estado_derivado)
    assert conteudo['estado']['passo_3']['passo_2_aplicado'] is True
    sem_custo(conteudo['atualizar'], custo_do_passo_2)


def test_salvo_atualizar_sem_mudanca_nao_confere(job_estado_salvo, custo_do_passo_2):
    """Com o briefing salvo e o passo 2 mudado sem fechar: o atualizar sem mudanca logo depois da montagem e logo
    depois do atalho do passo 3 com familias na tela."""
    job, funcoes = job_estado_salvo
    conteudo = te.montar(job)
    sem_custo(conteudo['atualizar'], custo_do_passo_2)
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2(s, job, funcoes, sorted(funcoes)[1])
    finally:
        s.parar()
    custo_do_passo_2.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and 'conferencia_do_passo_2' in custo_do_passo_2
    sem_custo(novo['atualizar'], custo_do_passo_2)
