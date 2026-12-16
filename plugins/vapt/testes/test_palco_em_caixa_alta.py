# -*- coding: utf-8 -*-
"""O palco desenha o texto em caixa alta como o render, e o editor da tela segue com o texto como o Photoshop o gravou.

O trecho de um run ALL_CAPS ou SMALL_CAPS leva em 'texto' o texto em maiusculas (texto.regras.caixa_alta, que guarda o
tamanho do texto) e, so quando a caixa alta mudou o texto, o gravado em 'texto_gravado'. A pagina desenha 'texto' e o
editor abre com 'texto_gravado' quando existe. Cobertos aqui:
  - estado._linhas: ALL_CAPS e SMALL_CAPS em minusculas levam os dois textos; o run sem caixa alta e o texto que ja e
    maiusculo ficam com as mesmas chaves de sempre; o run misto leva o gravado so no trecho em caixa alta;
  - edicao.trocar_texto: o texto do DA leva os dois textos pelos mesmos runs do KV, com e sem a regra por palavra, e os
    trechos vizinhos de mesmo estilo juntam o texto e o gravado; o texto igual ao do KV sai como as linhas do KV;
  - o texto gravado no palco refaz o texto do DA, caractere a caractere, com e sem caixa alta;
  - a confirmacao da familia: o palco que muda (minuscula num run em caixa alta) muda o hash do layout e a familia
    confirmada cai em layout_diferente_do_confirmado; o palco igual mantem o hash;
  - a pagina: o editor de baixo e o campo no palco abrem com o texto gravado, e aplicar o texto igual ao gravado nao
    vira edicao.
Tudo sintetico: runs feitos aqui e o job do relato com o titulo em minuscula num run ALL_CAPS (PSD com a fonte de
autoteste do motor)."""
import json
import sys

import pytest

from apoio import leitura as alei
from apoio import pagina as apag
from apoio import relato as arel
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.briefing import salvar as bs
from vapt.tela import edicao
from vapt.tela import estado as te
from vapt.tela import rascunho as tr

FACES = {'X': 'fx', 'Y': 'fy'}
ESCALA = 0.5
CHAVES_DE_SEMPRE = {'texto', 'fonte_ps', 'face', 'cor', 'corpo', 'tracking'}


def _run(inicio, texto, caps=None, cor='#000000', fonte='X', corpo=20.0):
    return {'inicio': inicio, 'fim': inicio + len(texto), 'texto': texto, 'tem_tinta': bool(texto.strip()),
            'fonte_ps': fonte, 'cor_hex': cor, 'corpo_efetivo': corpo, 'corpo_espaco_texto': corpo / 2.0,
            'autoleading': True, 'tracking': 0, 'kerning': None, 'font_caps': caps or 'NORMAL'}


def _texto_kv(runs):
    conteudo = ''.join(r['texto'] for r in runs)
    return {'conteudo': conteudo, 'matriz': [2.0, 0.0, 0.0, 2.0, 0.0, 0.0], 'runs': runs,
            'paragrafos': [{'inicio': 0, 'fim': len(conteudo) + 1, 'justificacao': 'LEFT', 'auto_leading_fator': 1.2}]}


def _kv(texto, caps):
    return _texto_kv([_run(0, texto, caps)])


def _trechos(linhas):
    return [[t for t in ln['trechos']] for ln in linhas]


def _desenhado(linhas):
    return ['\n'.join(''.join(t['texto'] for t in ln['trechos']) for ln in linhas)][0]


def _gravado(linhas):
    return '\n'.join(''.join(t.get('texto_gravado', t['texto']) for t in ln['trechos']) for ln in linhas)


# ------------------------------------------------------------------ estado._linhas
@pytest.mark.parametrize('caps', ['ALL_CAPS', 'SMALL_CAPS'])
def test_o_trecho_em_caixa_alta_leva_o_texto_desenhado_e_o_gravado(caps):
    linhas = te._linhas(_kv('Hoje\rfica', caps), FACES.get)
    assert [[(t['texto'], t['texto_gravado']) for t in ln['trechos']] for ln in linhas] == \
        [[('HOJE', 'Hoje')], [('FICA', 'fica')]]
    assert _gravado(linhas) == 'Hoje\nfica'


