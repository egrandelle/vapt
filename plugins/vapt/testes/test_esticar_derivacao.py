# -*- coding: utf-8 -*-
"""Item 7, decisao 222: achatar e esticar um elemento (frente B: a derivacao, a proposta, a familia, a copia entre
familias e a validacao), escrito antes do resto.

Criterios de pronto cobertos aqui (secao 7.2 da spec do item 7, itens 1 a 9 e 13 a 15; o render fica em
test_esticar_render.py):
  - a escala da galeria (_escalas, _escalas_xy) sem esticados e a de antes, tal qual; com eles, o menor eixo e o par;
  - a derivacao da familia confirmada grava sx e sy so nos esticados, com s = escala = min(sx, sy), e os outros
    arquivos da familia seguem com a mesma razao; derivar de novo da o mesmo JSON;
  - o piso da 133 mede o menor eixo e diz qual; vira decisao do DA com a frase do eixo; a 135 usa a escala do eixo;
  - a validacao do motor vai por eixo (a borda do asset, os membros do bloco, a folga de resolucao pelo maior eixo);
  - o esticar e a caixa copiada esticada de elemento que nao pode esticar saem da familia (o briefing forjado e a
    funcao trocada no passo 2);
  - o modelo da familia leva a caixa do asset por eixo (a tinta, o papel e a relacao no arquivo copiado);
  - os pisos da escada (_pisos) medem o menor eixo; a copia entre familias leva o esticado;
  - sem esticar, cada funcao que muda da a mesma conta de antes, float por float (copias das funcoes antigas);
  - a chamada: a producao passa fundo, esticados e eixos sempre, vazios quando nao ha nada.
Tudo sintetico: os laudos montados a mao de test_tela_grupo e de test_galeria_generalidade."""
import copy
import inspect
import json
import random
import sys

import pytest

from apoio import derivacao as ap
from apoio import leitura as alei
from apoio import copia_familias as acop
from apoio import galeria as agal
from apoio import grupo as agru
from apoio import material as amat
from vapt import contratos, limites
from vapt.briefing import modelo as mb
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.derivacao import validacao as mv
from vapt.tela import edicao as ed

KW = {'specs': {}, 'arquivo_specs': None, 'params': None}
CASOS = 300  # numero-neutro: casos aleatorios das provas de igualdade exata
SEMENTE = 222  # numero-neutro: a semente fixa das provas (o numero da decisao)
FUNDO, LOGO = 'el1', 'el30'
CIRCULO, GARRAFA, COPO = 'el%d' % amat.CIRCULO, 'el%d' % amat.GARRAFA, 'el%d' % amat.COPO
FIDS = [i for i, _w, _h in agru.HORIZONTAIS]
SANGRA_NADA = {'esq': False, 'topo': False, 'dir': False, 'base': False}
SANGRA_TUDO = {'esq': True, 'topo': True, 'dir': True, 'base': True}


def _tr(d, eid):
    return next(e for e in d['elementos'] if e['id'] == eid)['transformacao']


def _el(d, eid):
    return next(e for e in d['elementos'] if e['id'] == eid)


def _sem_gerado(d):
    return json.dumps({k: v for k, v in d.items() if k != 'gerado_em'}, sort_keys=True)


# ------------------------------------------------------------------ o KV do packshot de test_tela_grupo, em memoria
def _derivar(edicoes, funcoes=None, regras=None):
    """A derivacao em memoria da familia confirmada do packshot, com as funcoes trocadas quando funcoes vem e as
    regras de escala a mais quando regras vem ({funcao: regra})."""
    if funcoes is None and regras is None:
        return agru.derivar(edicoes)
    b = agru.briefing(edicoes)
    fun = {**agru.FUN, **(funcoes or {})}
    b['funcoes'] = [{'layer_id': k, 'funcao': ap.decisao(v), 'observacao': None} for k, v in sorted(fun.items())]
    b['regras_escala'] += [{'funcao': f, 'regra': ap.decisao(r)} for f, r in sorted((regras or {}).items())]
    contratos.validar(b, mb.ESQUEMA)
    return nd.derivar_em_memoria(nd.contexto(agru.laudo(), b), specs={})['formatos']


def _kv_packshot(silhuetas=None):
    """(ctx, kv, derivados) do packshot sem familia confirmada: a partida da previa (layout_da_familia)."""
    b = ap.briefing(funcoes=agru.FUN, formatos=[ap.formato(i, w, h) for i, w, h in agru.HORIZONTAIS])
    ctx = nd.contexto(agru.laudo(), b, silhuetas=silhuetas)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], r['formatos']


def _familia(j, edicoes):
    ctx, kv, derivados = j
    return proposta.layout_da_familia(ctx, kv, {'familia': 'horizontal-1', 'formatos': FIDS, 'versao': None,
                                                'edicoes': list(edicoes)}, derivados=derivados, versoes={}, **KW)


# ------------------------------------------------------------------ 1. _escalas e _escalas_xy
def _escalas_antiga(kv, caixas):
    saida = {}
    for e in kv['elementos']:
        c, m = caixas[e['id']], e['caixa']
        if m[2] > m[0]:
            saida[e['id']] = (c[2] - c[0]) / (m[2] - m[0])
        else:
            saida[e['id']] = (c[3] - c[1]) / (m[3] - m[1]) if m[3] > m[1] else 1.0
    return saida


