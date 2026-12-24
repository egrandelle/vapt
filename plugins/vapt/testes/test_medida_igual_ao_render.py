# -*- coding: utf-8 -*-
"""Decisao 279: a medida das quebras mede como o render desenha.

A regra do kerning manual e uma so (vapt.texto.regras: kerning_manual, abre_pedaco e deslocamento_do_kerning), lida
pelo render e pela pagina das quebras (fontes.medicao.montar com kerning_manual, ligado so em
derivacao.medida_quebras._na_pagina); a justificacao de cada linha e a do render (derivacao.quebras.
justificacoes_das_linhas, pelas linhas de texto.desenho.linhas_da_camada), em medir como em medir_alinhados.
Criterios:
  - a pagina das quebras corta e desloca cada linha como o render: os mesmos pedacos, o deslocamento do kerning no
    primeiro pedaco do trecho em cada linha (o dx), e so com o AutoKerning desligado;
  - sem o parametro, e no texto sem kerning manual com ele, a pagina e a de sempre, byte a byte (a conferencia de
    fontes e a foto do corpus ficam iguais; a familia sem kerning fica com o mesmo hash);
  - a pagina das quebras liga o parametro, e a conferencia de fontes nao;
  - medir le a tinta de cada linha pela justificacao do paragrafo dela, na mestre e no juntado;
  - no Chromium, nos KVs de alinhamentos misturados e de kerning manual (no meio da linha, e no inicio dela a
    esquerda, ao centro e a direita), a caixa da quebra juntada anda o quanto a tinta do render anda;
  - a confirmacao cai so na familia cujo palco muda, uma vez, no Salvar e seguir (decisoes 258 e 279).
Tudo sintetico."""
import copy
import re
import sys

import pytest

from apoio import blocos as ablo
from apoio import derivacao as ap
from apoio import disparo as adis
from apoio import leitura as alei
from apoio import medida_render as amr
from apoio import texto_editado as atex
from vapt import contratos, humano
from vapt.briefing import salvar as bs
from vapt.derivacao import medida_quebras as mm
from vapt.derivacao import quebras as mq
from vapt.fontes import medicao
from vapt.texto import desenho as rt
from vapt.texto import regras

FACE = {'id': 'fx', 'peso_declarado': 400, 'cmap': [[32, 126]], 'metricas': None}
PARES = {'X': FACE, 'Z': None}
TOL_PX = 1.5  # numero-neutro: px do formato, o antialias da borda do glifo e o arredondamento da camada de pixels
SO_WINDOWS = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


def _run(inicio, texto, fonte='X', **extra):
    r = {'inicio': inicio, 'fim': inicio + len(texto), 'texto': texto, 'tem_tinta': bool(texto.strip()),
         'fonte_ps': fonte, 'corpo_espaco_texto': 20.0, 'tracking': 0, 'autoleading': True, 'cor_hex': '#000000'}
    r.update(extra)
    return r


def _texto(runs, paragrafos=None):
    conteudo = ''.join(r['texto'] for r in runs)
    pars = paragrafos or [{'inicio': 0, 'fim': len(conteudo) + 1, 'justificacao': 'LEFT', 'auto_leading_fator': 1.2}]
    return {'conteudo': conteudo, 'runs': runs, 'paragrafos': pars, 'justificacao': pars[0]['justificacao'],
            'tipo_caixa': 'ponto', 'matriz': [1.0, 0.0, 0.0, 1.0, 0.0, 0.0]}


