# -*- coding: utf-8 -*-
"""Item 7 (achatar e esticar, decisao 222), passo 0 da spec, secao 6: o job, o rascunho e o briefing sem esticar dao
hash, impressao, derivacao, contrato e PNG identicos aos da 0.19.7.

REGRAVAR sinteticos/oraculo-item7.json E PROIBIDO. Ele foi gravado por oraculo_item7.medir() no HEAD 44ecb2d (0.19.7),
sem nenhuma outra mudanca. Se este teste falhar, e regressao (corrija o codigo), ou a medida tem uma parte instavel. So
no segundo caso: corrija medir() e regrave o JSON SO a partir de um git worktree do 44ecb2d (nunca a partir do
branch), e diga por que no commit.

medir() roda uma vez por modulo (cerca de 30 a 45 s: deriva, monta a tela, renderiza o h1 do job sintetico); cada
chave do JSON e um caso."""
import json

import pytest

import oraculo_item7 as oraculo

GRAVADO = json.loads(oraculo.ARQUIVO.read_text(encoding='utf-8'))


@pytest.fixture(scope='module')
def medido():
    return oraculo.medir()


def test_as_chaves_sao_as_da_0_19_7(medido):
    assert sorted(medido) == sorted(GRAVADO), (sorted(set(GRAVADO) - set(medido)), sorted(set(medido) - set(GRAVADO)))


@pytest.mark.parametrize('chave', sorted(GRAVADO))
def test_igual_a_0_19_7(medido, chave):
    assert chave in medido, chave
    assert medido[chave] == GRAVADO[chave], chave


def test_a_versao_de_verdade_volta_depois_da_medida(medido):
    import vapt
    from vapt.derivacao import nucleo
    assert vapt.__version__ == vapt._versao() and nucleo.__version__ == vapt.__version__