def _caixa_aleatoria(sorte, zero=False):
    x, y = sorte.uniform(-500, 500), sorte.uniform(-500, 500)
    w = 0.0 if zero and sorte.random() < 0.2 else sorte.uniform(0.01, 900)
    h = 0.0 if zero and sorte.random() < 0.2 else sorte.uniform(0.01, 900)
    return [x, y, x + w, y + h]


def test_escalas_sem_esticados_sao_as_de_antes_e_com_eles_o_menor_eixo():
    sorte = random.Random(SEMENTE)
    for _i in range(CASOS):
        els = [{'id': 'el%d' % k, 'caixa': _caixa_aleatoria(sorte, zero=True)} for k in range(6)]
        kv = {'elementos': els}
        caixas = {e['id']: _caixa_aleatoria(sorte) for e in els}
        velho = _escalas_antiga(kv, caixas)
        assert mg._escalas(kv, caixas) == velho
        assert mg._escalas(kv, caixas, ()) == velho
        assert mg._escalas_xy(kv, caixas) == {k: (v, v) for k, v in velho.items()}
        est = ['el1', 'el4']
        novo, xy = mg._escalas(kv, caixas, est), mg._escalas_xy(kv, caixas, est)
        for e in els:
            k = e['id']
            if k in est:
                assert xy[k] == mg._eixos(caixas[k], e['caixa']) and novo[k] == min(xy[k])
            else:
                assert novo[k] == velho[k] and xy[k] == (velho[k], velho[k])
    # o lado zero usa o outro eixo, e sem os dois vale (1, 1)
    assert mg._eixos([0, 0, 30, 10], [0, 0, 10, 0]) == (3.0, 3.0)
    assert mg._eixos([0, 0, 30, 10], [0, 0, 0, 5]) == (2.0, 2.0)
    assert mg._eixos([0, 0, 30, 10], [0, 0, 0, 0]) == (1.0, 1.0)
    assert mg._eixos([0, 0, 30, 10], [0, 0, 10, 20]) == (3.0, 0.5)


# ------------------------------------------------------------------ 2. a derivacao da familia confirmada
def test_derivacao_grava_sx_e_sy_so_nos_esticados():
    eds = [alei.esticar(CIRCULO, 1.5, 1, fx=0, fy=0.5), alei.esticar(GARRAFA, 1, 0.8, fx=0.5, fy=1)]
    um = _derivar(eds)
    dois = _derivar(copy.deepcopy(eds))
    sem = _derivar([])
    razoes = {}
    for fid in FIDS:
        d = um[fid]
        assert d['situacao'] == 'derivado', (fid, d.get('devolucao'))
        for e in d['elementos']:
            tr = e['transformacao']
            if e['id'] in (CIRCULO, GARRAFA):
                assert tr['s'] == min(tr['sx'], tr['sy']) and e['escala'] == tr['s']
                razoes.setdefault(e['id'], []).append(tr['sx'] / tr['sy'])
            else:
                assert 'sx' not in tr and 'sy' not in tr, (fid, e['id'])
        # duas derivacoes do mesmo briefing dao o mesmo arquivo
        assert _sem_gerado(d) == _sem_gerado(dois[fid])
        # os elementos que o DA nao esticou continuam com a transformacao sem campo novo
        assert set(_tr(sem[fid], FUNDO)) == set(_tr(d, FUNDO))
    assert razoes[CIRCULO][-1] == pytest.approx(1.5, abs=1e-4)
    assert razoes[GARRAFA][-1] == pytest.approx(1 / 0.8, abs=1e-4)
    for k, rs in razoes.items():
        assert max(rs) - min(rs) <= 1e-4, (k, rs)


# ------------------------------------------------------------------ 3. o piso da 133 pelo menor eixo
@pytest.mark.parametrize('kx, ky, eixo', [(1, 0.3, 'altura'), (0.3, 1, 'largura')])
def test_piso_mede_o_menor_eixo_e_diz_qual(kx, ky, eixo):
    j = _kv_packshot()
    lays = _familia(j, [alei.esticar(GARRAFA, kx, ky, fx=0.5, fy=1)])
    lay = lays['h3']
    assert lay['esticados'] == [GARRAFA]
    # na previa (o mexido pelo DA): decisao dele, com a frase do eixo, sem falha e sem travar
    assert not [f for f in lay['falhas'] if f['codigo'] == 'abaixo_do_piso_da_regra']
    dec = [f for f in lay['decisoes_do_da'] if f['codigo'] == 'abaixo_do_piso_da_regra']
    assert [f['elementos'] for f in dec] == [[GARRAFA]]
    assert dec[0]['medidas']['eixo'] == eixo
    assert dec[0]['texto'].endswith('da escala prevista na %s. O mínimo é 50%%.' % eixo), dec[0]['texto']
    # na conferencia: a falha com o eixo e a frase dele
    falhas, _av, _rep = mg.conferir_edicao(lay['cf'], lay['caixas_visiveis'], lay['sangra'], lay['apagados'],
                                           geometria=lay['caixas'], esticados=lay['esticados'])
    f = next(f for f in falhas if f['codigo'] == 'abaixo_do_piso_da_regra')
    assert f['medidas']['eixo'] == eixo and 'na %s, abaixo do mínimo de 50%%' % eixo in f['texto']
    # sem esticados, a conferencia de antes: sem eixo
    falhas, _av, _rep = mg.conferir_edicao(lay['cf'], lay['caixas_visiveis'], lay['sangra'], lay['apagados'],
                                           geometria=lay['caixas'])
    assert all('eixo' not in (f.get('medidas') or {}) for f in falhas)