# os trechos de cada caso: o kerning no inicio, no meio, atravessando a quebra, com o AutoKerning ligado, o 0.0 do
# laudo, o espaco de uma fonte sem face (vai no vizinho, sem o kerning dele) e o corte pelo cdp
CASOS = {
    'inicio': [_run(0, 'AV', kerning=-60, autokerning=False), _run(2, 'AV')],
    'meio': [_run(0, 'AV'), _run(2, 'AV', kerning=-60, autokerning=False), _run(4, 'AV')],
    'atravessa_a_quebra': [_run(0, 'A'), _run(1, 'V\rAV', kerning=80, autokerning=False), _run(5, 'A')],
    'dois_seguidos': [_run(0, 'A'), _run(1, 'V', kerning=-60, autokerning=False),
                      _run(2, 'A', kerning=-60, autokerning=False)],
    'autokerning_ligado': [_run(0, 'AV'), _run(2, 'AV', kerning=-60)],
    'zero_do_laudo': [_run(0, 'Hello', kerning=0.0), _run(5, ' ', fonte='Z', kerning=0.0), _run(6, 'World', kerning=0.0)],
    'vizinho_sem_face': [_run(0, 'Hello', kerning=-20, autokerning=False), _run(5, ' ', fonte='Z'),
                         _run(6, 'World', kerning=-20, autokerning=False)],
    'sem_kerning': [_run(0, 'Hello'), _run(5, ' World')],
}
SEM_KERNING = ('zero_do_laudo', 'sem_kerning')


def _linhas_do_render(t):
    entrada = {'texto': t, 'regiao': [0, 0, 400, 200], 'cores_por_trecho': {str(r['inicio']): 'c0' for r in t['runs']}}
    svg, _spans, _cores = rt.montar_svg(entrada, {'X': FACE}, 'p')
    saida = []
    for linha in re.findall(r'<text [^>]*>(.*?)</text>', svg):
        saida.append([(float(d) if d else 0.0, html_texto) for d, html_texto in
                      re.findall(r'<tspan [^>]*?(?: dx="([^"]*)")?>([^<]*)</tspan>', linha)])
    return saida


def _linhas_da_medida(t, **k):
    pagina, plano = medicao.montar([{'identidade': {'layer_id': 7}, 'texto': copy.deepcopy(t)}], PARES, [FACE], 'pp',
                                   **k)
    escala = plano['camadas'][0]['escala']
    saida = []
    for linha in re.findall(r'<div class="l" id="[^"]*">(.*?)</div>', pagina):
        saida.append([(float(m) / escala if m else 0.0, s) for m, s in
                      re.findall(r'<span [^>]*?style="[^"]*?(?:margin-left:([-0-9.]+)px;)?">([^<]*)</span>', linha)])
    return saida, pagina, plano


@pytest.mark.parametrize('caso', sorted(CASOS))
def test_a_pagina_das_quebras_corta_e_desloca_como_o_render(caso):
    t = _texto(CASOS[caso])
    medida, _p, _plano = _linhas_da_medida(t, kerning_manual=True)
    render = _linhas_do_render(t)
    assert len(medida) == len(render)
    for m, r in zip(medida, render):
        assert [s for _d, s in m] == [s for _d, s in r], (caso, m, r)
        assert [d for d, _s in m] == pytest.approx([d for d, _s in r], abs=1e-3), (caso, m, r)


def test_dois_trechos_seguidos_com_kerning_sao_dois_tspans_no_render():
    # o valor fixo do render, que a comparacao com a pagina nao pega (as duas leem abre_pedaco): o segundo trecho
    # com o mesmo kerning e o mesmo estilo nao se funde com o primeiro, e cada um leva o seu dx (-60 milesimos de
    # 20 px)
    t = _texto(CASOS['dois_seguidos'])
    entrada = {'texto': t, 'regiao': [0, 0, 400, 200], 'cores_por_trecho': {str(r['inicio']): 'c0' for r in t['runs']}}
    svg, _spans, _cores = rt.montar_svg(entrada, {'X': FACE}, 'p')
    tspans = re.findall(r'<tspan [^>]*?(?: dx="([^"]*)")?>([^<]*)</tspan>', svg)
    assert tspans == [('', 'A'), ('-1.20000', 'V'), ('-1.20000', 'A')]


