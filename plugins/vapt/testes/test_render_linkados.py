# -*- coding: utf-8 -*-
"""Os linkados no render: o confirmado de outro KV, o do modo de teste e o formato sem suporte."""
from PIL import Image
import json
import numpy as np
import sys

import pytest

from apoio import render as rap
from vapt import contratos
from vapt.job import nucleo
from vapt.render import contrato as mc
from vapt.render import execucao
from vapt.render import linkados
import sinteticos

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


def test_linkado_confirmado_de_outro_kv_nao_vale(tmp_path, pessoa):
    psd, campanha, _dados = rap.linkado_com_campanha(tmp_path / 'origem')
    job = rap.job_revisao(tmp_path, psd, campanha=campanha, fontes=False)
    uid = 'uuid-linkado-sintetico'
    linkados.confirmar(job, uid, 'entrada/campanha/arte-linkada.png', disparo=pessoa.exigir('linkado confirmar'))
    assert not mc.montar(job)[1]
    arq = job / mc.ARQUIVO_LINKADOS
    d = json.loads(arq.read_text(encoding='utf-8'))
    d['kv_sha256'] = '0' * 64
    arq.write_text(json.dumps(d), encoding='utf-8')
    assert 'linkados_de_outro_laudo' in {b['codigo'] for b in mc.montar(job)[1]}
    d['kv_sha256'] = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')['origem']['sha256']
    d['linkados'][0]['arquivo'] = 'entrada/campanha/../kv.psd'
    arq.write_text(json.dumps(d), encoding='utf-8')
    assert mc.montar(job)[1]


def test_linkado_confirmado_no_modo_de_teste_bloqueia_o_render(tmp_path, pessoa, monkeypatch):
    # revisao do M7a: a confirmacao do modo de teste da tela (origem fixture_de_teste) nunca chega ao master, nem a
    # confirmacao sem origem gravada; a acao de spec do modo de teste tambem bloqueia
    from vapt.entrega import portao
    from vapt.specs import importar
    psd, campanha, _dados = rap.linkado_com_campanha(tmp_path / 'origem')
    job = rap.job_revisao(tmp_path, psd, campanha=campanha, fontes=False)
    linkados.confirmar(job, 'uuid-linkado-sintetico', 'entrada/campanha/arte-linkada.png',
                       disparo=pessoa.exigir('linkado confirmar'))
    assert not mc.montar(job)[1] and portao.confirmacao_de_teste(job) is None
    arq = job / mc.ARQUIVO_LINKADOS
    d = json.loads(arq.read_text(encoding='utf-8'))
    for mexer in (lambda q: q.update(origem='fixture_de_teste'), lambda q: q.pop('origem')):
        mexer(d['linkados'][0]['confirmado_por'])
        arq.write_text(json.dumps(d), encoding='utf-8')
        assert 'linkado_confirmado_no_modo_de_teste' in {b['codigo'] for b in mc.montar(job)[1]}
        assert portao.confirmacao_de_teste(job) == 'confirmacao_de_fixture_de_teste'
    d['linkados'][0]['confirmado_por']['origem'] = 'da'
    arq.write_text(json.dumps(d), encoding='utf-8')
    assert not mc.montar(job)[1]
    monkeypatch.setattr(importar, 'ler_confirmacoes', lambda p: {'acoes': [{'por': 'fixture_de_teste'}]})
    assert 'spec_confirmada_no_modo_de_teste' in {b['codigo'] for b in mc.montar(job)[1]}


def test_linkado_em_formato_sem_suporte_bloqueia_e_cmyk_renderiza(tmp_path, pessoa):
    base = tmp_path / 'origem'
    campanha = base / 'campanha'
    campanha.mkdir(parents=True)
    isca = base / 'fora' / 'arte-linkada.png'
    isca.parent.mkdir()
    isca.write_bytes(b'x')
    (campanha / 'arte-linkada.png').write_bytes(b'%PDF-1.4 nao e imagem')
    psd = sinteticos.linkado(base / 'psd', isca, tamanho=21)
    job = rap.job_revisao(tmp_path, psd, campanha=campanha, fontes=False)
    linkados.confirmar(job, 'uuid-linkado-sintetico', 'entrada/campanha/arte-linkada.png',
                       disparo=pessoa.exigir('linkado confirmar'))
    assert 'linkado_formato_sem_suporte' in {b['codigo'] for b in mc.montar(job)[1]}
    jpg = rap.jpeg_cmyk_com_icc()
    novo = tmp_path / 'novo' / 'arte-linkada.png'
    novo.parent.mkdir()
    novo.write_bytes(jpg)
    nucleo.trocar_entrada(job, 'entrada/campanha/arte-linkada.png', novo)
    nucleo.proxima(job, todas=True)
    linkados.confirmar(job, 'uuid-linkado-sintetico', 'entrada/campanha/arte-linkada.png',
                       disparo=pessoa.exigir('linkado confirmar'))
    rel = execucao.renderizar(job, disparo=pessoa.exigir('render'))
    img = np.asarray(Image.open(job / 'render' / 'origem' / 'master.png').convert('RGB'))
    assert img[30, 40, 0] < 120 and img[30, 40, 1] > 150  # ciano, convertido do CMYK
    assert any(r['codigo'] == 'linkado_cmyk_sem_perfil' for r in rel['registros'])