# ------------------------------------------------------------------ 4. a distancia da 135 por eixo
def _kv_dois():
    """Tres sujeitos no KV 400 x 200: A, B embaixo de A (20 px) e C ao lado de A (50 px)."""
    cams = [ap.camada(1, 'pixel', [0, 0, 400, 200]), ap.camada(2, 'pixel', [100, 40, 200, 80]),
            ap.camada(3, 'pixel', [100, 100, 200, 140]), ap.camada(4, 'pixel', [250, 40, 350, 80])]
    b = ap.briefing(funcoes={1: 'fundo', 2: 'sujeito', 3: 'sujeito', 4: 'sujeito'},
                    formatos=[ap.formato('h1', 800, 400)])
    ctx = nd.contexto(ap.laudo(400, 200, cams), b)
    r = nd.derivar_em_memoria(ctx, specs={})
    f = b['formatos'][0]
    cf = mg.contexto_do_formato(ctx, proposta.mestre_do_membro(ctx, r['kv'], f, r['formatos']['h1']), f, specs={})
    return cf


def _distancia(falhas, par):
    return next(f for f in falhas if f['codigo'] == 'distancia_menor_que_na_mestre' and
                sorted(f['elementos']) == sorted(par))


def test_distancia_da_135_usa_a_escala_do_eixo():
    cf = _kv_dois()
    piso_d = limites.valor('derivacao.distancia_entre_linhas_min')
    m = {e['id']: e['caixa'] for e in cf['kv']['elementos']}
    k = cf['W'] / 400.0
    caixas = {i: [v * k for v in c] for i, c in m.items()}
    # B esticado na largura (x 2, em volta do meio) e A logo acima dele: o minimo da altura usa os sy (a altura de B
    # nao mudou), nunca a escala pela largura
    caixas['el3'] = [caixas['el3'][0] - 100 * k / 2, caixas['el3'][1], caixas['el3'][2] + 100 * k / 2, caixas['el3'][3]]
    h = caixas['el2'][3] - caixas['el2'][1]
    caixas['el2'] = [caixas['el2'][0], caixas['el3'][1] - 1 - h, caixas['el2'][2], caixas['el3'][1] - 1]
    gap = m['el3'][1] - m['el2'][3]
    com = _distancia(mg.conferir_edicao(cf, caixas, {}, esticados=['el3'])[0], ['el2', 'el3'])
    assert com['medidas']['minimo_px'] == round(piso_d * gap * (k + k) / 2.0, 1)
    sem = _distancia(mg.conferir_edicao(cf, caixas, {})[0], ['el2', 'el3'])
    assert sem['medidas']['minimo_px'] == round(piso_d * gap * (k + 2 * k) / 2.0, 1)
    # C esticado na altura e A logo ao lado: o minimo da largura nao muda (o sx de C e a escala de antes)
    caixas = {i: [v * k for v in c] for i, c in m.items()}
    caixas['el4'] = [caixas['el4'][0], caixas['el4'][1] - 40 * k / 2, caixas['el4'][2], caixas['el4'][3] + 40 * k / 2]
    w = caixas['el2'][2] - caixas['el2'][0]
    caixas['el2'] = [caixas['el4'][0] - 1 - w, caixas['el2'][1], caixas['el4'][0] - 1, caixas['el2'][3]]
    gap = m['el4'][0] - m['el2'][2]
    com = _distancia(mg.conferir_edicao(cf, caixas, {}, esticados=['el4'])[0], ['el2', 'el4'])
    sem = _distancia(mg.conferir_edicao(cf, caixas, {})[0], ['el2', 'el4'])
    assert com['medidas']['minimo_px'] == sem['medidas']['minimo_px'] == round(piso_d * gap * (k + k) / 2.0, 1)


# ------------------------------------------------------------------ 5. a validacao do motor por eixo
def _validacao(item, nome):
    return next(v for v in item if v['nome'] == nome)


def _el_validar(**extra):
    e = {'id': 'el9', 'sangra': dict(SANGRA_NADA), 'caixa': [300.0, 50.0, 400.0, 150.0], 'classe': 'base',
         'funcao': 'imagem', 'regra': None}
    e.update(extra)
    return e


def test_validacao_borda_do_asset_por_eixo():
    # o asset passa da borda direita do KV em 50 px; achatado na altura (sx 2, sy 0,1), o elemento fica 10 px para
    # dentro da borda do formato: a borda do asset vai pelo sx e continua passando; pelo menor eixo, nao passaria
    e = _el_validar(sangra=dict(SANGRA_NADA, dir=True), caixa_asset=[300.0, 50.0, 450.0, 150.0])
    c = [590.0, 195.0, 790.0, 205.0]
    kv = {'el9': {'caixa': e['caixa']}}
    com = mv.validar((800, 400), {}, [e], [c], [0.1], kv, {}, eixos={'el9': (2.0, 0.1)})
    sem = mv.validar((800, 400), {}, [e], [c], [0.1], kv, {})
    assert _validacao(com, 'enquadramento')['situacao'] == 'ok'
    assert _validacao(sem, 'enquadramento')['situacao'] == 'reprova'


