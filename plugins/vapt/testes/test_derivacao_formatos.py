# -*- coding: utf-8 -*-
"""A derivacao por formato: texto e marca na borda do KV, o fundo que sangra, a rotacao, o formato que quebra e o
formato sem folha."""
import sys

import pytest

from apoio import derivacao as ap
from vapt import contratos
from vapt.derivacao import nucleo as nd
from vapt.derivacao import validacao as mval

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


def _derivar(laudo=None, briefing=None, specs=None, so=None):
    ctx = nd.contexto(laudo or ap.laudo(), briefing or ap.briefing())
    return nd.derivar_em_memoria(ctx, specs=specs or {}, arquivo_specs='specs/rascunho.json', so=so)


def _el(d, ident):
    return next(e for e in d['elementos'] if e['id'] == ident)


def test_a3_texto_e_marca_na_borda_do_kv_ficam_dentro_da_faixa_e_da_area_segura():
    camadas = [ap.camada(1, 'pixel', [0, 0, 400, 200]), ap.camada(30, 'smart_embutido', [320, 150, 400, 200]),
               ap.camada(40, 'texto', [20, 185, 300, 200], corpo=8)]
    laudo = ap.laudo(400, 200, camadas)
    chave = 'teste|faixa|480x300'
    specs = {chave: ap.spec(chave, {'faixas': [{'lado': 'inferior', 'px': 60}],
                                    'area_segura': {'px': 20, 'pct': None, 'lados': ['inferior', 'direita']}})}
    b = ap.briefing(funcoes={1: 'fundo', 30: 'logo_principal', 40: 'texto_legal'},
                    formatos=[ap.formato('faixa', 480, 300, chave=chave)], familias={'base': ap.decisao('composicao')})
    d = _derivar(laudo, b, specs)['formatos']['faixa']
    if d['situacao'] == 'devolvido':
        assert d['devolucao']['restricao']['fonte']['tipo'] == 'folha'
        return
    for ident in ('el30', 'el40'):
        c = _el(d, ident)['caixa']
        assert c[3] <= 240 + 1 and c[2] <= 460 + 1, (ident, c)
    assert not mval.reprovadas(d['validacoes'])


def test_a3_fundo_continua_sangrando_por_baixo_da_faixa():
    chave = 'teste|faixa|480x300'
    specs = {chave: ap.spec(chave, {'faixas': [{'lado': 'inferior', 'px': 48}]})}
    d = _derivar(briefing=ap.briefing(formatos=[ap.formato('f', 480, 300, chave=chave)],
                                      familias={'base': ap.decisao('composicao')}), specs=specs)['formatos']['f']
    assert d['situacao'] == 'derivado' and _el(d, 'el1')['caixa'][3] >= 300


def test_a4_base_arquivo_gira_com_a_rotacao():
    f = ap.formato('girado', 800, 400, rotacao={'graus': 90, 'sentido': 'horario'})
    for base in ('arquivo', 'composicao', 'area_util'):
        d = _derivar(briefing=ap.briefing(formatos=[f], familias={'base': ap.decisao(base)}))['formatos']['girado']
        assert d['situacao'] == 'devolvido' and d['devolucao']['motivo'] == 'troca_forte_de_orientacao', base


def test_m1_um_formato_que_quebra_nao_derruba_os_outros(monkeypatch):
    original = nd.derivar_formato

    def quebra(ctx, kv, mestres, formato, *a, **k):
        if formato['id'] == 'perto':
            raise ValueError('quebra de teste')
        return original(ctx, kv, mestres, formato, *a, **k)
    monkeypatch.setattr(nd, 'derivar_formato', quebra)
    r = _derivar()
    assert r['formatos']['mesmo']['situacao'] == 'derivado'
    d = r['formatos']['perto']
    assert d['situacao'] == 'devolvido' and d['devolucao']['motivo'] == 'erro_no_formato'
    assert d['devolucao']['medidas']['erro'] == 'ValueError'
    contratos.validar(d, 'derivacao/1')


def test_m4_formato_sem_folha_ou_com_outra_dimensao_nao_deriva_em_silencio():
    chave = 'teste|faixa|480x300'
    specs = {chave: ap.spec(chave, {'faixas': [{'lado': 'inferior', 'px': 100}],
                                    'dimensao': {'largura': 480, 'altura': 300}})}
    fmts = [ap.formato('a', 480, 300, chave=chave), ap.formato('b', 480, 300, chave=chave + 'x'),
            ap.formato('c', 960, 540, chave=chave), ap.formato('d', 480, 300, chave='humano|medida|480x300', sem_folha=True)]
    r = _derivar(briefing=ap.briefing(formatos=fmts, familias={'base': ap.decisao('composicao')}), specs=specs)
    f = r['formatos']
    assert f['a']['situacao'] == 'derivado'
    assert f['b']['situacao'] == 'devolvido' and f['b']['devolucao']['motivo'] == 'formato_sem_folha'
    assert f['c']['situacao'] == 'devolvido' and f['c']['devolucao']['motivo'] == 'dimensao_diferente_da_folha'
    assert f['d']['situacao'] == 'derivado' and any(x['codigo'] == 'formato_sem_folha' for x in f['d']['registros'])


def test_baixo_mesma_proporcao_vence_a_banda_do_quadrado():
    camadas = [ap.camada(1, 'pixel', [0, 0, 1051, 1000]), ap.camada(2, 'texto', [100, 100, 600, 200], corpo=40)]
    b = ap.briefing(funcoes={1: 'fundo', 2: 'titulo'}, formatos=[ap.formato('quase', 1052, 1000)],
                    familias={'base': ap.decisao('composicao')})
    d = _derivar(ap.laudo(1051, 1000, camadas), b)['formatos']['quase']
    assert d['situacao'] == 'derivado'


def test_baixo_motivo_de_orientacao_fica_com_mestres_demais():
    b = ap.briefing(formatos=[ap.formato('v300', 300, 600), ap.formato('v320', 320, 560)],
                    mestres=[{'id': 'kv', 'tipo': 'kv'}, ap.propria()], familias={'mestres_max': ap.decisao(1)})
    r = _derivar(briefing=b)
    assert r['formatos']['v300']['devolucao']['motivo'] == 'acima_do_numero_de_mestres'
    d = r['formatos']['v320']['devolucao']
    assert d['motivo'] == 'troca_forte_de_orientacao' and d['medidas']['mestres_max_atingido'] is True