def test_o_corte_pelo_cdp_deixa_a_margem_so_no_primeiro_pedaco():
    # o caractere sem tinta que a face nao cobre fica num span proprio (fora do CDP), dentro do mesmo tspan do render:
    # a margem e uma por linha do trecho, no primeiro pedaco
    face = dict(FACE, cmap=[[65, 90]])  # numero-neutro: so as maiusculas
    t = _texto([_run(0, 'AV\u2009VA', kerning=-60, autokerning=False)])
    pagina, plano = medicao.montar([{'identidade': {'layer_id': 7}, 'texto': t}], {'X': face}, [face], 'pp',
                                   kerning_manual=True)
    spans = re.findall(r'<span [^>]*?style="([^"]*)">([^<]*)</span>', pagina)
    assert [s for _e, s in spans] == ['AV', '\u2009', 'VA']
    assert ['margin-left' in e for e, _s in spans] == [True, False, False]
    assert [s['cdp'] for s in plano['camadas'][0]['spans']] == [True, False, True]


@pytest.mark.parametrize('caso', sorted(CASOS))
def test_sem_o_parametro_a_pagina_e_a_de_sempre(caso):
    t = _texto(CASOS[caso])
    _m, padrao, plano = _linhas_da_medida(t)
    _m, desligado, plano_desligado = _linhas_da_medida(t, kerning_manual=False)
    assert (padrao, plano) == (desligado, plano_desligado) and 'margin-left' not in padrao
    if caso in SEM_KERNING:
        # o texto sem kerning manual: a pagina das quebras e a de sempre, byte a byte (o hash da familia nao muda)
        _m, ligado, plano_ligado = _linhas_da_medida(t, kerning_manual=True)
        assert (ligado, plano_ligado) == (padrao, plano)


def test_o_deslocamento_e_o_do_render_na_escala_da_pagina():
    t = _texto(CASOS['meio'])
    _m, pagina, plano = _linhas_da_medida(t, kerning_manual=True)
    esperado = regras.deslocamento_do_kerning(t['runs'][1], 20.0 * plano['camadas'][0]['escala'])
    assert esperado < 0 and ('margin-left:%.4fpx;' % esperado) in pagina
    assert regras.deslocamento_do_kerning(dict(t['runs'][1], autokerning=True), 20.0) is None
    assert regras.deslocamento_do_kerning(dict(t['runs'][1], kerning=0.0), 20.0) is None


# ------------------------------------------------------------------ a pagina das quebras no Chromium simulado
class _Servidor:
    """O servidor de fontes sem rede: guarda a pagina que a medida mandaria ao Chromium."""
    vistas = []

    def __init__(self, pagina, servidos, **_k):
        _Servidor.vistas.append(pagina)
        self.url_entrada = 'http://127.0.0.1/'

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False


def _sem_chromium(monkeypatch, larguras):
    """medida_quebras com o servidor e o Chromium simulados: cada linha mede larguras[id], com a tinta do inicio ao fim
    do avanco."""
    _Servidor.vistas = []
    monkeypatch.setattr(mm, '_servidos', lambda pasta, estado: ([FACE], {'fx': (b'', 'font/ttf')}, [('fx', 's')]))
    monkeypatch.setattr(mm.casamento, 'casar', lambda ps, faces: (FACE, 'exato', 1))
    monkeypatch.setattr(mm.servidor, 'ServidorFontes', _Servidor)
    monkeypatch.setattr(mm, '_conferir', lambda _url, _familias, _servidos: {
        'larguras': dict(larguras), 'tintas': {k: [0.0, v, 1.0, 0.0] for k, v in larguras.items()}})
    mm.limpar_cache()
    return _Servidor.vistas


def test_a_pagina_das_quebras_leva_o_kerning_manual(monkeypatch):
    c = ablo.camada(7, 'texto', [10, 10, 110, 60], corpo=20)
    c['texto'] = _texto(CASOS['meio'])
    vistas = _sem_chromium(monkeypatch, {'l0_0': 6.0})
    try:
        _pares, plano, _l, _t, motivo = mm._na_pagina([c], [FACE], {'fx': (b'', 'font/ttf')}, {'job_id': 'j'})
    finally:
        mm.limpar_cache()
    assert motivo is None and len(vistas) == 1
    esperado = regras.deslocamento_do_kerning(c['texto']['runs'][1], 20.0 * plano['camadas'][0]['escala'])
    assert ('margin-left:%.4fpx;' % esperado) in vistas[0]