def test_o_run_sem_caixa_alta_fica_com_as_chaves_de_sempre():
    for caps in (None, 'NORMAL', 'SMALL_CAPS_NAO'):
        linhas = te._linhas(_kv('Hoje\rfica', caps), FACES.get)
        assert [[t['texto'] for t in ln['trechos']] for ln in linhas] == [['Hoje'], ['fica']], caps
        assert all(set(t) == CHAVES_DE_SEMPRE for ln in linhas for t in ln['trechos']), caps
    sem_campo = _kv('Hoje', None)
    del sem_campo['runs'][0]['font_caps']
    assert set(te._linhas(sem_campo, FACES.get)[0]['trechos'][0]) == CHAVES_DE_SEMPRE


def test_o_texto_que_ja_e_maiusculo_nao_leva_o_gravado():
    linhas = te._linhas(_kv('HOJE 12\rFICA', 'ALL_CAPS'), FACES.get)
    assert [[t['texto'] for t in ln['trechos']] for ln in linhas] == [['HOJE 12'], ['FICA']]
    assert all(set(t) == CHAVES_DE_SEMPRE for ln in linhas for t in ln['trechos'])


def test_o_run_misto_leva_o_gravado_so_no_trecho_em_caixa_alta():
    linhas = te._linhas(_texto_kv([_run(0, 'ab ', 'ALL_CAPS'), _run(3, 'cd', None, cor='#0000FF'),
                                   _run(5, 'EF', 'SMALL_CAPS')]), FACES.get)
    t = linhas[0]['trechos']
    assert [(x['texto'], x.get('texto_gravado')) for x in t] == [('AB ', 'ab '), ('cd', None), ('EF', None)]
    assert 'texto_gravado' not in t[1] and 'texto_gravado' not in t[2]
    assert _gravado(linhas) == 'ab cdEF'


def test_o_ss_e_a_ligadura_ficam_como_o_render_os_desenha():
    # caixa_alta guarda o tamanho do texto: o 'ß' e o 'ﬁ' ficam, e o resto sobe
    t = te._linhas(_kv('straße ﬁm', 'ALL_CAPS'), FACES.get)[0]['trechos'][0]
    assert t['texto'] == 'STRAßE ﬁM' and t['texto_gravado'] == 'straße ﬁm'
    assert len(t['texto']) == len(t['texto_gravado'])


# ------------------------------------------------------------------ edicao.trocar_texto
def _palco(texto_kv):
    """O palco com a peca de texto como estado._peca_no_formato a monta (corpo e entrelinha na escala)."""
    base = {7: {'camada': 7, '_texto': texto_kv, '_faces': dict(FACES)}}
    linhas = te._linhas(texto_kv, FACES.get)
    p = {'elemento': 'el1', 'tipo': 'texto', 'camada': 7, 'recorte': [0, 0, 1, 1],
         'linhas': [{'trechos': [dict(t, corpo=te._arred(t['corpo'] * ESCALA)) for t in ln['trechos']],
                     'entrelinha': None if ln['entrelinha'] is None else te._arred(ln['entrelinha'] * ESCALA)}
                    for ln in linhas]}
    return {'largura': 100, 'altura': 100, 'pecas': [p]}, base


def _trocar(texto_kv, texto, com_base=True, quebra=None):
    palco, base = _palco(texto_kv)
    if com_base:
        return edicao.trocar_texto(palco, 'el1', texto, quebra, base=base, escala=ESCALA)['pecas'][0]
    return edicao.trocar_texto(palco, 'el1', texto, quebra)['pecas'][0]


@pytest.mark.parametrize('com_base', [True, False])
@pytest.mark.parametrize('caps', ['ALL_CAPS', 'SMALL_CAPS'])
def test_o_texto_do_da_leva_o_desenhado_e_o_escrito(caps, com_base):
    p = _trocar(_kv('Hoje\rfica', caps), 'Agora\nvai Bem', com_base)
    assert _desenhado(p['linhas']) == 'AGORA\nVAI BEM'
    assert _gravado(p['linhas']) == 'Agora\nvai Bem'
    assert [[t.get('texto_gravado') for t in ln['trechos']] for ln in p['linhas']] == [['Agora'], ['vai Bem']]