def test_validacao_folga_de_resolucao_pelo_maior_eixo():
    e = _el_validar(folga_resolucao=1.0)
    kv = {'el9': {'caixa': e['caixa']}}
    c = [100.0, 100.0, 250.0, 200.0]
    com = mv.validar((800, 400), {}, [e], [c], [1.0], kv, {}, eixos={'el9': (1.5, 1.0)})
    folga = _validacao(com, 'folga_de_resolucao')
    assert folga['situacao'] == 'avisa' and folga['medidas']['ampliacao'] == 1.5
    sem = mv.validar((800, 400), {}, [e], [c], [1.0], kv, {})
    assert not [v for v in sem if v['nome'] == 'folga_de_resolucao']


def test_validacao_membros_do_bloco_por_eixo():
    e = _el_validar(caixa=[0.0, 0.0, 100.0, 100.0], caixa_kv=[0.0, 0.0, 100.0, 100.0],
                    membros_caixas=[{'raiz': 7, 'classe': 'base', 'caixa': [0.0, 80.0, 100.0, 100.0]}])
    c = [0.0, 0.0, 200.0, 50.0]
    assert mv.membros_no_formato(e, c, por_eixo=True) == [(7, 'base', [0.0, 40.0, 200.0, 50.0])]
    assert mv.membros_no_formato(e, c) == [(7, 'base', [0.0, 160.0, 200.0, 200.0])]
    kv = {'el9': {'caixa': e['caixa']}}
    com = mv.validar((200, 100), {}, [e], [c], [0.5], kv, {}, eixos={'el9': (2.0, 0.5)})
    sem = mv.validar((200, 100), {}, [e], [c], [0.5], kv, {})
    assert _validacao(com, 'membro_dentro_do_canvas')['situacao'] == 'ok'
    assert _validacao(sem, 'membro_dentro_do_canvas')['situacao'] == 'reprova'


# ------------------------------------------------------------------ 6 e 14. o filtro da familia
def test_briefing_forjado_com_esticar_no_logo_da_os_mesmos_elementos():
    sem = _derivar([])
    com = _derivar([alei.esticar(LOGO, 1.5, 1, fx=0, fy=0.5)])
    for fid in FIDS:
        assert com[fid]['elementos'] == sem[fid]['elementos'], fid


def test_briefing_forjado_com_esticar_no_icone_da_os_mesmos_elementos():
    # o icone de CTA so muda de tamanho por igual, como a marca: o esticar forjado nele sai da familia. O briefing
    # de apoio nao tem regra de escala para o icone; sem ela, a derivacao devolve o formato
    funcoes, regras = {amat.CIRCULO: 'icone_de_cta'}, {'icone_de_cta': 'raiz_area'}
    sem = _derivar([], funcoes, regras)
    com = _derivar([alei.esticar(CIRCULO, 1.5, 1, fx=0, fy=0.5)], funcoes, regras)
    for fid in FIDS:
        assert sem[fid]['situacao'] == 'derivado' and _el(sem[fid], CIRCULO), fid
        assert com[fid]['elementos'] == sem[fid]['elementos'], fid


def test_imagem_esticada_que_vira_logo_perde_o_esticar():
    eds = [alei.esticar(CIRCULO, 1.5, 1, fx=0, fy=0.5)]
    funcoes = {amat.CIRCULO: 'logo_principal'}
    com, sem = _derivar(eds, funcoes), _derivar([], funcoes)
    for fid in FIDS:
        assert 'sx' not in _tr(com[fid], CIRCULO) and 'sy' not in _tr(com[fid], CIRCULO)
        assert com[fid]['elementos'] == sem[fid]['elementos'], fid
    # como grafismo, o mesmo esticar vale
    assert 'sx' in _tr(_derivar(eds)['h3'], CIRCULO)


def _caixa_copiada_esticada(d):
    """A caixa copiada (215) com esticado do circulo no h3, esticada 1,5 na largura sobre a caixa da derivacao d."""
    c = [float(v) for v in _el(d, CIRCULO)['caixa']]
    c = [c[0], c[1], c[0] + 1.5 * (c[2] - c[0]), c[3]]
    W, H = 880.0, 400.0
    return {'elemento': CIRCULO, 'acao': 'caixa', 'arquivo': 'h3', 'medida': [W, H],
            'caixa': [c[0] / W, c[1] / H, c[2] / W, c[3] / H], 'doc': list(amat.CAIXAS_KV[amat.CIRCULO]),
            'sangra': dict(SANGRA_NADA), 'esticado': True}


@pytest.mark.parametrize('funcao', ['logo_principal', 'titulo'])
def test_caixa_copiada_esticada_de_quem_nao_estica_volta_a_caixa_da_versao(funcao):
    funcoes = {amat.CIRCULO: funcao}
    sem = _derivar([], funcoes)
    cop = _caixa_copiada_esticada(sem['h3'])
    com = _derivar([cop], funcoes)
    for fid in FIDS:
        tr = _tr(com[fid], CIRCULO)
        # sem sx e sy: o render nunca cai em texto_esticado nem em caixa_fora_da_escala
        assert 'sx' not in tr and 'sy' not in tr
        assert com[fid]['elementos'] == sem[fid]['elementos'], fid
    # o grafismo leva a caixa copiada esticada, por eixo
    graf = _derivar([cop])
    assert _el(graf['h3'], CIRCULO)['caixa'] != _el(sem['h3'], CIRCULO)['caixa']
    tr = _tr(graf['h3'], CIRCULO)
    assert tr['sx'] == pytest.approx(1.5 * tr['sy'], abs=1e-4)


