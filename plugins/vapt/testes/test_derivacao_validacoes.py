# -*- coding: utf-8 -*-
"""As validacoes da derivacao: o membro inteiro no canvas, o fundo na faixa ambigua, a cena que cobre o texto, as
colisoes, o corpo do texto legal e a margem da mestre."""
import pytest

from apoio import blocos as ablo
from apoio import derivacao as ap
from vapt import limites
from vapt.derivacao import nucleo as nd
from vapt.derivacao import validacao as mval


@pytest.mark.parametrize('dims', [(760, 240), (800, 250), (300, 250), (600, 240)])
def test_a3_membro_inteiro_no_canvas_nao_sai_cortado(dims):
    laudo, funcoes = ablo.cena()
    W, H = dims
    d = ablo.derivar(laudo, ablo.briefing(funcoes, formatos=[ap.formato('f', W, H)], regras_bloco={1: 'cover'},
                           familias={'faixa': ap.decisao(4.0)}))
    if d['situacao'] == 'devolvido':
        r = d['devolucao']['restricao'] or {}
        assert d['devolucao']['motivo'] == 'restricao_obrigatoria_nao_fecha', d['devolucao']
        assert r['nome'].startswith('membro_dentro') and r.get('fonte'), r
        return
    bl = next(e for e in d['elementos'] if 2 in e['layer_ids'])
    tr = bl['transformacao']
    s, (ox, oy), (dx, dy) = tr['s'], tr['origem_doc'], tr['destino']
    g = [250, 40, 330, 190]
    gg = [s * (g[0] - ox) + dx, s * (g[1] - oy) + dy, s * (g[2] - ox) + dx, s * (g[3] - oy) + dy]
    tol = limites.valor('derivacao.enquadramento_tolerancia_px')
    assert gg[0] >= -tol and gg[1] >= -tol and gg[2] <= W + tol and gg[3] <= H + tol, gg
    assert any(v['nome'] == 'membro_dentro_do_canvas' for v in d['validacoes'])


def test_m2_fundo_na_faixa_ambigua_registra_e_avisa():
    camadas = [ablo.camada(1, 'pixel', [0, 0, 400, 189]), ablo.camada(2, 'pixel', [10, 10, 60, 60]),
               ablo.camada(3, 'pixel', [330, 120, 390, 180]), ablo.camada(10, 'texto', [70, 20, 300, 60], corpo=40),
               ablo.camada(30, 'smart_embutido', [20, 150, 70, 190])]
    funcoes = {1: 'fundo', 2: 'grafismo', 3: 'imagem', 10: 'titulo', 30: 'logo_principal'}
    laudo = ap.laudo(400, 200, camadas)
    b = ablo.briefing(funcoes, regras_bloco={1: 'cover'})
    m = ablo.mestre(laudo, b)
    assert [x['elemento'] for x in m['fundo_ambiguo']] == ['el1']
    d = ablo.derivar(laudo, b)
    assert any(v['nome'] == 'fundo_de_cena_ambiguo' and v['situacao'] == 'avisa' for v in d['validacoes'])
    lim = limites.obter('derivacao.bloco_fundo_faixa_ambigua')
    assert lim.fonte and lim.situacao == 'a_calibrar'


def test_m4_cena_opaca_acima_do_texto_que_passa_a_cobrir_reprova():
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    els = [{'id': 'el1', 'funcao': 'titulo', 'regra': 'raiz_area', 'classe': 'texto', 'sangra': sg, 'z': [1, 1],
            'opaco': True},
           {'id': 'el2', 'funcao': 'grafismo', 'regra': 'contain', 'classe': 'base', 'sangra': sg, 'z': [2, 2],
            'opaco': True}]
    kv = {'el1': {'caixa': [0, 0, 10, 10], 'classe': 'texto', 'z': [1, 1]},
          'el2': {'caixa': [20, 0, 30, 10], 'classe': 'base', 'z': [2, 2]}}
    esperado = {'el1': ('titulo', 'raiz_area'), 'el2': ('grafismo', 'contain')}
    val = mval.validar((100, 100), {}, els, [[0, 0, 10, 10], [5, 0, 15, 10]], [1.0, 1.0], kv, esperado)
    v = next(x for x in val if x['nome'] == 'cena_cobre_conteudo')
    assert v['situacao'] == 'reprova' and v['medidas']['pares'] == [['el2', 'el1']]
    # a mesma cena embaixo do texto nao reprova
    els[1]['z'] = kv['el2']['z'] = [0, 0]
    val = mval.validar((100, 100), {}, els, [[0, 0, 10, 10], [5, 0, 15, 10]], [1.0, 1.0], kv, esperado)
    assert next(x for x in val if x['nome'] == 'cena_cobre_conteudo')['situacao'] == 'ok'
    lim = limites.obter('derivacao.cobertura_nova_cena_sobre_conteudo_max')
    assert lim.fonte and lim.situacao == 'a_calibrar'