@pytest.mark.parametrize('com_base', [True, False])
def test_o_texto_do_da_sem_caixa_alta_nao_leva_o_gravado(com_base):
    p = _trocar(_kv('Hoje\rfica', None), 'Agora\nvai Bem', com_base)
    assert _desenhado(p['linhas']) == 'Agora\nvai Bem'
    assert all(set(t) == CHAVES_DE_SEMPRE for ln in p['linhas'] for t in ln['trechos'])


def test_o_texto_do_da_ja_maiusculo_nao_leva_o_gravado():
    p = _trocar(_kv('Hoje\rfica', 'ALL_CAPS'), 'AGORA\nVAI')
    assert all(set(t) == CHAVES_DE_SEMPRE for ln in p['linhas'] for t in ln['trechos'])


def test_sem_a_escala_o_estilo_vem_do_primeiro_trecho_e_o_gravado_e_so_do_texto_do_da():
    # sem a escala o estilo vem do primeiro trecho do palco, que ja pode levar o gravado dele: o texto do DA leva o dele
    for kv, texto, gravado in ((_kv('Hoje', 'ALL_CAPS'), 'AGORA', None), (_kv('HOJE', 'ALL_CAPS'), 'agora', 'agora'),
                               (_kv('Hoje', None), 'agora', None)):
        palco, base = _palco(kv)
        p = edicao.trocar_texto(palco, 'el1', texto, None, base=base)['pecas'][0]
        t = p['linhas'][0]['trechos'][0]
        assert t['texto'] == (texto.upper() if kv['runs'][0]['font_caps'] == 'ALL_CAPS' else texto), t
        assert t.get('texto_gravado') == gravado, t


def test_os_trechos_vizinhos_de_mesmo_estilo_juntam_o_desenhado_e_o_gravado():
    # o estilo do palco nao olha a caixa alta: o trecho em caixa alta e o normal viram um
    kv = _texto_kv([_run(0, 'ab ', 'ALL_CAPS'), _run(3, 'cd', None)])
    p = _trocar(kv, 'xy zw')
    t = p['linhas'][0]['trechos']
    assert [(x['texto'], x['texto_gravado']) for x in t] == [('XY zw', 'xy zw')]
    # o trecho vizinho de outra cor fica separado, cada um com o seu gravado
    kv = _texto_kv([_run(0, 'ab ', 'ALL_CAPS'), _run(3, 'cd', 'ALL_CAPS', cor='#0000FF')])
    t = _trocar(kv, 'xy zw')['linhas'][0]['trechos']
    assert [(x['texto'], x['texto_gravado']) for x in t] == [('XY ', 'xy '), ('ZW', 'zw')]
    # os dois em caixa alta e em maiusculas: nada a guardar
    kv = _texto_kv([_run(0, 'AB ', 'ALL_CAPS'), _run(3, 'CD', 'SMALL_CAPS')])
    p = _trocar(kv, 'XY ZW')
    assert all(set(t) == CHAVES_DE_SEMPRE for ln in p['linhas'] for t in ln['trechos'])


def test_o_texto_do_da_igual_ao_do_kv_sai_como_as_linhas_do_kv():
    # a comparacao com o KV usa o texto gravado: 'Hoje' contra 'HOJE' nao troca palavra nenhuma
    kv = _texto_kv([_run(0, 'Hoje ', 'ALL_CAPS'), _run(5, 'fica', None, cor='#0000FF')])
    no_kv = te._linhas(kv, FACES.get)
    p = _trocar(kv, 'Hoje fica')
    assert [[(t['texto'], t.get('texto_gravado'), t['cor']) for t in ln['trechos']] for ln in p['linhas']] == \
        [[(t['texto'], t.get('texto_gravado'), t['cor']) for t in ln['trechos']] for ln in no_kv]
    # o texto do DA em outra caixa (hoje, em minuscula) segue as mesmas cores
    p = _trocar(kv, 'hoje fica')
    assert [[(t['texto'], t['cor']) for t in ln['trechos']] for ln in p['linhas']] == \
        [[('HOJE ', '#000000'), ('fica', '#0000FF')]]


def test_o_gravado_do_palco_refaz_o_texto_do_da():
    for texto in ('Agora\nvai Bem', 'agora\n\nvai', 'AGORA\nvai'):
        for caps in (None, 'ALL_CAPS', 'SMALL_CAPS'):
            for com_base in (True, False):
                p = _trocar(_kv('Hoje\rfica', caps), texto, com_base)
                assert _gravado(p['linhas']) == texto, (texto, caps, com_base)


