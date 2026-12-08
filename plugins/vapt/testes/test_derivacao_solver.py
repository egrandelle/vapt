# -*- coding: utf-8 -*-
"""A hierarquia de forcas do solver: a media vence a fraca, e a forca seguinte que nao anda fica com a solucao da
anterior."""
import sys

import pytest

from apoio import derivacao as ap
from vapt.derivacao import nucleo as nd
from vapt.derivacao import solver as msol


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_m2_hierarquia_estrita_media_vence_fraca_em_elemento_fino():
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    for w0 in (40.0, 2.0):
        els = [{'id': 'a', 'caixa': [100.0, 100.0, 300.0, 140.0], 'sangra': sg, 'classe': 'texto', 'funcao': 'titulo',
                'regra': 'constante', 'ancora': ('esquerda', 'topo')},
               # b comeca 10 px a direita de a: sem alinhamento entre os dois (com alinhamento, a e b formam um grupo
               # que anda pela ancora do maior; rodada 3), o teste fica so na hierarquia de forcas
               {'id': 'b', 'caixa': [110.0, 300.0, 110.0 + w0, 340.0], 'sangra': sg, 'classe': 'base',
                'funcao': 'grafismo', 'regra': 'constante', 'ancora': ('direita', 'topo')}]
        for U in (1920.0, 3840.0):
            W, H = U, U * 0.5625
            caixas, escalas, _r = msol.resolver(els, (1920.0, 1080.0), (W, H), {}, [W / 1920.0, 1.0])
            alvo_a = 100.0 / 1920.0 * W
            alvo_b = W - (1920.0 - els[1]['caixa'][2]) / 1920.0 * W
            assert abs(caixas[0][0] - alvo_a) < 1e-4, (w0, U, caixas[0])
            assert abs(caixas[1][2] - alvo_b) < 1e-4, (w0, U, caixas[1])


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_m2_forca_seguinte_que_nao_anda_fica_com_a_solucao_da_anterior(monkeypatch):
    """No corpus (KV B 960x576), o otimo preso de uma forca deixou a seguinte sem solucao numerica; isso nunca e
    uma obrigatoria que nao fecha."""
    original = msol._linprog
    chamadas = []

    def falha_na_terceira(c, *a, **k):
        chamadas.append(1)
        r = original(c, *a, **k)
        if len(chamadas) == 3:  # 1: cabe; 2: forte; 3: media
            r.status = 2
        return r
    monkeypatch.setattr(msol, '_linprog', falha_na_terceira)
    kv = nd.mestre_do_kv(nd.contexto(ap.laudo(), ap.briefing()))
    caixas, escalas, _r = msol.resolver(kv['elementos'], (400, 200), (480, 300), {}, [1.0] * len(kv['elementos']))
    assert len(caixas) == len(kv['elementos'])


def test_m2_media_vence_fraca_e_o_teste_falha_com_a_ordem_invertida(monkeypatch):
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    # um grafismo (nao conteudo: a forca forte da escala de conteudo, decisoes-v1.md 132, nao entra)
    els = [{'id': 'a', 'caixa': [100.0, 100.0, 300.0, 140.0], 'sangra': sg, 'classe': 'base', 'funcao': 'grafismo',
            'regra': 'constante', 'ancora': ('esquerda', 'topo')}]

    def escala():
        _c, escalas, _r = msol.resolver(els, (1920.0, 1080.0), (3840.0, 1080.0), {}, [3.0])
        return escalas[0]
    # a margem da mestre (media) prende a altura: 100 em cima e 940 embaixo deixam 40 px, escala 1; a regra (fraca)
    # pedia 3
    assert escala() == pytest.approx(1.0, abs=1e-4)
    monkeypatch.setattr(msol, 'FORCAS', ('strong', 'weak', 'medium'))
    assert escala() != pytest.approx(1.0, abs=1e-4)