def test_b4_indeterminado_com_tinta_conta_como_conteudo_na_colisao():
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    els = [{'id': 'el1', 'funcao': 'indeterminado', 'regra': 'x', 'classe': 'indeterminado', 'sangra': sg},
           {'id': 'el2', 'funcao': 'titulo', 'regra': 'x', 'classe': 'texto', 'sangra': sg}]
    kv = {'el1': {'caixa': [0, 0, 10, 10]}, 'el2': {'caixa': [20, 0, 30, 10]}}
    val = mval.validar((100, 100), {}, els, [[0, 0, 25, 10], [20, 0, 30, 10]], [1.0, 1.0], kv,
                       {'el1': ('indeterminado', 'x'), 'el2': ('titulo', 'x')})
    assert next(v for v in val if v['nome'] == 'colisao_nova_contra_a_origem')['situacao'] == 'reprova'


def test_b5_corpo_do_texto_legal_abaixo_do_minimo_avisa():
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    els = [{'id': 'el40', 'funcao': 'texto_legal', 'regra': 'constante', 'classe': 'texto', 'sangra': sg,
            'corpo_px': 8.0}]
    kv = {'el40': {'caixa': [0, 0, 50, 8]}}
    minimo = limites.valor('derivacao.corpo_minimo_legal_px')
    val = mval.validar((100, 100), {}, els, [[0, 0, 25, 4]], [0.5], kv, {'el40': ('texto_legal', 'constante')})
    v = next(x for x in val if x['nome'] == 'corpo_minimo_do_legal')
    assert (v['situacao'] == 'avisa') == (8.0 * 0.5 < minimo)
    assert limites.obter('derivacao.corpo_minimo_legal_px').situacao == 'a_calibrar'


def test_colisao_nova_reprova_texto_contra_texto():
    sg = {'esq': False, 'topo': False, 'dir': False, 'base': False}
    els = [{'id': 'el1', 'funcao': 'titulo', 'regra': 'x', 'classe': 'texto', 'sangra': sg},
           {'id': 'el2', 'funcao': 'texto_legal', 'regra': 'x', 'classe': 'texto', 'sangra': sg}]
    kv = {'el1': {'caixa': [0, 0, 10, 10]}, 'el2': {'caixa': [20, 0, 30, 10]}}
    val = mval.validar((100, 100), {}, els, [[0, 0, 25, 10], [20, 0, 30, 10]], [1.0, 1.0], kv,
                       {'el1': ('titulo', 'x'), 'el2': ('texto_legal', 'x')})
    assert next(v for v in val if v['nome'] == 'colisao_nova_contra_a_origem')['situacao'] == 'reprova'


def test_100_validacao_confere_a_funcao_de_cada_membro():
    laudo, funcoes = ablo.cena()
    b = ablo.briefing(funcoes, regras_bloco={1: 'cover'})
    d0 = ablo.derivar(laudo, b)
    v0 = next(v for v in d0['validacoes'] if v['nome'] == 'regra_por_funcao' and 'el1' in v['elementos'])
    b2 = ablo.briefing({**funcoes, 3: 'grafismo'}, regras_bloco={1: 'cover'})
    d1 = ablo.derivar(laudo, b2)
    v1 = next(v for v in d1['validacoes'] if v['nome'] == 'regra_por_funcao' and 'el1' in v['elementos'])
    assert v0['medidas']['funcoes_membros'] != v1['medidas']['funcoes_membros']
    assert [3, 'grafismo'] in v1['medidas']['funcoes_membros']
    # o layout com a funcao de um membro diferente da do briefing relido reprova
    ctx = nd.contexto(laudo, b)
    kv = nd.mestre_do_kv(ctx)
    esp = nd.esperado_do_briefing(laudo, b2, kv['elementos'])
    bl = next(e for e in kv['elementos'] if e['id'] == 'el1')
    val = mval.validar((400, 200), {}, [bl], [bl['caixa']], [1.0], {'el1': bl}, esp)
    assert next(v for v in val if v['nome'] == 'regra_por_funcao')['situacao'] == 'reprova'


def test_101_margem_da_mestre_e_media():
    laudo, funcoes = ablo.cena()
    d = ablo.derivar(laudo, ablo.briefing(funcoes, regras_bloco={1: 'cover'}))
    forcas = {x['forca'] for x in d['restricoes'] if x['nome'].startswith('margem_da_mestre')}
    assert forcas == {'media'}
    assert {x['forca'] for x in d['restricoes'] if x['nome'].startswith('margem_minima')} == {'obrigatoria'}