def test_a_ancora_do_kv_leva_o_texto_desenhado():
    # a pagina mede a subida do KV no texto que desenha: o em maiusculas
    palco, base = _palco(_kv('Hoje', 'ALL_CAPS'))
    p = edicao.trocar_texto(palco, 'el1', 'Agora', None, base=base, escala=ESCALA)['pecas'][0]
    assert p['ancora_kv']['texto'] == 'HOJE'


# ------------------------------------------------------------------ o job: o palco, a previa e a confirmacao
def _psd_em_caixa_alta(destino, ps, minusculas=True):
    """O PSD do relato (apoio.relato.psd) com o texto num run ALL_CAPS, em minuscula ou como o relato o tem."""
    from PIL import Image
    from psd_tools import PSDImage

    from apoio import fontes as fap
    from apoio import material as amat
    from apoio import render as rap
    p = PSDImage.new('RGB', (540, 960), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (540, 960), (0, 140, 70, 255)), name='fundo-sintetico')
    larga = max(fap.largura(t, arel.CORPO, avancos=amat.AVANCOS) for t in arel.LINHAS_KV)
    alto = int(1.2 * arel.CORPO * len(arel.LINHAS_KV))
    topo, esq = 89, 30
    t = p.create_pixel_layer(Image.new('RGBA', (int(larga) + 2, alto), (20, 20, 20, 255)), name='titulo-sintetico',
                             top=topo, left=esq)
    texto = MINUSCULAS if minusculas else arel.LINHAS_KV
    fap.virar_texto(t, [('\r'.join(texto), 0, arel.CORPO, 0)], [ps], larga, x=float(esq),
                    y=float(topo + arel.CORPO * 0.7), caps=2)
    p.create_pixel_layer(Image.new('RGBA', (140, 80), (255, 255, 255, 255)), name='logo-sintetico', top=850, left=380)
    return rap.salvar_psd(p, destino)


MINUSCULAS = tuple(s.lower() for s in arel.LINHAS_KV)


def _job_do_relato(tmp_path_factory, minusculas):
    # o PSD trocado so dura a montagem do job: o job do relato de sempre (a fixture relato) nao leva caixa alta
    with pytest.MonkeyPatch.context() as m:
        m.setattr(arel, 'psd', lambda destino, ps: _psd_em_caixa_alta(destino, ps, minusculas))
        modelo = arel.relato(tmp_path_factory)
    laudo = contratos.ler(modelo['job'] / mb.ARQUIVO_LAUDO, 'laudo/1')
    runs = next(c for c in laudo['camadas'] if c.get('nome') == 'titulo-sintetico')['texto']['runs']
    texto = MINUSCULAS if minusculas else arel.LINHAS_KV
    assert {r['font_caps'] for r in runs} == {'ALL_CAPS'}
    assert ''.join(r['texto'] for r in runs).rstrip('\r').split('\r') == list(texto)
    return modelo


@pytest.fixture(scope='module')
def em_caixa_alta(tmp_path_factory):
    """O job do relato com o titulo em minuscula num run ALL_CAPS."""
    return _job_do_relato(tmp_path_factory, True)


@pytest.fixture(scope='module')
def em_maiusculas(tmp_path_factory):
    """O job do relato com o titulo em maiusculas num run ALL_CAPS."""
    return _job_do_relato(tmp_path_factory, False)


def _previa(conteudo, gid, edicoes=()):
    return conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': list(edicoes), 'quebras': []})