def test_medir_le_a_tinta_de_cada_linha_pela_justificacao_dela(monkeypatch):
    """HH ao centro e HHH a esquerda; a linha juntada (HH HHH) comeca no primeiro paragrafo, ao centro. A mestre vai de
    -1 (meia HH a esquerda da ancora) a 3 (a HHH a esquerda), e o juntado de -3 a 3. Com a justificacao do texto
    (CENTER) em todas as linhas, a HHH iria de -1,5 a 1,5."""
    c = ablo.camada(7, 'texto', [10, 10, 110, 60], corpo=20)
    c['texto'] = _texto([_run(0, 'HH\rHHH\r')],
                        [{'inicio': 0, 'fim': 3, 'justificacao': 'CENTER', 'auto_leading_fator': 1.2},  # numero-neutro: HH\r
                         {'inicio': 3, 'fim': 7, 'justificacao': 'LEFT', 'auto_leading_fator': 1.2}])  # numero-neutro: HHH\r
    laudo = {'camadas': [c]}
    briefing = {'quebras_por_familia': [{'layer_id': 7, 'quebras': ap.decisao([]), 'inseridas': []}]}
    vistas = _sem_chromium(monkeypatch, {'l0_0': 2.0, 'l0_1': 3.0, 'l1_0': 6.0})  # numero-neutro: HH, HHH, HH HHH
    try:
        [m] = mm.medir(None, laudo, briefing, {'job_id': 'j', 'entradas': []}).values()
    finally:
        mm.limpar_cache()
    k = medicao.montar([c], {'X': FACE}, [FACE], 'pp')[1]['camadas'][0]['escala']
    assert len(vistas) == 1
    assert (m['tinta_mestre']['esq'], m['tinta_mestre']['dir']) == pytest.approx((-1.0 / k, 3.0 / k))
    assert (m['tinta']['esq'], m['tinta']['dir']) == pytest.approx((-3.0 / k, 3.0 / k))
    assert mq.justificacoes_das_linhas(c, {'linhas': [{'id': 'l0_0'}, {'id': 'l0_1'}]}) == {'l0_0': 'CENTER',
                                                                                         'l0_1': 'LEFT'}


def _paragrafo(inicio, fim, justificacao):
    return {'inicio': inicio, 'fim': fim, 'justificacao': justificacao, 'auto_leading_fator': 1.2}


def test_medir_le_a_tinta_do_juntado_pelas_linhas_dele(monkeypatch):
    """HH e HH a esquerda e HHH a direita, so a primeira quebra juntada: a linha 1 do juntado (HHH) e do terceiro
    paragrafo, a direita; a linha 1 da mestre (HH) e a justificacao do texto ficam a esquerda. A mestre vai de -3 (a
    HHH a esquerda da ancora) a 2, e o juntado de -3 a 5 (HH HH). Pelas linhas da mestre ou pela justificacao do
    texto, a HHH do juntado iria de 0 a 3, e a tinta dele comecaria em 0."""
    c = ablo.camada(7, 'texto', [10, 10, 110, 60], corpo=20)
    c['texto'] = _texto([_run(0, 'HH\rHH\rHHH\r')],
                        [_paragrafo(0, 3, 'LEFT'), _paragrafo(3, 6, 'LEFT'),  # numero-neutro: HH\r e HH\r
                         _paragrafo(6, 10, 'RIGHT')])  # numero-neutro: HHH\r
    laudo = {'camadas': [c]}
    briefing = {'quebras_por_familia': [{'layer_id': 7, 'quebras': ap.decisao([1]), 'inseridas': []}]}
    # numero-neutro: HH, HH, HHH da mestre e HH HH, HHH do juntado
    vistas = _sem_chromium(monkeypatch, {'l0_0': 2.0, 'l0_1': 2.0, 'l0_2': 3.0, 'l1_0': 5.0, 'l1_1': 3.0})
    try:
        [m] = mm.medir(None, laudo, briefing, {'job_id': 'j', 'entradas': []}).values()
    finally:
        mm.limpar_cache()
    k = medicao.montar([c], {'X': FACE}, [FACE], 'pp')[1]['camadas'][0]['escala']
    assert len(vistas) == 1 and m['linhas'] == 2
    assert (m['tinta_mestre']['esq'], m['tinta_mestre']['dir']) == pytest.approx((-3.0 / k, 2.0 / k))
    assert (m['tinta']['esq'], m['tinta']['dir']) == pytest.approx((-3.0 / k, 5.0 / k))


