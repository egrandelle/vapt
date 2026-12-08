# -*- coding: utf-8 -*-
"""A sangria do grupo: o elemento inteiro fora da peca, o grupo que passa 1 px da borda e a arte tirada do lado que
so a versao sangrava."""
import pytest

from apoio import derivacao as ap
from apoio import kv_b as akvb
from apoio import leitura as alei
from apoio import sangria as asan
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.tela import edicao as ed


def _falhas_do_membro(edicoes, fid):
    """O layout do membro fid da familia do D4 (test_tela_sangria) com as edicoes, como a previa e a derivacao."""
    b = asan.briefing([])
    ctx = nd.contexto(asan.laudo(), b)
    antes = nd.derivar_em_memoria(ctx, specs={})['formatos']
    return akvb.layout(ctx, antes, fid, edicoes)


# a arte da faixa (_arte_em_banda): na versao da galeria, a foto sangra a esquerda; no KV, a borda esquerda dela e
# inteira (o asset nao acaba ali)
FOTO = 60
CAIXAS_FOTO = {10: [20, 30, 104, 62], 20: [20, 82, 114, 98], 30: [22, 120, 72, 140], FOTO: [200, 0, 400, 200]}
TIPOS_FOTO = {10: 'texto', 20: 'texto', 30: 'smart_embutido', FOTO: 'pixel'}
FUN_FOTO = {1: 'fundo', 10: 'titulo', 20: 'texto_de_apoio', 30: 'logo_principal', FOTO: 'imagem'}


@pytest.mark.parametrize('edicoes, ids', [
    ([{'elemento': asan.PRODUTOS[-1], 'acao': 'mover', 'dx': 0.6, 'dy': 0.0}], [asan.PRODUTOS[-1]]),
    ([{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'mover', 'dx': 0.0, 'dy': 0.8}], asan.GRUPO),
], ids=['lata', 'packshot'])
def test_elemento_inteiro_fora_da_peca_pede_ajuste(edicoes, ids):
    depois = asan.derivar(edicoes)
    for fid, w, h in asan.HORIZONTAIS:
        d = depois[fid]
        por_id = {e['id']: e for e in d['elementos']}
        for k in ids:
            assert not por_id[k].get('sangria_do_da'), (fid, k, por_id[k].get('sangria_do_da'))
        # a falha diz o que aconteceu. 0.9.6 (aprovacao soberana): na familia confirmada, o formato fica derivado, e o
        # elemento fora da peca vai ao aviso aceito pelo DA (antes: a validacao do enquadramento devolvia o formato)
        assert d['situacao'] == 'derivado', (fid, d['situacao'], [r['codigo'] for r in d['registros']])
        aviso = next(r for r in d['registros'] if r['codigo'] == 'aprovado_pelo_da_com_aviso')
        assert 'fora_do_quadro' in {f['codigo'] for f in aviso['medidas']['falhas']}, aviso
        lay = _falhas_do_membro(edicoes, fid)
        fora = [f for f in lay['falhas'] if f['codigo'] == 'fora_do_quadro']
        assert sorted(k for f in fora for k in f['elementos']) == sorted(ids), lay['falhas']
        assert all('Apagar' in f['texto'] for f in fora), fora
        # a caixa fica onde o DA a pos: a previa mostra o que ele fez
        esperado = ed.aplicar(alei.caixas(nd.derivar_em_memoria(nd.contexto(asan.laudo(), asan.briefing([])),
                                                                specs={})['formatos'][fid]), edicoes, w, h)[0]
        for k in ids:
            assert lay['caixas'][k] == pytest.approx(esperado[k], abs=akvb.TOL), (fid, k)


def test_grupo_que_passa_um_px_da_borda_fica_inteiro():
    eds = [{'elemento': asan.GRUPO[0], 'elementos': asan.GRUPO, 'acao': 'escalar', 'fator': 1.9, 'fx': 0.5, 'fy': 1.0}]
    antes = asan.derivar([])
    depois = asan.derivar(eds)
    for fid, w, h in asan.HORIZONTAIS:
        cx = alei.caixas(depois[fid])
        if fid == asan.REF:
            esperado = ed.aplicar(alei.caixas(antes[fid]), eds, w, h)[0]
            for k in asan.GRUPO:
                assert cx[k] == pytest.approx(esperado[k], abs=akvb.TOL), (fid, k, cx[k], esperado[k])
        else:
            # decisao 199: o outro arquivo copia o arquivo de edicao, com os produtos juntos na escala s; o circulo,
            # que sangrava na base, cresce em volta do centro dele so o necessario para continuar sangrando
            asan.junto_como_no_arquivo_de_edicao(depois[asan.REF], depois[fid], asan.PRODUTOS)
            assert cx[asan.C][3] >= h - akvb.TOL, (fid, cx[asan.C])
        assert len({round(cx[k][3], 1) for k in asan.PRODUTOS}) == 1, (fid, [cx[k] for k in asan.PRODUTOS])


def test_arte_da_faixa_tirada_do_lado_que_so_a_versao_sangrava_nao_e_corte():
    camadas = [ap.camada(1, 'pixel', [0, 0, 400, 200])]
    camadas += [ap.camada(k, TIPOS_FOTO[k], c, corpo={10: 28, 20: 12}.get(k)) for k, c in sorted(CAIXAS_FOTO.items())]
    laudo = ap.laudo(400, 200, camadas)
    b = ap.briefing(funcoes=FUN_FOTO, formatos=[ap.formato('v1', 300, 600)])
    ctx = nd.contexto(laudo, b)
    kv = nd.mestre_do_kv(ctx)
    foto = 'el%d' % FOTO
    assert next(e for e in kv['elementos'] if e['id'] == foto)['sangra']['esq'] is False
    f = ctx['briefing']['formatos'][0]
    por = proposta.galeria_da_familia(ctx, kv, [f], specs={}, arquivo_specs=None, params=None)
    # a versao em que a foto vai para a faixa e sangra a esquerda so nela
    versao = next(v for _n, v in por['v1'] if next(e for e in v['elementos'] if e['id'] == foto)
                  ['transformacao']['sangra']['esq'])
    sem = akvb.layout(ctx, {'v1': {'situacao': 'devolvido'}}, 'v1', [], versao['elementos'])
    com = akvb.layout(ctx, {'v1': {'situacao': 'devolvido'}}, 'v1', [{'elemento': foto, 'acao': 'mover', 'dx': 0.05,
                                                                  'dy': 0.0}], versao['elementos'])
    assert not [x for x in com['falhas'] if x['codigo'] == 'corte_a_mostra'], com['falhas']
    assert com['reprovadas'] == sem['reprovadas'], (sem['reprovadas'], com['reprovadas'])
    # a foto fica onde o DA a pos
    assert com['caixas'][foto][0] == pytest.approx(15.0, abs=akvb.TOL), com['caixas'][foto]
