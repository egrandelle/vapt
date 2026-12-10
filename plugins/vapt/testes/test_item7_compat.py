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


# Casos que mudaram de proposito depois da 0.19.7, com a decisao que os mudou. O JSON segue intacto: o caso fica
# marcado como falha esperada e estrita (xfail strict). Se voltar a dar igual a 0.19.7, o teste quebra.
MUDADOS_DE_PROPOSITO = {
    # Decisao 242 (0.28.0): a copia entre familias nao para mais na escala 1. Do 1080x1350 para o 2160x3840 a copia
    # dobra, e a caixa do elemento sai com o dobro da largura. Com o motor de antes da 0.28.0, o caso da igual.
    'copia/em_pe/v1080x1350/v2160x3840/edicoes': 'decisao 242: a copia para o formato maior passa da escala 1',
}


@pytest.mark.parametrize('chave', [
    pytest.param(c, marks=pytest.mark.xfail(strict=True, reason=MUDADOS_DE_PROPOSITO[c]))
    if c in MUDADOS_DE_PROPOSITO else c for c in sorted(GRAVADO)])
def test_igual_a_0_19_7(medido, chave):
    assert chave in medido, chave
    assert medido[chave] == GRAVADO[chave], chave


def test_a_versao_de_verdade_volta_depois_da_medida(medido):
    import vapt
    from vapt.derivacao import nucleo
    assert vapt.__version__ == vapt._versao() and nucleo.__version__ == vapt.__version__