# ------------------------------------------------------------------ no Chromium: a caixa e a tinta do render
@pytest.fixture(scope='module', params=sorted(amr.KVS))
def kv(request, tmp_path_factory):
    if sys.platform != 'win32':
        pytest.skip('o isolador dos filhos roda no Windows')
    return amr.modelo(tmp_path_factory, request.param)


def _caixa_da_quebra(job, layer_id):
    d = atex.deriv(job, 'mesma')
    assert d['situacao'] == 'derivado', d.get('devolucao')
    el = next(e for e in d['elementos'] if layer_id in e['layer_ids'])
    return el['quebras']['familia'][0]['caixa_doc']


def _render(execucao, job, kv):
    """(tinta, caixa validada) do texto no formato mesma, pelo render inteiro."""
    rel = execucao.renderizar(job, disparo=humano.exigir('render'), formato='mesma', aceites=('largura_divergente',))
    contrato = contratos.ler(job / 'render' / 'mesma' / 'contrato.json', 'composicao/1')
    e = next(x for x in contrato['entradas'] if x['tipo'] == 'texto' and x['layer_id'] == kv['layer_id'])
    return next(s['tinta'] for s in rel['entradas'] if s['id'] == e['id']), e['caixa_validada']


@SO_WINDOWS
def test_a_caixa_da_quebra_juntada_e_a_tinta_do_render(kv, tmp_path, monkeypatch):
    """A quebra da familia que junta as duas linhas: a caixa medida anda o quanto a tinta do render anda, do formato
    sem a quebra para o formato com ela (a diferenca cancela a camada de pixels do KV, que segue a tinta pelas
    metricas da fonte e fica uns px fora do glifo real), e a medida pelo texto inteiro da outra caixa (o KV e um dos
    afetados)."""
    from vapt.render import execucao
    job = atex.job(kv, tmp_path)
    adis.simular_console(monkeypatch)
    mm.limpar_cache()
    atex.editar(job, None, edicoes=[])
    tinta0, cv0 = _render(execucao, job, kv)
    with monkeypatch.context() as m:
        amr.medida_pelo_texto_inteiro(m)
        atex.com_quebra(job, kv, None, manter=())
        pelo_texto = _caixa_da_quebra(job, kv['layer_id'])
    mm.limpar_cache()
    atex.com_quebra(job, kv, None, manter=())
    caixa = _caixa_da_quebra(job, kv['layer_id'])
    assert max(abs(a - b) for a, b in zip(pelo_texto, caixa)) > 3 * TOL_PX, (pelo_texto, caixa)  # numero-neutro: o KV muda
    tinta1, cv1 = _render(execucao, job, kv)
    anda_a_tinta = [b - a for a, b in zip(tinta0, tinta1)]
    anda_a_caixa = [b - a for a, b in zip(cv0, cv1)]
    assert anda_a_caixa == pytest.approx(anda_a_tinta, abs=TOL_PX), (kv['nome'], tinta0, tinta1, cv0, cv1)
    mm.limpar_cache()