def test_filtro_sem_nada_a_tirar_devolve_a_mesma_lista():
    j = _kv_packshot()
    eds = [{'elemento': GARRAFA, 'acao': 'mover', 'dx': 0.01, 'dy': 0}, alei.esticar(CIRCULO, 1.2, 1)]
    assert proposta.sem_esticar_recusado(j[1], eds) is eds
    tirado = proposta.sem_esticar_recusado(j[1], eds + [alei.esticar(LOGO, 1.2, 1)])
    assert tirado == eds


# ------------------------------------------------------------------ 7. o modelo da familia com a base esticada
def _grade_disco(n=24):
    """A grade de um disco inscrito na caixa do asset (n x n celulas)."""
    meio = (n - 1) / 2.0
    celulas = [''.join('1' if (i - meio) ** 2 + (j - meio) ** 2 <= (n / 2.0) ** 2 else '0' for i in range(n))
               for j in range(n)]
    return {'colunas': n, 'linhas': n, 'celulas': celulas}


def _grade_cheia(n=8):
    return {'colunas': n, 'linhas': n, 'celulas': ['1' * n] * n}


def _silhuetas():
    return {amat.CIRCULO: {'caixa_asset': [float(v) for v in amat.CAIXAS_KV[amat.CIRCULO]], 'grade': _grade_disco()},
            1: {'caixa_asset': [0.0, 0.0, 400.0, 200.0], 'grade': _grade_cheia()}}


def _caixa_asset_proporcional(lay, cf, eid, a):
    """A conta de antes da 0.20.0 (s nos dois eixos), copiada aqui: a prova de que o teste guarda a mudanca."""
    tr = next(x for x in lay['elementos'] if x['id'] == eid)['transformacao']
    kvm = cf['kv']
    canvas = [float(v) for v in (kvm.get('canvas_doc') or [0.0, 0.0, kvm['largura'], kvm['altura']])]
    s, o, d = float(tr['s']), tr['origem_doc'], tr['destino']
    return [s * (a[0] + canvas[0] - o[0]) + d[0], s * (a[1] + canvas[1] - o[1]) + d[1],
            s * (a[2] + canvas[0] - o[0]) + d[0], s * (a[3] + canvas[1] - o[1]) + d[1]]


def _caixa_da_tinta(tinta):
    pts = [p for pol in tinta['poligonos'] for p in pol] + \
        [p for c in tinta['caixas'] for p in ((c[0], c[1]), (c[2], c[3]))]
    return [min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)]


def test_modelo_leva_a_caixa_do_asset_por_eixo():
    from vapt.derivacao import familia as F
    j = _kv_packshot(_silhuetas())
    # o circulo esticado 1,5 na largura passa da borda direita do h3 (sangria do DA): base que nao cobre o canvas; o
    # fundo esticado 1,2 na altura continua cobrindo o canvas
    eds = [alei.esticar(CIRCULO, 1.5, 1, fx=0, fy=0.5), alei.esticar(FUNDO, 1, 1.2)]
    lays = _familia(j, eds)
    lay = lays['h3']
    cf = lay['cf']
    W, H = cf['W'], cf['H']
    assert sorted(lay['esticados']) == sorted([CIRCULO, FUNDO])
    modelo = proposta._modelo(j[0], cf, lay, lay['edicoes_efetivas'], 'h3')
    els = modelo['elementos']
    assert els[FUNDO]['papel'] == 'fundo'
    assert els[CIRCULO]['papel'] == 'base'
    # a caixa do asset por eixo: a do circulo e a caixa dele no h3 (o asset do disco e a caixa da camada)
    caixa = lay['caixas'][CIRCULO]
    assert els[CIRCULO]['caixa_asset'] == pytest.approx(caixa, abs=0.5)
    # a tinta da base no modelo bate com a caixa esticada (cortada no recorte, a caixa que o DA ve)
    tinta, _borda, sem = F._tinta(els[CIRCULO]['caixa_asset'], {'grade': _grade_disco()}, W, H,
                                  els[CIRCULO].get('recorte'))
    assert not sem
    rec = els[CIRCULO].get('recorte') or caixa
    alvo = [max(caixa[0], rec[0]), max(caixa[1], rec[1]), min(caixa[2], rec[2]), min(caixa[3], rec[3])]
    assert _caixa_da_tinta(tinta) == pytest.approx(alvo, abs=1.0)
    # a conta proporcional de antes (o s, o menor eixo, nos dois) da outra tinta: o teste guarda a mudanca
    from vapt.derivacao import silhueta as S
    a = S.partes_do_elemento(j[0], next(e for e in cf['kv']['elementos'] if e['id'] == CIRCULO),
                             [0.0, 0.0, 400.0, 200.0])[0][0]
    velha = _caixa_asset_proporcional(lay, cf, CIRCULO, a)
    tinta_velha, _b, _s = F._tinta(velha, {'grade': _grade_disco()}, W, H, els[CIRCULO].get('recorte'))
    assert _caixa_da_tinta(tinta_velha) != pytest.approx(alvo, abs=1.0)
    # nos outros arquivos, a garrafa e o copo sobre o circulo esticado nao ganham relacao quebrada falsa
    for fid in FIDS:
        if fid != 'h3':
            assert lays[fid] is not None and 'erro' not in lays[fid], (fid, lays[fid])
            assert not [f for f in lays[fid]['falhas'] if f['codigo'] == 'relacao_quebrada'], \
                (fid, lays[fid]['falhas'])
            assert lays[fid]['esticados'] == lay['esticados']


