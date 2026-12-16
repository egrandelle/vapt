# -*- coding: utf-8 -*-
"""A regra da tinta e uma so: o leitor, o render e a medida decidem com vapt.texto.regras.tem_tinta."""
import pytest

from vapt.leitor import extrair
from vapt.texto import regras

# caractere, tem tinta
CASOS = [
    ('\u200b', False), ('\u200c', False), ('\u200d', False), ('\u00ad', False), ('\ufeff', False), ('\u2060', False),
    (' ', False), ('\u00a0', False), ('\u2003', False), ('\u3000', False),
    ('\x07', False), ('\x00', False), ('\u2028', False), ('\u2029', False),
    ('\t', False), ('\r', False), ('\n', False), ('\x03', False),
    ('A', True), ('z', True), ('ß', True), ('7', True), ('-', True), ('é', True), ('\U0001F600', True),
]


@pytest.mark.parametrize('ch,tinta', CASOS)
def test_o_leitor_e_a_regra_do_texto_dao_o_mesmo(ch, tinta):
    assert extrair.tem_tinta(ch) is regras.tem_tinta(ch) is tinta, repr(ch)


def test_o_leitor_usa_o_objeto_da_regra_do_texto():
    assert extrair.tem_tinta is regras.tem_tinta


def test_o_trecho_so_com_invisiveis_nao_tem_tinta_no_leitor():
    assert not any(extrair.tem_tinta(ch) for ch in '\u200b\u00ad\ufeff\u2060 \t')
    assert any(extrair.tem_tinta(ch) for ch in 'AB\u200bCD')