@SO_WINDOWS
def test_a_conferencia_de_fontes_fica_com_a_pagina_sem_o_kerning(tmp_path_factory, tmp_path, monkeypatch):
    # a conferencia confere a face pela largura do TySh e monta a pagina dela sem o parametro, no KV com kerning; a
    # guarda conta os argumentos por posicao e pelo nome, e confere que a pagina nao leva a margem do kerning
    from apoio import job as ajob
    from vapt.fontes import conferencia
    job = ajob.copiar_job(amr.modelo(tmp_path_factory, 'kerning_meio'), tmp_path)
    vistos = []
    real = medicao.montar

    def montar(*a, **k):
        pagina, plano = real(*a, **k)
        vistos.append((len(a), dict(k), 'margin-left' in pagina))
        return pagina, plano
    monkeypatch.setattr(conferencia.medicao, 'montar', montar)
    conferencia.conferir(job, usar_chromium=False)
    assert vistos == [(4, {}, False)]  # numero-neutro: camadas, pares, faces e prefixo


@SO_WINDOWS
@pytest.mark.parametrize('nome', sorted(amr.KVS) + ['liso'])
def test_a_confirmacao_cai_so_na_familia_cujo_palco_muda(nome, tmp_path_factory, tmp_path, monkeypatch):
    """O molde da 258 (test_palco_em_caixa_alta): a familia confirmada com a medida pelo texto inteiro cai em
    layout_diferente_do_confirmado so quando o palco muda; o KV de um alinhamento so e sem kerning manual (liso)
    mantem o hash."""
    from vapt.tela import edicao
    from vapt.tela import estado as te
    from vapt.tela import rascunho as tr
    modelo = atex.modelo(tmp_path_factory) if nome == 'liso' else amr.modelo(tmp_path_factory, nome)
    job = atex.job(modelo, tmp_path)
    atex.com_quebra(job, modelo, None, manter=())
    with monkeypatch.context() as m:
        amr.medida_pelo_texto_inteiro(m)
        confirmada_com = te.montar(job)
        gid = alei.familia_de(confirmada_com, 'mesma')
        # a quebra da familia como a pagina a manda (a do briefing: a previa parte da derivacao medida)
        quebras = [{'elemento': alei.titulo(confirmada_com, gid), 'layer_id': modelo['layer_id'], 'manter': [],
                    'inseridas': [], 'origem': 'da', 'aprovada': True}]
        dados = {'familia': gid, 'versao': None, 'edicoes': [], 'quebras': quebras}
        confirmado = edicao.hash_dos_layouts(confirmada_com['editar'](dados))
    mm.limpar_cache()  # a chave do cache nao muda com a regra: sem limpar, a medida guardada serviria as duas
    conteudo = te.montar(job)
    atual = edicao.hash_dos_layouts(conteudo['editar'](dados))
    cai = nome != 'liso'
    assert set(atual) == set(confirmado) and (atual != confirmado) is cai
    fam = conteudo['familias'][gid]
    rasc = {'familias': {gid: {'versao': None, 'confirmada': True, 'edicoes': [], 'quebras': quebras,
                               'confirmacao': {'origem': 'da', 'meio': 'tela', 'formatos': list(fam['formatos']),
                                               'pecas': fam.get('pecas'), 'layouts': confirmado}}}}
    monkeypatch.setattr(te, 'formatos_sem_medida', lambda p: [])
    monkeypatch.setattr(bs, '_rascunho', lambda p: (rasc, False))
    monkeypatch.setattr(tr, 'confirmada_para', lambda *a, **k: True)
    pend = [p for p in bs.pendencias(job, conteudo, origem='da') if p.get('familia') == gid]
    caiu = [p for p in pend if p['codigo'] == 'layout_diferente_do_confirmado']
    assert bool(caiu) is cai, pend
    if cai:
        assert caiu[0]['formatos'] == sorted(f for f in atual if atual[f] != confirmado[f]) != []
    mm.limpar_cache()


def test_o_laudo_do_kv_de_kerning_tem_o_kerning_manual():
    # guarda do gerador: o trecho com kerning sai com o AutoKerning desligado (o leitor le os dois)
    from apoio import fontes as fap
    e = fap.engine([('H', 0, 25.0, 0), ('H', 0, 25.0, 0, 200)], ['X'])
    assert e.count(b'/AutoKerning true') == 1 and b'/AutoKerning false\n/Kerning 200' in e
    assert fap.engine([('HH', 0, 25.0, 0)], ['X']).count(b'/Kerning') == 0