def _texto_do_titulo(previa):
    p = next(x for m in previa['membros'] for x in m['palco']['pecas'] if x.get('tipo') == 'texto')
    return p['linhas']


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_a_previa_da_familia_leva_o_texto_em_maiusculas_e_o_gravado(em_caixa_alta, tmp_path):
    job = arel.copia(em_caixa_alta, tmp_path)
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, 'f1080x1080')
    linhas = _texto_do_titulo(_previa(conteudo, gid))
    assert _desenhado(linhas) == '\n'.join(arel.LINHAS_KV)
    assert _gravado(linhas) == '\n'.join(MINUSCULAS)
    # o texto do DA, com a caixa dele
    el = arel.titulo(conteudo, gid)
    escrito = {'elemento': el, 'acao': 'texto', 'texto': 'hax o\nvo ax'}
    linhas = _texto_do_titulo(_previa(conteudo, gid, [escrito]))
    assert _desenhado(linhas) == 'HAX O\nVO AX' and _gravado(linhas) == 'hax o\nvo ax'


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_o_estado_servido_segue_o_esquema_com_o_texto_em_caixa_alta(em_caixa_alta, tmp_path):
    """O palco vai no estado com o texto_gravado, e o esquema do estado o aceita: ele nao descreve os campos do
    trecho."""
    job = arel.copia(em_caixa_alta, tmp_path)
    conteudo = te.montar(job)
    estado = json.loads(json.dumps(conteudo['estado'], ensure_ascii=False, default=str))
    contratos.validar(estado, te.ESQUEMA)
    assert 'texto_gravado' in json.dumps(estado)
    assert 'trechos' not in json.dumps(contratos.carregar_esquema(te.ESQUEMA))


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
@pytest.mark.parametrize('job_do_teste, cai', [('em_caixa_alta', True), ('em_maiusculas', False), ('relato', False)])
def test_a_confirmacao_cai_so_quando_o_palco_muda(request, tmp_path, monkeypatch, job_do_teste, cai):
    """A familia confirmada com o texto do palco como gravado cai em layout_diferente_do_confirmado quando o texto e
    minuscula num run em caixa alta; com o texto ja em maiusculas, ou sem caixa alta, o hash e o mesmo e nada cai."""
    job = arel.copia(request.getfixturevalue(job_do_teste), tmp_path)
    with monkeypatch.context() as m:
        m.setattr(te, 'texto_no_palco', lambda parte, caixa_alta: {'texto': parte})
        confirmada_com_o_gravado = te.montar(job)
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, 'f1080x1080')
    dados = {'familia': gid, 'versao': None, 'edicoes': [], 'quebras': []}
    confirmado = edicao.hash_dos_layouts(confirmada_com_o_gravado['editar'](dados))
    atual = edicao.hash_dos_layouts(conteudo['editar'](dados))
    assert set(atual) == set(confirmado) and (atual != confirmado) is cai
    fam = conteudo['familias'][gid]
    rasc = {'familias': {gid: {'versao': None, 'confirmada': True, 'edicoes': [],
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


# ------------------------------------------------------------------ a pagina
@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_o_editor_abre_com_o_texto_gravado_e_o_igual_nao_vira_edicao(em_caixa_alta, tmp_path):
    """O texto do palco sai em maiusculas, e o editor de baixo e o campo no palco abrem com o texto do Photoshop.
    Aplicar o texto igual ao gravado fecha o editor sem edicao de texto no rascunho."""
    gravado = '\n'.join(MINUSCULAS)

    def edicoes_de_texto(job, gid):
        f = (alei.rascunho_gravado(job) or {}).get('familias', {}).get(gid) or {}
        return [e for e in f.get('edicoes', []) if e.get('acao') == 'texto']

    def corpo(pg, job, gid, titulo, _logo):
        desenhado = pg.evaluate(
            'i => Array.from(document.querySelectorAll('
            '\'#palco .recorte[data-elemento="\' + i + \'"] .texto .linha\')).map(l => l.textContent)', titulo)
        assert desenhado == list(arel.LINHAS_KV), desenhado
        # o editor de baixo
        apag.focar(pg, titulo)
        pg.keyboard.press('Enter')
        pg.evaluate('() => document.getElementById("ed-texto").click()')
        assert pg.input_value('#ed-campo-texto') == gravado
        pg.evaluate('() => document.getElementById("ed-texto-aplicar").click()')
        apag.esperar(pg, '() => document.getElementById("editor-texto").hidden ? "1" : ""')
        assert not edicoes_de_texto(job, gid)
        # o campo no palco
        x, y = pg.evaluate('i => { const r = document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\')'
                           '.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }', titulo)
        pg.mouse.dblclick(x, y)
        apag.esperar(pg, '() => document.querySelector("#palco textarea.texto-no-palco") ? "1" : ""')
        assert pg.input_value('#palco textarea.texto-no-palco') == gravado
        pg.keyboard.press('Control+Enter')
        apag.esperar(pg, '() => document.querySelector("#palco textarea.texto-no-palco") ? "" : "1"')
        assert not edicoes_de_texto(job, gid)

    arel.na_tela_do_relato(em_caixa_alta, tmp_path, corpo)
