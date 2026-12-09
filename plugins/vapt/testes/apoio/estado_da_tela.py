# -*- coding: utf-8 -*-
"""Os tres jobs sinteticos das provas do estado da tela (vapt.tela.estado) e o autosave do passo 2 pelas rotas dela.

  - o job novo de apoio.partida (KV hostil, folhas da Globo), sem briefing: o passo 3 espera o passo 2;
  - o KV da diagonal (sinteticos.kv_diagonal) com tres formatos: tres familias derivadas, uma delas separada pela
    regra do tamanho, o passo 2 e a versao de cada familia no rascunho e a familia horizontal confirmada;
  - o mesmo KV com o briefing salvo pelo ato da tela e depois o passo 2 mudado sem fechar: as familias saem do
    briefing gravado, e o atalho do passo 3 acontece com familias na tela.
Os modelos sao feitos com a hora do Vapt parada em HORA: o painel mostra a data de cada versao do briefing, e a guarda
do estado servido tira o sha do que a tela mostra. Cada caso trabalha numa copia nova do modelo."""
import contextlib

import pytest

from apoio import diagonal as adia
from apoio import job as ajob
from apoio import leitura as alei
from apoio import partida as apar
from apoio import servidor as asrv
from apoio.previa import ato
from sinteticos import kv_diagonal as KD
from vapt import plataforma
from vapt.briefing import modelo as mb
from vapt.tela import estado as te
from vapt.tela import rascunho as tr


# os formatos do KV da diagonal: o 300x600 sai do 1080x1920 pela regra do tamanho (decisao 208)
FORMATOS = [('f1080x1920', 1080, 1920), ('f300x600', 300, 600), ('f1920x1080', 1920, 1080)]


# a hora parada do Vapt nos modelos e nos atos que a pedem
HORA = '2026-12-08T09:30:00-03:00'


@contextlib.contextmanager
def hora_parada():
    """A hora do Vapt parada em HORA. Os fixtures de modulo usam o contexto direto, porque o monkeypatch e de cada
    teste."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(mb, 'agora', lambda: HORA)
        yield


def sem_isolador():
    if plataforma.obter().nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')


def passo_2_pela_metade(s, job, funcoes, n=1):
    """O autosave do passo 2 com a funcao das n primeiras camadas: a assinatura do passo 2 muda e a conferencia do
    motor continua recusando. Sem o passo 1, para as escolhas dele ficarem as da montagem."""
    corpo = {'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': {},
             'funcoes': {str(lid): {'funcao': funcoes[lid], 'observacao': None} for lid in sorted(funcoes)[:n]}}
    assert asrv.escrever(s, '/api/rascunho', corpo, cookie=asrv.entrar(s))[0] == 200
    assert (job / tr.ARQUIVO).exists()


def passo_2(s, job, funcoes, fora=None):
    """O autosave do passo 2 da diagonal, sem a funcao da camada fora (a conferencia do motor recusa, e o contexto da
    tela fica o do briefing gravado) ou inteiro (o passo 2 entra no contexto). As familias do rascunho vao como
    estao."""
    p2 = adia.passo_2_diagonal(funcoes)
    if fora is not None:
        del p2['funcoes'][str(fora)]
    familias = tr.ler(job, tr.laudo_sha256(job))[0]['familias']
    corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias}, **p2)
    assert asrv.escrever(s, '/api/rascunho', corpo, cookie=asrv.entrar(s))[0] == 200


def modelo_espera(pasta):
    """O job novo sem briefing: {'job', 'funcoes'}."""
    with hora_parada():
        job, funcoes = apar.criar(pasta)
    return {'job': job, 'funcoes': funcoes}


def espera(modelo, tmp_path):
    """(copia do job, funcoes)."""
    return ajob.copiar_job(modelo, tmp_path), modelo['funcoes']


def modelo_derivado(pasta):
    """O KV da diagonal com o passo 2 e a versao de cada familia no rascunho e a familia horizontal confirmada pelo
    ato da janela: {'job', 'horizontal'}."""
    sem_isolador()
    with hora_parada():
        j = KD.criar_job(pasta, FORMATOS)
        conteudo = te.montar(j['job'])
        familias = {gid: {'versao': adia.versao_limpa(conteudo, gid), 'confirmada': False, 'edicoes': [],
                          'quebras': []} for gid in conteudo['familias']}
        horizontal = alei.familia_de(conteudo, 'f1920x1080')
        s = asrv.servidor_tela(j['job'], conteudo)
        try:
            b = asrv.entrar(s)
            corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                         **adia.passo_2_diagonal(j['funcoes']))
            assert asrv.escrever(s, '/api/rascunho', corpo, cookie=b)[0] == 200
            f = familias[horizontal]
            ato(s, b, 'familia', {'familia': horizontal, 'versao': f['versao'], 'edicoes': [], 'quebras': []})
        finally:
            s.parar()
    return {'job': j['job'], 'horizontal': horizontal}


def derivado(modelo, tmp_path):
    """A copia do job."""
    return ajob.copiar_job(modelo, tmp_path)


def modelo_salvo(pasta):
    """O KV da diagonal com o briefing salvo pelo ato da tela (todas as familias confirmadas) e depois o passo 2
    mudado sem fechar: {'job', 'funcoes'}. Com o passo 2 do rascunho fechado, a montagem usaria o contexto dele, e o
    atalho do passo 3 nao aconteceria."""
    sem_isolador()
    with hora_parada():
        j = KD.criar_job(pasta, FORMATOS)
        conteudo = te.montar(j['job'])
        escolhas = {gid: {'versao': adia.versao_limpa(conteudo, gid), 'edicoes': []} for gid in conteudo['familias']}
        adia.salvar(j['job'], conteudo, escolhas, adia.passo_2_diagonal(j['funcoes']), [f for f, _l, _a in FORMATOS])
        s = asrv.servidor_tela(j['job'], te.montar(j['job']))
        try:
            passo_2(s, j['job'], j['funcoes'], min(j['funcoes']))
        finally:
            s.parar()
    return {'job': j['job'], 'funcoes': j['funcoes']}


def salvo(modelo, tmp_path):
    """(copia do job, funcoes)."""
    return ajob.copiar_job(modelo, tmp_path), modelo['funcoes']
