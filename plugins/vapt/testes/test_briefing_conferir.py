# -*- coding: utf-8 -*-
"""O conferir do briefing: a mestre sem elemento, os ids reservados e as regras de bloco."""
import argparse
import sys

import pytest

from apoio import blocos as ablo
from apoio import derivacao as ap
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import solver as msol


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_m1_mestre_sem_elemento_e_recusada_e_o_solver_vazio_nao_levanta():
    camadas = [ap.camada(1, 'pixel', [0, 0, 400, 200])]
    b = ap.briefing(funcoes={1: 'fora_da_peca'}, formatos=[ap.formato('perto', 480, 300)], ancoras={})
    assert any(e['codigo'] == 'mestre_sem_elemento' for e in mb.conferir(ap.laudo(400, 200, camadas), b, ap.JOB))
    assert msol.resolver([], (400, 200), (480, 300), {}, []) == ([], [], [])


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_m3_ids_reservados_sao_recusados():
    from vapt import render as cli_r
    for ident in ('devolucoes', 'origem', 'nul', 'con', 'aux', 'prn', 'com1', 'com9', 'lpt1', 'lpt9'):
        b = ap.briefing(formatos=[ap.formato(ident, 480, 300)])
        with pytest.raises(contratos.ErroContrato):
            contratos.validar(b, 'briefing/1')
        assert any(e['codigo'] == 'formato_id_reservado' for e in mb.conferir(ap.laudo(), b, ap.JOB)), ident
    for ident in ('devolucoes', 'nul', 'con', 'com1', 'lpt1'):
        with pytest.raises(argparse.ArgumentTypeError):
            cli_r._id_formato(ident)
    assert cli_r._id_formato('origem') == 'origem' and cli_r._id_formato('com10') == 'com10'


def test_100_bloco_com_regras_diferentes_e_recusado_no_conferir():
    laudo, funcoes = ablo.cena()
    b = ablo.briefing(funcoes)
    erros = [e for e in mb.conferir(laudo, b) if e['codigo'] == 'bloco_com_regras_diferentes']
    assert len(erros) == 1
    assert set(erros[0]['medidas']['camadas']) == {1, 2, 3, 4, 5}
    assert erros[0]['medidas']['regras'] == ['contain', 'cover']
    d = ablo.derivar(laudo, b)
    assert d['devolucao']['motivo'] == 'bloco_com_regras_diferentes'


def test_100_regra_do_bloco_vale_para_o_bloco():
    laudo, funcoes = ablo.cena()
    b = ablo.briefing(funcoes, regras_bloco={3: 'contain'})
    assert 'bloco_com_regras_diferentes' not in ablo.codigos(laudo, b)
    d = ablo.derivar(laudo, b)
    bl = next(e for e in d['elementos'] if 1 in e['layer_ids'])
    assert bl['regra'] == 'contain'
    b2 = ablo.briefing(funcoes, regras_bloco={3: 'contain', 4: 'cover'})
    assert 'regra_de_bloco_conflitante' in ablo.codigos(laudo, b2)
    b3 = ablo.briefing(funcoes, regras_bloco={1: 'cover', 10: 'cover'})
    assert 'regra_de_bloco_sem_bloco' in ablo.codigos(laudo, b3)
