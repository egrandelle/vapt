# -*- coding: utf-8 -*-
"""Decisao 219 (caminho C), etapa 1: o servidor diz quem pode entrar na oferta dos apagados de outra familia.

  - Editor.fora_da_copia: a regra da copia (Editor._fora_da_copia, decisao 215) com a trava do Editor; fora a
    familia sem arquivo de edicao, com a mestre propria, devolvida por guarda do motor e com spec por confirmar; a
    familia que sai direto do KV (sem galeria) fica dentro (pode ser origem);
  - a montagem: cada grupo de estado['orientacoes'] com fora_do_c igual a regra;
  - estado['confirmadas']: o resultado de familias_confirmadas (o mesmo que a lista do que falta usa), na montagem e no
    recarregar; a confirmacao de outra versao da galeria nao conta.
Tudo sintetico: o KV da diagonal (sinteticos.kv_diagonal), numa pasta temporaria; nenhum job real.
"""
import copy

import pytest

import test_copia_entre_familias_editor as tce
import test_familia_diagonal as tfd
import test_tela_escrita as tte
import test_tela_servidor as tts
from vapt import contratos
from vapt.derivacao import nucleo as nd
from vapt.tela import atos as ta
from vapt.tela import edicao
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts


@pytest.fixture(scope='module')
def job(tmp_path_factory):
    return tce._criar(tmp_path_factory.mktemp('apagados-219'))


def _grupos(conteudo):
    return {g['id']: g for o in conteudo['estado']['orientacoes'] for g in o['grupos']}


# ------------------------------------------------------------------ fora_do_c
def test_fora_do_c_na_montagem_e_a_regra_da_copia(job):
    ed, g = job['editor'], job['gid']
    grupos = _grupos(job['conteudo'])
    assert set(grupos) == set(job['conteudo']['familias'])
    for gid, x in grupos.items():
        assert x['fora_do_c'] is ed._fora_da_copia(gid) is ed.fora_da_copia(gid), gid
    # o 1080x1920 sai direto do KV (sem galeria): fica dentro, pode ser origem
    assert ed.derivados['f1080x1920']['situacao'] == 'derivado' and job['conteudo']['familias'][g['f1080x1920']][
        'versoes'] == []
    assert grupos[g['f1080x1920']]['fora_do_c'] is False
    # e as familias com galeria tambem
    assert grupos[g['f1920x1080']]['fora_do_c'] is False and job['conteudo']['familias'][g['f1920x1080']]['versoes']


@pytest.mark.parametrize('mudanca', ['sem_arquivo', 'mestre_propria', 'guarda', 'por_confirmar'])
def test_fora_do_c_sem_arquivo_mestre_propria_guarda_nem_spec_a_confirmar(job, monkeypatch, mudanca):
    ed, g = job['editor'], job['gid']
    gid = g['f1080x1920']
    assert ed.fora_da_copia(gid) is False
    if mudanca == 'sem_arquivo':
        real = ed.arquivo_de_edicao
        monkeypatch.setattr(ed, 'arquivo_de_edicao', lambda x: None if x == gid else real(x))
    else:
        d = copy.deepcopy(ed.derivados['f1080x1920'])
        if mudanca == 'mestre_propria':
            d['mestre'] = dict(d.get('mestre') or {}, tipo='propria')
        elif mudanca == 'guarda':
            d.update(situacao='devolvido', devolucao={'motivo': 'formato_sem_folha'})
        else:
            d.update(situacao='devolvido', devolucao={'motivo': nd.MOTIVO_SPEC_POR_CONFIRMAR})
        monkeypatch.setitem(ed.derivados, 'f1080x1920', d)
    assert ed.fora_da_copia(gid) is True and ed._fora_da_copia(gid) is True
    assert ed.fora_da_copia(g['f1080x1350']) is False


def test_fora_do_c_da_montagem_vem_do_editor(job, monkeypatch):
    g = job['gid']
    alvo = g['f1920x1080']
    monkeypatch.setattr(edicao.Editor, '_fora_da_copia', lambda self, gid: gid == alvo)
    grupos = _grupos(te.montar(job['job']))
    assert {gid: x['fora_do_c'] for gid, x in grupos.items()} == {gid: gid == alvo for gid in grupos}


# ------------------------------------------------------------------ estado['confirmadas']
def _confirmar(j, conteudo, gids, familias=None):
    """Pelas rotas da tela: com familias, o rascunho com elas, o passo 2 e o modo de dados; depois o ato "Confirmar
    familia" em cada uma de gids, com o que o rascunho tem."""
    s = ts.ServidorTela(conteudo, pasta=j['job'], modo_teste=True,
                        atos=ta.atos_do_job(j['job'], conteudo=conteudo)).iniciar()
    try:
        biscoito = tts._entrar(s)
        if familias is not None:
            corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                         **tfd._passo_2_diagonal(j['funcoes']))
            assert tte._escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
            tfd._ato(s, biscoito, 'modo_dados', {'modo': 'c'})
        for gid in gids:
            f = tr.ler(j['job'], tr.laudo_sha256(j['job']))[0]['familias'][gid]
            tfd._ato(s, biscoito, 'familia', {'familia': gid, 'versao': f['versao'], 'edicoes': f['edicoes'],
                                              'quebras': f.get('quebras') or []})
    finally:
        s.parar()


def test_confirmadas_na_montagem_e_no_recarregar(tmp_path, monkeypatch):
    j = tce._criar(tmp_path)
    g = j['gid']
    vistas = []
    real = te.familias_confirmadas

    def espia(*a, **k):
        r = real(*a, **k)
        vistas.append(set(r))
        return r
    monkeypatch.setattr(te, 'familias_confirmadas', espia)
    a, b = g['f1080x1920'], g['f1920x1080']
    familias = {gid: tce._f(tfd._versao_limpa(j['conteudo'], gid)) for gid in j['conteudo']['familias']}
    familias[a] = tce._f(None, edicoes=[{'elemento': j['el']['verde'], 'acao': 'apagar'}])
    _confirmar(j, j['conteudo'], [a], familias)
    vistas.clear()
    conteudo = te.montar(j['job'])
    # a mesma lista que o que falta recebe
    assert vistas == [{a}] and conteudo['estado']['confirmadas'] == [a]
    # o ato confirma outra familia; o recarregar (depois de cada ato) traz a lista nova
    _confirmar(j, conteudo, [b])
    vistas.clear()
    novo = conteudo['recarregar']()
    assert vistas == [{a, b}] and novo['confirmadas'] == sorted([a, b])
    # a confirmacao de outra versao da galeria nao conta (decisoes-v1.md, n 218, 7)
    dados = tr.ler(j['job'], tr.laudo_sha256(j['job']))[0]
    dados['familias'][b]['confirmacao']['galeria'] = '0.19.3'
    contratos.gravar(j['job'] / tr.ARQUIVO, dados, tr.ESQUEMA)
    assert conteudo['recarregar']()['confirmadas'] == [a]
    assert te.montar(j['job'])['estado']['confirmadas'] == [a]