# ------------------------------------------------------------------ 8. os pisos da escada
def _pisos_antiga(cf, col, fundo=()):
    from vapt.derivacao import solver as mod_solver
    piso = float(limites.valor('derivacao.escala_conteudo_min_da_regra'))
    saida = {}
    for e in cf['kv']['elementos']:
        k, r = e['id'], cf['regras'].get(e['id'])
        if k not in col['caixas'] or not r or not mod_solver.conteudo_da_derivacao(e) or k in fundo:
            continue
        g, m = col['geometrias'].get(k) or col['caixas'][k], e['caixa']
        if m[2] > m[0]:
            esc = (g[2] - g[0]) / (m[2] - m[0])
        else:
            esc = (g[3] - g[1]) / (m[3] - m[1]) if m[3] > m[1] else 1.0
        if esc > 0:
            saida[k] = piso * r / esc
    return saida


def _cf_col(sorte):
    els, caixas, geos, regras = [], {}, {}, {}
    for k in range(5):
        eid = 'el%d' % k
        els.append({'id': eid, 'caixa': _caixa_aleatoria(sorte, zero=True), 'classe': 'base',
                    'funcao': sorte.choice(['sujeito', 'imagem', 'sujeito'])})
        caixas[eid] = _caixa_aleatoria(sorte)
        if sorte.random() < 0.3:
            geos[eid] = _caixa_aleatoria(sorte)
        regras[eid] = sorte.choice([None, sorte.uniform(0.1, 3)])
    return {'kv': {'elementos': els}, 'regras': regras}, {'caixas': caixas, 'geometrias': geos}


def test_pisos_sem_esticados_sao_os_de_antes_e_com_eles_o_menor_eixo():
    piso = float(limites.valor('derivacao.escala_conteudo_min_da_regra'))
    sorte = random.Random(SEMENTE)
    for _i in range(CASOS):
        cf, col = _cf_col(sorte)
        assert proposta._pisos(cf, col) == _pisos_antiga(cf, col)
        assert proposta._pisos(cf, col, ('el2',)) == _pisos_antiga(cf, col, ('el2',))
        est = proposta._pisos(cf, col, esticados=['el1'])
        e = cf['kv']['elementos'][1]
        g = col['geometrias'].get('el1') or col['caixas']['el1']
        if 'el1' in est:
            assert est['el1'] == piso * cf['regras']['el1'] / min(mg._eixos(g, e['caixa']))
        velho = _pisos_antiga(cf, col)
        assert {k: v for k, v in est.items() if k != 'el1'} == {k: v for k, v in velho.items() if k != 'el1'}


# ------------------------------------------------------------------ 9. a copia entre familias leva o esticado
@pytest.fixture(scope='module')
def kv_em_pe():
    return acop.kv(agal.kv_b(), acop.VERTICAIS)


@pytest.mark.parametrize('de,para', [('v1080x1350', 'v1080x1920'), ('v1080x1920', 'v1080x1350')])
def test_copia_entre_familias_leva_o_esticado(kv_em_pe, de, para):
    eds_o = [alei.esticar('el5', 1.3, 1, fx=0, fy=0.5)]
    lay_o, lay_t, eds, lay_d = acop.copiar(kv_em_pe, de, para, eds_o)
    assert lay_o['esticados'] == ['el5'] and lay_t['esticados'] == ['el5']
    caixas = [e for e in eds if e['acao'] == 'caixa']
    assert [e['elemento'] for e in caixas if e.get('esticado')] == ['el5']
    assert all(e.get('esticado') is None for e in caixas if e['elemento'] != 'el5')
    assert lay_d['esticados'] == ['el5']
    t, d = lay_t['caixas']['el5'], lay_d['caixas']['el5']
    assert (d[2] - d[0]) / (d[3] - d[1]) == pytest.approx((t[2] - t[0]) / (t[3] - t[1]), abs=1e-6)
    assert ed.conferir_copia(lay_t, lay_d) == []
    tr = _tr(lay_d, 'el5')
    assert tr['sx'] == pytest.approx(1.3 * tr['sy'], abs=1e-4) and tr['s'] == min(tr['sx'], tr['sy'])
    assert all('sx' not in e['transformacao'] for e in lay_d['elementos'] if e['id'] != 'el5')


def test_o_lay_nasce_sempre_com_esticados(kv_em_pe, monkeypatch):
    """Os dois caminhos do layout, layout_do_membro (o arquivo de edicao) e _copia (os outros arquivos da familia e a
    copia entre familias), montam o layout por _montar_layout. Sem esticar, o campo e a lista vazia, e a copia nao
    marca nenhuma caixa como esticada."""
    quem, real = [], proposta._montar_layout

    def anota(**campos):
        quem.append(sys._getframe(1).f_code.co_name)
        return real(**campos)
    monkeypatch.setattr(proposta, '_montar_layout', anota)
    lays = _familia(_kv_packshot(), [])
    for fid in FIDS:
        assert type(lays[fid]['esticados']) is list and lays[fid]['esticados'] == [], (fid, lays[fid])
    _o, lay_t, eds, lay_d = acop.copiar(kv_em_pe, 'v1080x1350', 'v1080x1920', acop.EDICOES_O)
    assert lay_t['esticados'] == [] and lay_d['esticados'] == []
    assert not [e for e in eds if 'esticado' in e]
    assert set(quem) == {'layout_do_membro', '_copia'}, quem


