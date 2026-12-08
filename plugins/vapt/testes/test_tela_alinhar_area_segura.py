# -*- coding: utf-8 -*-
"""Alinhar pela area segura sem folha: a margem de cada membro, o grupo na borda da peca e a intencao que nao depende
da ordem dos cliques."""
import pytest

from apoio import alinhar as aali
from apoio import kv_b as akvb
from apoio import leitura as alei
from vapt.derivacao import proposta
from vapt.tela import edicao as ed


def test_area_segura_sem_folha_e_a_margem_do_membro():
    cf = {'W': 1000.0, 'H': 500.0, 'quadro': [50.0, 40.0, 950.0, 460.0], 'areas': {}}
    assert proposta.quadros_do_membro(cf)['area_segura'] == [50.0, 40.0, 950.0, 460.0]
    # a area util sozinha tambem nao e area segura: a pagina so liga "Área segura" com area segura na folha
    util = dict(cf, areas={'area_util': {'caixa': [10.0, 10.0, 990.0, 490.0]}})
    assert proposta.quadros_do_membro(util)['area_segura'] == [50.0, 40.0, 950.0, 460.0]
    com = dict(cf, areas={'area_segura': {'caixa': [20.0, 20.0, 980.0, 480.0]}})
    assert proposta.quadros_do_membro(com)['area_segura'] == [20.0, 20.0, 980.0, 480.0]


def test_alinhar_de_novo_na_borda_da_peca_nao_tira_o_grupo_dela():
    caixas = {'t': [24.0, 40.0, 200.0, 72.0], 'i': [52.0, 124.0, 72.0, 144.0]}
    um = [{'elemento': 't', 'elementos': ['t', 'i'], 'acao': 'alinhar', 'alvo': 'margem_esquerda',
           'referencia': 'area_segura'}]
    q = {'margem': [20.0, 10.0, 380.0, 190.0], 'area_segura': [0.0, 0.0, 400.0, 200.0]}
    c1 = ed.aplicar(caixas, um, 400, 200, q)[0]
    c2 = ed.aplicar(caixas, um + um, 400, 200, q)[0]
    firmado = ed.firmar(c1, ed.intencoes(um), q, 400, 200)[0]
    for c in (c1, c2, firmado):
        assert c['t'][0] == pytest.approx(0.0) and c['i'][0] == pytest.approx(28.0), c


def test_derivacao_alinha_pela_area_segura_sem_folha_na_margem_de_cada_membro():
    eds = [{'elemento': aali.BLOCO[0], 'elementos': aali.BLOCO, 'acao': 'alinhar', 'alvo': 'margem_esquerda',
            'referencia': 'area_segura'}]
    ctx, depois = aali.derivar(eds)
    for fs in aali.FAMILIAS.values():
        for fid, _w, _h in fs:
            d = depois[fid]
            assert d['situacao'] == 'derivado', (fid, d.get('devolucao'))
            u = alei.uniao([alei.caixas(d)[k] for k in aali.BLOCO])
            assert u[0] == pytest.approx(aali.quadro_do_membro(ctx, fid)[0], abs=akvb.TOL), (fid, u)


@pytest.mark.parametrize('edicoes', [
    [{'elemento': 'el%d' % akvb.ASS, 'acao': 'mover', 'dx': 0.0, 'dy': -0.06}],
    [{'elemento': 'el%d' % akvb.ASS, 'acao': 'escalar', 'fator': 1.5, 'fx': 0, 'fy': 1},
     {'elemento': 'el%d' % akvb.ASS, 'acao': 'mover', 'dx': 0.0, 'dy': -0.1}],
], ids=['subir', 'aumentar_e_subir'])
def test_mexer_na_assinatura_nao_desmonta_o_packshot(edicoes):
    ctx, antes = akvb.contexto_b()
    for fid, _w, _h in akvb.FAMILIA_B:
        lay = akvb.layout(ctx, antes, fid, edicoes)
        partida = alei.caixas(antes[fid])
        for k in akvb.PACK_B:
            assert lay['caixas'][k] == pytest.approx(partida[k], abs=akvb.TOL), (fid, k, partida[k], lay['caixas'][k])
        # decisao 185: a assinatura pode encaixar na linha de um produto, e nenhum produto anda
        assert not [a for a in lay['alinhados'] if a['elementos'][0] in akvb.PACK_B], lay['alinhados']


def test_intencao_de_alinhamento_nao_depende_da_ordem_dos_cliques():
    # o icone i, que o DA nao mexeu, fica perto do topo de a (5 px) e do topo de b (3 px), dois do mesmo grupo
    caixas = {'a': [100.0, 100.0, 150.0, 150.0], 'b': [160.0, 92.0, 200.0, 152.0], 'i': [400.0, 95.0, 420.0, 120.0]}
    saidas = []
    for ordem in (['a', 'b'], ['b', 'a']):
        novas, _alinhados = ed.normalizar(caixas, ordem, 800, 400, grupos=[ordem])
        saidas.append(novas)
    assert saidas[0] == saidas[1], saidas
    # decisao 185: i fica, e o grupo encaixa pela linha mais perto (o topo de b no de i, 3 px)
    assert saidas[0]['i'] == caixas['i']
    assert saidas[0]['b'][1] == pytest.approx(95.0) and saidas[0]['a'][1] == pytest.approx(103.0)
