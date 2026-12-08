# -*- coding: utf-8 -*-
"""O portao do render: fonte e KV trocados sem job proxima, texto sem trecho conferido, trecho sem face e ajuste
sobre texto."""
import sys

import pytest

from apoio import fontes as ap
from apoio import job as ajob
from apoio import render as rap
from vapt import contratos
from vapt.job import nucleo
from vapt.render import contrato as mc
from vapt.render import execucao

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


def test_fonte_trocada_sem_job_proxima_recusa_o_render(tmp_path, pessoa):
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    execucao.renderizar(job, disparo=pessoa.exigir('render'))
    nova = tmp_path / 'nova' / 'inventada.ttf'
    ajob.gravar(nova.parent, 'inventada.ttf', ap.fonte(ps=rap.FONTE, avanco=900))
    rel = next(r for r in contratos.ler(job / 'estado.json', 'estado/1')['entradas'] if r.startswith('entrada/fontes/'))
    nucleo.trocar_entrada(job, rel, nova)
    assert not (job / 'render' / 'origem' / 'master.png').exists()  # o master velho cai com a troca
    with pytest.raises(execucao.ErroRender) as e:
        execucao.renderizar(job, disparo=pessoa.exigir('render'))
    assert e.value.motivo == 'bloqueio' and 'fases_desatualizadas' in str(e.value)


def test_kv_trocado_sem_job_proxima_recusa_e_a_pilha_usa_o_kv_atual(tmp_path, pessoa):
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    execucao.renderizar(job, disparo=pessoa.exigir('render'))
    outro = rap.psd_ajuste_sobre_texto(tmp_path / 'o2' / 'kv.psd', mesclagem='NORMAL')
    rel = next(r for r in contratos.ler(job / 'estado.json', 'estado/1')['entradas'] if r.startswith('entrada/kv'))
    nucleo.trocar_entrada(job, rel, outro)
    assert not (job / 'render' / 'origem' / 'master.png').exists()
    _c, bloqueios, _conf = mc.montar(job)
    assert {'fases_desatualizadas', 'laudo_de_outro_kv'} <= {b['codigo'] for b in bloqueios}
    nucleo.proxima(job, todas=True)
    contrato, bloqueios, _conf = mc.montar(job)
    kv = contratos.ler(job / 'estado.json', 'estado/1')['entradas'][rel]['sha256']
    assert not bloqueios and contrato['origem']['kv_sha256'] == kv


def test_texto_visivel_sem_trecho_conferido_reprova(tmp_path, pessoa, monkeypatch):
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    vazio = {'trechos': 0, 'confere': 0, 'diverge': 0, 'sem_resposta': 0, 'faces_carregadas': 0, 'faces_nao_carregadas': 0}
    cache = {'feito': True, 'copias_encontradas': 0, 'pdfs_encontrados': 0, 'arquivos_varridos': 1,
             'controle_encontrado': True, 'perfil_apagado': True, 'cache_control': 'no-store', 'metodo': 'x'}
    monkeypatch.setattr(execucao, 'texto_no_chromium', lambda *a, **k: ({}, [], vazio, cache, 'x'))
    with pytest.raises(execucao.ErroRender) as e:
        execucao.renderizar(job, disparo=pessoa.exigir('render'))
    assert e.value.motivo == 'texto_sem_trecho_conferido'
    assert not (job / 'render' / 'origem' / 'master.png').exists()


def test_trecho_com_tinta_sem_face_bloqueia(tmp_path, monkeypatch):
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    from vapt.fontes import casamento
    monkeypatch.setattr(casamento, 'casar', lambda ps, faces: (None, None, 0))
    _c, bloqueios, _conf = mc.montar(job)
    assert 'trecho_sem_face' in {b['codigo'] for b in bloqueios}


@pytest.mark.parametrize('mesclagem', [None, 'MULTIPLY'])
def test_ajuste_ou_mesclagem_sobre_texto_pede_aceite_do_da(tmp_path, pessoa, mesclagem):
    job = rap.job_revisao(tmp_path, rap.psd_ajuste_sobre_texto(tmp_path / 'o' / 'kv.psd', mesclagem))
    _c, bloqueios, confirmar = mc.montar(job)
    assert not bloqueios and [c['codigo'] for c in confirmar] == ['efeito_sobre_texto_sem_aplicar']
    with pytest.raises(execucao.ErroRender) as e:
        execucao.renderizar(job, disparo=pessoa.exigir('render'))
    assert e.value.motivo == 'pede_decisao_do_da'
    rel = execucao.renderizar(job, disparo=pessoa.exigir('render'), aceites=['efeito_sobre_texto_sem_aplicar'])
    assert rel['aceites'][0]['codigo'] == 'efeito_sobre_texto_sem_aplicar'


def test_clipping_dividido_por_texto_clipado_pede_aceite(tmp_path):
    job = rap.job_revisao(tmp_path, rap.psd_clip_dividido(tmp_path / 'o' / 'kv.psd'))
    _c, bloqueios, confirmar = mc.montar(job)
    assert 'clipping_dividido_por_texto' in {c['codigo'] for c in confirmar}