# ------------------------------------------------------------------ 13. igualdade exata sem esticados
def _membros_antiga(e, c):
    ckv = e.get('caixa_kv') or e.get('caixa')
    saida = []
    for m in e.get('membros_caixas') or []:
        k = (c[2] - c[0]) / (ckv[2] - ckv[0]) if ckv[2] > ckv[0] else 1.0
        mc = m['caixa']
        saida.append((m['raiz'], m['classe'], [c[0] + k * (mc[0] - ckv[0]), c[1] + k * (mc[1] - ckv[1]),
                                               c[0] + k * (mc[2] - ckv[0]), c[1] + k * (mc[3] - ckv[1])]))
    return saida


def test_membros_no_formato_sem_por_eixo_e_o_de_antes():
    sorte = random.Random(SEMENTE)
    for _i in range(CASOS):
        e = {'caixa': _caixa_aleatoria(sorte, zero=True),
             'membros_caixas': [{'raiz': k, 'classe': 'base', 'caixa': _caixa_aleatoria(sorte)} for k in range(3)]}
        if sorte.random() < 0.5:
            e['caixa_kv'] = _caixa_aleatoria(sorte, zero=True)
        c = _caixa_aleatoria(sorte)
        assert mv.membros_no_formato(e, c) == _membros_antiga(e, c)
        assert mv.membros_no_formato(e, c, por_eixo=False) == _membros_antiga(e, c)


def _enquadramento_antigo(e, c, s, W, H, tol):
    sg = e['sangra']
    cm = e.get('caixa')
    am = e.get('caixa_asset') or cm
    a = list(c) if cm is None else [c[0] + s * (am[0] - cm[0]), c[1] + s * (am[1] - cm[1]),
                                     c[2] + s * (am[2] - cm[2]), c[3] + s * (am[3] - cm[3])]
    fora = []
    for lado, dentro, corte in (('esq', c[0] >= -tol, a[0] <= tol), ('topo', c[1] >= -tol, a[1] <= tol),
                                ('dir', c[2] <= W + tol, a[2] >= W - tol), ('base', c[3] <= H + tol, a[3] >= H - tol)):
        if (not sg[lado] and not dentro) or (sg[lado] and not corte):
            fora.append(lado)
    return fora


def test_enquadramento_da_validacao_sem_eixos_e_o_de_antes():
    sorte = random.Random(SEMENTE)
    tol = limites.valor('derivacao.enquadramento_tolerancia_px')
    W, H = 800.0, 400.0
    for _i in range(CASOS):
        m = _caixa_aleatoria(sorte)
        e = _el_validar(sangra={lado: sorte.random() < 0.5 for lado in SANGRA_NADA}, caixa=m,
                        caixa_asset=[m[0] - sorte.uniform(0, 50), m[1] - sorte.uniform(0, 50),
                                     m[2] + sorte.uniform(0, 50), m[3] + sorte.uniform(0, 50)],
                        folga_resolucao=sorte.uniform(0.5, 3))
        c = [sorte.uniform(-100, 500), sorte.uniform(-100, 300)]
        c += [c[0] + sorte.uniform(1, 600), c[1] + sorte.uniform(1, 300)]
        s = sorte.uniform(0.05, 5)
        kv = {'el9': {'caixa': m}}
        sem = mv.validar((W, H), {}, [e], [c], [s], kv, {})
        assert sem == mv.validar((W, H), {}, [e], [c], [s], kv, {}, eixos={})
        assert _validacao(sem, 'enquadramento')['medidas']['lados'] == _enquadramento_antigo(e, c, s, W, H, tol)
        folga = [v for v in sem if v['nome'] == 'folga_de_resolucao']
        assert bool(folga) is (s > e['folga_resolucao'])
        # o eixo igual ao s, nos dois, da o mesmo resultado
        assert sem == mv.validar((W, H), {}, [e], [c], [s], kv, {}, eixos={'el9': (s, s)})


def _no_formato_antiga(tr, c):
    s = float(tr['s'])
    o, d = tr['origem_doc'], tr['destino']
    return [s * (float(c[0]) - o[0]) + d[0], s * (float(c[1]) - o[1]) + d[1],
            s * (float(c[2]) - o[0]) + d[0], s * (float(c[3]) - o[1]) + d[1]]


def test_no_formato_sem_sx_e_o_de_antes():
    sorte = random.Random(SEMENTE)
    for _i in range(CASOS):
        tr = {'s': sorte.uniform(0.01, 10), 'origem_doc': [sorte.uniform(-500, 500), sorte.uniform(-500, 500)],
              'destino': [sorte.uniform(-500, 500), sorte.uniform(-500, 500)]}
        c = _caixa_aleatoria(sorte)
        assert proposta._no_formato(tr, c) == _no_formato_antiga(tr, c)
    tr = {'s': 1.0, 'sx': 2.0, 'sy': 0.5, 'origem_doc': [10, 20], 'destino': [0, 0]}
    assert proposta._no_formato(tr, [10, 20, 20, 40]) == [0.0, 0.0, 20.0, 10.0]


def test_modelo_sem_sx_e_o_de_antes(monkeypatch):
    """A caixa do asset do modelo (_modelo) sem sx e sy e a conta de antes, float por float: a silhueta e a extracao
    do modelo trocadas por dublês, so para ler a caixa_asset que _modelo monta."""
    from vapt.derivacao import familia as F
    from vapt.derivacao import silhueta as S
    sorte = random.Random(SEMENTE)
    parte = {}
    monkeypatch.setattr(S, 'partes_do_elemento', lambda _ctx, _e, _canvas: [(parte['a'], {'grade': _grade_cheia()})])
    monkeypatch.setattr(F, 'extrair_modelo', lambda _ref, elementos, **_k: elementos)
    for _i in range(CASOS):
        m = _caixa_aleatoria(sorte)
        c = [0.0, sorte.uniform(0, 100), 300.0, sorte.uniform(200, 400)]
        parte['a'] = _caixa_aleatoria(sorte)
        tr = {'s': sorte.uniform(0.01, 10), 'origem_doc': [sorte.uniform(-500, 500), sorte.uniform(-500, 500)],
              'destino': [sorte.uniform(-500, 500), sorte.uniform(-500, 500)], 'sangra': dict(SANGRA_TUDO)}
        kvm = {'elementos': [{'id': 'el9', 'classe': 'base', 'funcao': 'imagem', 'caixa': m, 'ancora': None}],
               'largura': 400.0, 'altura': 300.0}
        if sorte.random() < 0.5:
            kvm['canvas_doc'] = [sorte.uniform(-50, 50), sorte.uniform(-50, 50), 400.0, 300.0]
        cf = {'kv': kvm, 'W': 300.0, 'H': 400.0}
        lay = {'elementos': [{'id': 'el9', 'transformacao': tr}], 'caixas': {'el9': c}, 'quadros': {},
               'figura_de_fundo': None}
        item = proposta._modelo({}, cf, lay, [], 'f')[0]
        assert item['caixa_asset'] == _caixa_asset_proporcional(lay, cf, 'el9', parte['a'])


# ------------------------------------------------------------------ 15. fundo e esticados em toda chamada
def _exige(monkeypatch, chamadas, modulo, nome, nomeados, de=None):
    """Troca modulo.nome por uma que guarda em chamadas[nome] os valores de nomeados que a chamada passou (pelo nome
    ou na posicao), e em chamadas['faltam'] os que ela nao passou. A troca nao levanta: a derivacao da familia segura
    a excecao e deixa o formato como o motor o deixou, e o erro sumiria. de: so olha a chamada que vem desta funcao
    do motor."""
    real = getattr(modulo, nome)
    assinatura = inspect.signature(real)

    def troca(*a, **k):
        if de is None or sys._getframe(1).f_code.co_name == de:
            passados = assinatura.bind(*a, **k).arguments
            faltam = [n for n in nomeados if n not in passados]
            if faltam:
                chamadas.setdefault('faltam', []).append((nome, faltam))
            chamadas.setdefault(nome, []).append({n: passados[n] for n in nomeados if n in passados})
        return real(*a, **k)
    monkeypatch.setattr(modulo, nome, troca)


def test_familia_sem_esticar_passa_fundo_e_esticados_em_toda_chamada(monkeypatch):
    """A producao passa fundo, esticados e eixos em toda chamada, vazios quando nao ha nada: a funcao trocada por um
    teste precisa aceitar os tres. A familia sem esticar chega a cada funcao com eles, e vazios."""
    chamadas = {}
    _exige(monkeypatch, chamadas, mg, 'conferir_edicao', ('fundo', 'esticados'))
    _exige(monkeypatch, chamadas, mg, '_conferir', ('fundo', 'esticados'), de='conferir_edicao')
    _exige(monkeypatch, chamadas, mg, 'elementos_do_layout', ('esticados',))
    _exige(monkeypatch, chamadas, mg, '_elementos', ('esticados',), de='elementos_do_layout')
    _exige(monkeypatch, chamadas, mg, 'validacoes_do_layout', ('fundo', 'esticados'))
    _exige(monkeypatch, chamadas, mg, '_validacoes', ('fundo', 'eixos'))
    _exige(monkeypatch, chamadas, mg, '_avisos_de_elemento', ('eixos',))
    _exige(monkeypatch, chamadas, proposta, '_pisos', ('fundo', 'esticados'))
    _exige(monkeypatch, chamadas, mv, 'validar', ('fundo', 'eixos'), de='_validacoes')
    eds = [{'elemento': agru.GRUPO[0], 'elementos': agru.GRUPO, 'acao': 'escalar', 'fator': 0.8, 'fx': 0.5, 'fy': 1.0}]
    fs = agru.derivar(eds)
    assert all(fs[f]['situacao'] == 'derivado' for f in FIDS)
    # a derivacao segura a excecao e grava erro_na_proposta: sem ele, cada chamada da familia rodou ate o fim
    assert not [r for f in FIDS for r in fs[f]['registros'] if r['codigo'] == 'erro_na_proposta']
    assert 'faltam' not in chamadas, chamadas['faltam']
    assert set(chamadas) == {'conferir_edicao', '_conferir', 'elementos_do_layout', '_elementos',
                             'validacoes_do_layout', '_validacoes', '_avisos_de_elemento', '_pisos', 'validar'}
    for nome, lista in chamadas.items():
        for valores in lista:
            assert not valores.get('esticados') and not valores.get('eixos'), (nome, valores)


def test_galeria_passa_o_fundo_ao_solver_em_toda_versao(monkeypatch):
    """A galeria passa o fundo da versao ao solver tambem quando ele e vazio: o solver trocado por um teste precisa
    aceita-lo."""
    chamadas = {}
    _exige(monkeypatch, chamadas, mg, '_resolver', ('fundo',))
    ctx, kv, fs = agal.kv_a_derivado([('w970x250', 970, 250)])
    assert mg.variantes(ctx, kv, fs['w970x250'])
    assert 'faltam' not in chamadas, chamadas['faltam']
    assert chamadas['_resolver'] and all(c['fundo'] == () for c in chamadas['_resolver'])
