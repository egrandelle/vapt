# -*- coding: utf-8 -*-
"""Corpus de texto sem Chromium: o que a medida, o render, o palco e a tela fazem com o mesmo texto.

Casos: o 'ß' em caixa alta, em minuscula e numa face sem ele, a ligadura 'ﬁ' (tambem numa face sem ela), SMALL_CAPS,
U+200B, U+200C, U+200D, U+00AD, as quebras \\r\\n e \\r, paragrafos mistos (duas justificacoes, dois corpos, duas
cores), kerning manual, o espaco de uma fonte sem face e a caixa de paragrafo (tipo_caixa 'paragrafo', box_bounds),
com as tres justificacoes.

Saidas fixadas por sha, com o tipo de cada numero:
  - medida: o HTML e o plano de fontes.medicao.montar;
  - render: o SVG, os spans e as cores de texto.desenho.montar_svg, e as linhas de texto.desenho.linhas_da_camada;
  - passadas: montar_svg com cada cor da passada e as posicoes dos caracteres, paginas_da_entrada, paginas_de_cor e
    css_faces;
  - caixa: eh_caixa_de_paragrafo, largura_da_quebra, origem_das_linhas, quebras_da_caixa e o SVG com as quebras dela;
  - palco: tela.estado._linhas, com o texto em maiusculas nos trechos em caixa alta e o gravado em texto_gravado;
  - tela: tela.edicao.caracteres_que_faltam direto (com e sem caixa alta), casamento.texto_do_trecho e os chamadores
    que decidem a caixa alta pelo font_caps do trecho: render.derivado.caracteres_fora_da_face e a conferencia do
    texto editado no Editor (tela.edicao.Editor._texto, pelos dois caminhos);
  - caracteres: texto.desenho._x_dos_caracteres de cada linha do SVG.
As posicoes dos caracteres que o Chromium mediria sao sinteticas: 7 px por unidade UTF-16.

A foto com inteiros roda as mesmas saidas no corpus com cada numero de valor inteiro em int (corpo, tracking,
kerning, entrelinha, box_bounds, matriz, a largura da quebra do texto editado e os x das posicoes, com o 0 no comeco
de cada linha), como o JSON do laudo e o do Chromium trazem, mais a caixa de paragrafo sem linha desenhada. Um lugar
que deixe de converter para float muda o sha dela.

As divergencias conhecidas entre a medida, a tela e o render ficam em testes de falha esperada, um por caso,
cada um com o motivo. Um conserto que feche uma delas faz o teste dela passar, e o xfail estrito avisa.

Os shas de FOTOS ficam fixos. So se regravam com o numero de uma decisao do Duda, citado no commit que os troca."""
import hashlib
import html
import re
import types

import pytest

from apoio.foto import ou_erro, rep
from vapt.fontes import casamento
from vapt.fontes import medicao
from vapt.render import derivado
from vapt.tela import edicao
from vapt.tela import estado as te
from vapt.texto import desenho as rt

PREFIXO = 'vt'
# a face sem o 'ß' e sem a ligadura; a outra com os dois, outro peso e outra ascendente
FACE_SEM = {'id': 'f01', 'nome_ps': 'Corpus-Regular', 'nomes_ps': ['Corpus-Regular'], 'familia': 'Corpus',
            'peso_declarado': 400, 'cmap': [[32, 126], [160, 222], [224, 255]],
            'metricas': {'unidades_por_em': 1000, 'ascender': 800, 'descender': -200}}
FACE_COM = {'id': 'f02', 'nome_ps': 'Corpus-Bold', 'nomes_ps': ['Corpus-Bold'], 'familia': 'Corpus',
            'peso_declarado': 700, 'cmap': [[32, 126], [160, 255], [0xFB01, 0xFB02]],
            'metricas': {'unidades_por_em': 1000, 'ascender': 850, 'descender': -200}}
FACES = [FACE_SEM, FACE_COM]
PARES = {'Corpus-Regular': FACE_SEM, 'Corpus-Bold': FACE_COM, 'Faltando-Regular': None}
CORES = ('#112233', '#C04020')
LARGURA_DA_UNIDADE = 7.0  # px por unidade UTF-16 nas posicoes sinteticas
LARGURA_EDITADA = 40.0  # a largura da quebra do texto editado, fora da caixa de paragrafo

# As fotos fixas. So se regravam com o numero de uma decisao do Duda.
FOTOS = {
    'medida': '16b670d206ac0709a936457a08fdc3e9bd12698e7417578ea29bbcb03362a89e',
    'render': 'f27aff88bb6877e04801213ff7d779e2df116b8c1166dbaf8f6976e5c65e7246',
    'passadas': 'a76d9251787bbe571e0eb32eeb95a723915f33568493a9d5e8b24cd62db8af1a',
    'caixa': 'c764c5a76d6cc6933351fdd12f7340a8e2e0df5b829402c709210df8c204b526',
    'palco': '889e628e01a4eee30cc9bbc30b38f344c30a715d67bb6d849a3a1a7dce633a93',
    'tela': '67f130e3cff4154814b0ed8b565efd6686db336c065bf4ad1a18437ef1e79602',
    'caracteres': '3bf1c6f2d65c16f6b7a0915fa09e904491904c64ce49d8126cd7dec3a2147628',
}
FOTOS_INTEIROS = {
    'medida': '912c037f72855883f08347b8e438cdd7f19845ab7ff7b703ca3a34f5f415f38d',
    'render': 'c4050cc6b1fa980e3d8e4db64914cdf39bea72fb000441fb46bbb9cb47e33d94',
    'passadas': '548bc839fa851c5f82218fe3d128531eaaec48d139a763edc03b1dd924facb93',
    'caixa': '0293b1fc85a8e78b7d10fa4b0630240f9655cc19bf588cfb72f3a450e3fe4073',
    'palco': '589b96b1ad50288cbcdf5c369a5822e95cae0fad53c2f1329df2688341fa7339',
    'tela': '9100bd4b2c0871fb9423af005f12b2c858f4cb6cc609f143dd5e4f14ed569318',
    'caracteres': '67f7e3b8e191558f39288a66fafcc12280be4b46d30af5ae60f724eaa9fb2064',
}


# ------------------------------------------------------------------ o corpus
def _run(texto, fonte='Corpus-Regular', corpo=20.0, caps=None, cor=0, **extra):
    r = {'texto': texto, 'fonte_ps': fonte, 'corpo_espaco_texto': corpo, 'corpo_efetivo': corpo, 'tracking': 0.0,
         'entrelinha': 0.0, 'autoleading': True, 'font_caps': caps or 'NORMAL', 'autokerning': True,
         'kerning': 0.0, 'ligaduras': True, 'tem_tinta': True, 'faux_bold': False, 'cor_hex': CORES[cor]}
    r.update(extra)
    return r


def _camada(lid, runs, paragrafos=None, caixa=None):
    """A camada de texto do laudo, com o inicio e o fim de cada trecho contados aqui. caixa: os box_bounds da caixa de
    paragrafo; sem ela, texto de ponto."""
    pos = 0
    for r in runs:
        r['inicio'], r['fim'] = pos, pos + len(r['texto'])
        pos = r['fim']
    pars = paragrafos or [(0, pos, 'LEFT')]
    texto = {'runs': runs, 'tipo_caixa': 'paragrafo' if caixa else 'ponto', 'box_bounds': caixa,
             'matriz': [1.0, 0.0, 0.0, 1.0, 10.0, 60.0], 'caixa_tysh': {'bounds': {'Left': 0.0, 'Rght': 300.0}},
             'paragrafos': [{'inicio': a, 'fim': b, 'justificacao': j, 'auto_leading_fator': 1.2} for a, b, j in pars]}
    return {'identidade': {'layer_id': lid}, 'tipo': 'texto', 'texto': texto}


def corpus():
    return {
        'ss_caixa_alta': _camada(1, [_run('Straße\r', caps='ALL_CAPS')]),
        'ss_minuscula': _camada(2, [_run('straße', 'Corpus-Bold')]),
        'ligadura_fi': _camada(3, [_run('ﬁm e fim', 'Corpus-Bold')]),
        'ligadura_fi_caixa_alta': _camada(4, [_run('ﬁm', 'Corpus-Bold', caps='ALL_CAPS')]),
        'u200b': _camada(5, [_run('AB\u200bCD')]),
        'u200c': _camada(6, [_run('A\u200cB')]),
        'u200d': _camada(7, [_run('A\u200dB')]),
        'u00ad': _camada(8, [_run('HO\u00adAX')]),
        'crlf': _camada(9, [_run('HO\r\nAX')]),
        'cr': _camada(10, [_run('HO\rAX\r')]),
        'paragrafos_mistos': _camada(11, [_run('TITULO\r', corpo=30.0),
                                          _run('linha dois\r', 'Corpus-Bold', 12.0, cor=1)],
                                     [(0, 7, 'LEFT'), (7, 18, 'CENTER')]),
        'kerning_manual': _camada(12, [_run('AV', autokerning=False, kerning=-60.0),
                                       _run('AX', cor=1, tracking=25.0)]),
        'espaco_sem_face': _camada(13, [_run('HO'), _run(' ', 'Faltando-Regular', tem_tinta=False), _run('AX')]),
        # SMALL_CAPS na face sem 'ß' e sem 'ﬁ': em caixa alta nada falta, sem ela faltam os dois
        'small_caps': _camada(14, [_run('straße ﬁm', caps='SMALL_CAPS')]),
        'small_caps_misto': _camada(15, [_run('Straße', 'Corpus-Bold', caps='SMALL_CAPS'),
                                         _run(' fim', 'Corpus-Bold', cor=1)]),
        # a face nao cobre o caractere: a lista do que falta sai cheia
        'ss_sem_face': _camada(16, [_run('straße')]),
        'ligadura_sem_face': _camada(17, [_run('ﬁm', tracking=10.0)]),
        # a caixa de paragrafo, uma justificacao por paragrafo
        'caixa_paragrafo': _camada(18, [_run('um dois tres quatro\rcinco seis sete\roito nove dez onze')],
                                   [(0, 20, 'LEFT'), (20, 36, 'CENTER'), (36, 54, 'RIGHT')],
                                   caixa=[5.0, 8.0, 65.0, 120.0]),
        'caixa_paragrafo_mista': _camada(19, [_run('HOAX VA ', 'Corpus-Bold', 14.0, tracking=20.0),
                                              _run('oxa ho ax', cor=1, caps='SMALL_CAPS')],
                                         [(0, 17, 'RIGHT')], caixa=[0.0, 0.0, 50.0, 90.0]),
    }


def _inteiros(v):
    """O valor com cada float de valor inteiro trocado pelo int: 20.0 vira 20, 1.2 fica."""
    if isinstance(v, float) and v.is_integer():
        return int(v)
    if isinstance(v, list):
        return [_inteiros(x) for x in v]
    if isinstance(v, dict):
        return {k: _inteiros(x) for k, x in v.items()}
    return v


def corpus_inteiro():
    """O corpus com os numeros de valor inteiro em int, mais a caixa de paragrafo sem linha desenhada: nela a
    primeira linha de base fica no topo da caixa."""
    cs = {nome: _inteiros(c) for nome, c in corpus().items()}
    cs['caixa_vazia'] = _inteiros(_camada(20, [_run('\r')], caixa=[5.0, 8.0, 65.0, 120.0]))
    return cs


FACE_ID = {ps: f['id'] for ps, f in PARES.items() if f}


def _entrada(c):
    runs = c['texto']['runs']
    cores = ['c%d' % CORES.index(r['cor_hex']) for r in runs]
    return {'id': 'e%02d' % c['identidade']['layer_id'], 'texto': c['texto'], 'regiao': [0, 0, 400, 200],
            'cores': sorted(set(cores)), 'cores_por_trecho': {str(r['inicio']): k for r, k in zip(runs, cores)},
            'faces': dict(FACE_ID)}


def _pares(c):
    return {r['fonte_ps']: PARES[r['fonte_ps']] for r in c['texto']['runs']}


# ------------------------------------------------------------------ as saidas
def _linhas_do_render(texto):
    return [{'pedacos': [(s, r['inicio']) for s, r in ln['pedacos']], 'indices': ln['indices'],
             'entrelinha': ln['entrelinha'], 'just': ln['just']} for ln in rt.linhas_da_camada(texto)]


def _linhas_do_svg(svg):
    """[(id da linha, texto dela)] do SVG do render."""
    return [(lid, ''.join(html.unescape(s) for s in re.findall(r'<tspan [^>]*>(.*?)</tspan>', corpo)))
            for lid, corpo in re.findall(r'<text id="(L\d+)"[^>]*>(.*?)</text>', svg)]


def posicoes(entrada, inteiras=False):
    """As posicoes que o Chromium mediria na pagina base, sinteticas: cada unidade UTF-16 com LARGURA_DA_UNIDADE.
    inteiras: cada numero de valor inteiro em int, como o JSON do Chromium traz (o 0 no comeco de cada linha)."""
    svg, _spans, _cores = rt.montar_svg(entrada, PARES, PREFIXO)
    w = LARGURA_DA_UNIDADE
    pos = {lid: [[w * k, 0.0, w * k + w - 0.5] for k in range(sum(rt.unidades_utf16(t)))]
           for lid, t in _linhas_do_svg(svg)}
    return _inteiros(pos) if inteiras else pos


def _passadas(c, inteiras=False):
    e = _entrada(c)
    pos = posicoes(e, inteiras)
    return {'passadas': [ou_erro(rt.montar_svg, e, PARES, PREFIXO, cor, pos) for cor in e['cores']],
            'paginas': ou_erro(rt.paginas_da_entrada, e, PARES, FACES, PREFIXO),
            'de_cor': ou_erro(rt.paginas_de_cor, e, PARES, FACES, PREFIXO, pos),
            'css': rt.css_faces(FACES, PREFIXO)}


def _caixa(c, inteiras=False):
    t = c['texto']
    e = _entrada(c)
    largura = _inteiros(LARGURA_EDITADA) if inteiras else LARGURA_EDITADA
    e_q = e if rt.eh_caixa_de_paragrafo(t) else dict(e, largura_quebra=largura)
    q = ou_erro(rt.quebras_da_caixa, e_q, posicoes(e_q, inteiras), PARES)
    com_q = dict(e_q, quebras_automaticas=q) if isinstance(q, list) else None
    return {'eh_caixa': rt.eh_caixa_de_paragrafo(t),
            'largura': rt.largura_da_quebra(e), 'largura_editada': rt.largura_da_quebra(e_q),
            'linhas_do_da': rt.largura_da_quebra(dict(e, linhas_do_da=True)),
            'origem': rt.origem_das_linhas(t, rt.linhas_da_camada(t), PARES),
            'quebras': q,
            'svg_com_quebras': com_q and ou_erro(rt.montar_svg, com_q, PARES, PREFIXO),
            'paginas_com_quebras': com_q and ou_erro(rt.paginas_da_entrada, com_q, PARES, FACES, PREFIXO),
            'desenhadas': com_q and rt.linhas_desenhadas(com_q)}


def _caracteres(c, inteiras=False):
    """[(id da linha, texto.desenho._x_dos_caracteres da linha)] de cada linha do SVG, com as posicoes sinteticas."""
    e = _entrada(c)
    pos = posicoes(e, inteiras)
    svg, _spans, _cores = rt.montar_svg(e, PARES, PREFIXO)
    return [(lid, ou_erro(rt._x_dos_caracteres, t, pos[lid])) for lid, t in _linhas_do_svg(svg)]


def texto_editado(c):
    """O texto como o DA o deixaria: o do KV, com as quebras."""
    return ''.join(r['texto'] for r in c['texto']['runs'])


def conferencia_do_editor(c, sem_tinta=False):
    """Editor._texto num Editor minimo com a camada do caso. sem_tinta: todo trecho sem tinta, o caminho em que a face
    sai das linhas do palco e a caixa alta, do primeiro trecho."""
    runs = [dict(r, tem_tinta=False) for r in c['texto']['runs']] if sem_tinta else c['texto']['runs']
    trechos = [{'face': FACE_ID.get(r['fonte_ps'])} for r in runs]
    ed = types.SimpleNamespace(kv_por_id={'el1': {'layer_ids': [1]}}, faces={f['id']: f for f in FACES},
                               base={1: {'linhas': [{'trechos': trechos}], '_texto': dict(c['texto'], runs=runs),
                                         '_faces': dict(FACE_ID)}})
    return edicao.Editor._texto(ed, 'el1', texto_editado(c))


def _tela(c):
    runs = c['texto']['runs']
    return {'direto': [(r['texto'], r['fonte_ps'], [edicao.caracteres_que_faltam(r['texto'], PARES[r['fonte_ps']], k)
                                                    for k in (False, True)])
                       for r in runs if PARES[r['fonte_ps']] is not None],
            'trecho': [casamento.texto_do_trecho(r) for r in runs],
            'fora_da_face': derivado.caracteres_fora_da_face(_entrada(c), FACES),
            'editor': ou_erro(conferencia_do_editor, c),
            'editor_sem_tinta': ou_erro(conferencia_do_editor, c, sem_tinta=True)}


def saidas(c, inteiras=False):
    face_de = {ps: (f['id'] if f else None) for ps, f in PARES.items()}.get
    return {'medida': lambda: medicao.montar([c], _pares(c), FACES, PREFIXO),
            'render': lambda: (rt.montar_svg(_entrada(c), PARES, PREFIXO), _linhas_do_render(c['texto'])),
            'passadas': lambda: _passadas(c, inteiras),
            'caixa': lambda: _caixa(c, inteiras),
            'palco': lambda: te._linhas(c['texto'], face_de, com_just=True),
            'tela': lambda: _tela(c),
            'caracteres': lambda: _caracteres(c, inteiras)}


SAIDAS = tuple(FOTOS)


def foto(saida, inteiras=False):
    h = hashlib.sha256()
    for nome, c in sorted((corpus_inteiro() if inteiras else corpus()).items()):
        h.update(('%s=%s\n' % (nome, rep(saidas(c, inteiras)[saida]()))).encode('utf-8'))
    return h.hexdigest()


@pytest.mark.parametrize('saida', SAIDAS)
def test_foto_do_corpus(saida):
    assert foto(saida) == FOTOS.get(saida), saida


@pytest.mark.parametrize('saida', SAIDAS)
def test_foto_do_corpus_com_inteiros(saida):
    assert foto(saida, inteiras=True) == FOTOS_INTEIROS.get(saida), saida


def test_o_corpus_inteiro_leva_int():
    """Os numeros que a foto com inteiros guarda chegam como int, e o corpus de sempre como float: sem isso a foto
    nao separa 5 de 5.0."""
    cs = corpus_inteiro()
    r = cs['kerning_manual']['texto']['runs']
    assert type(r[0]['kerning']) is int and type(r[1]['tracking']) is int, r
    assert type(r[0]['corpo_espaco_texto']) is int and type(r[0]['entrelinha']) is int, r
    for nome in ('caixa_paragrafo', 'caixa_vazia'):
        assert all(type(v) is int for v in cs[nome]['texto']['box_bounds']), nome
    assert all(type(v) is int for v in cs['cr']['texto']['matriz'])
    assert type(_inteiros(LARGURA_EDITADA)) is int
    pos = posicoes(_entrada(cs['caixa_paragrafo']), inteiras=True)
    assert pos and all(p[0][0] == 0 and type(p[0][0]) is int and type(p[0][2]) is float for p in pos.values()), pos
    assert all(type(v) is float for v in corpus()['caixa_paragrafo']['texto']['box_bounds'])
    assert rt.linhas_da_camada(cs['caixa_vazia']['texto'])[0]['pedacos'] == []


def test_o_corpus_exercita_o_que_a_foto_guarda():
    """A foto da tela tem lista cheia, a passada de cor tem gradiente, e a caixa quebra e ancora nas bordas."""
    cs = corpus()
    assert edicao.caracteres_que_faltam('straße', FACE_SEM) == ['ß']
    assert edicao.caracteres_que_faltam('ﬁm', FACE_SEM) == ['ﬁ']
    assert derivado.caracteres_fora_da_face(_entrada(cs['small_caps']), FACES) == []
    assert derivado.caracteres_fora_da_face(_entrada(cs['ss_sem_face']), FACES) == ['ß']
    assert conferencia_do_editor(cs['small_caps']) == ('straße ﬁm', None)
    assert conferencia_do_editor(cs['small_caps'], sem_tinta=True) == ('straße ﬁm', None)
    assert conferencia_do_editor(cs['ss_sem_face'])[1] and conferencia_do_editor(cs['ss_sem_face'], True)[1]
    assert casamento.texto_do_trecho(cs['small_caps']['texto']['runs'][0]) == 'STRASSE FIM'
    passadas = _passadas(cs['paragrafos_mistos'])['passadas']
    assert any('linearGradient' in p[0] for p in _passadas(cs['kerning_manual'])['passadas'])
    assert all(isinstance(p, tuple) and len(p) == 3 for p in passadas)
    caixa = _caixa(cs['caixa_paragrafo'])
    assert caixa['eh_caixa'] and caixa['largura'] == 60.0 and caixa['quebras'], caixa
    assert caixa['origem'] == ({'start': 5.0, 'middle': 35.0, 'end': 65.0}, 24.0)
    svg = rt.montar_svg(_entrada(cs['caixa_paragrafo']), PARES, PREFIXO)[0]
    assert {'start', 'middle', 'end'} <= set(re.findall(r'text-anchor="(\w+)"', svg))
    for nome in ('small_caps', 'small_caps_misto', 'caixa_paragrafo_mista'):
        assert "'cpsp' 1" in rt.montar_svg(_entrada(cs[nome]), PARES, PREFIXO)[0], nome
        assert "'cpsp' 1" in medicao.montar([cs[nome]], _pares(cs[nome]), FACES, PREFIXO)[0], nome


# ------------------------------------------------------------------ o texto que cada lado desenha
def texto_da_medida(c):
    """As linhas da pagina de medida, com o texto de cada span."""
    doc, _plano = medicao.montar([c], _pares(c), FACES, PREFIXO)
    return [''.join(html.unescape(s) for s in re.findall(r'<span id="[^"]+" style="[^"]*">(.*?)</span>', ln))
            for ln in re.findall(r'<div class="l" id="[^"]+">(.*?)</div>', doc)]


def texto_do_render(c):
    svg, _spans, _cores = rt.montar_svg(_entrada(c), PARES, PREFIXO)
    return [t for _lid, t in _linhas_do_svg(svg)]


def texto_do_palco(c):
    face_de = {ps: (f['id'] if f else None) for ps, f in PARES.items()}.get
    return [''.join(t['texto'] for t in ln['trechos']) for ln in te._linhas(c['texto'], face_de) or [] if ln['trechos']]


def estilos(svg_ou_html, tag):
    return re.findall(r'<%s id="[^"]+" style="([^"]*)"' % tag, svg_ou_html)


SEM_DIVERGENCIA = ('ss_minuscula', 'ligadura_fi', 'crlf', 'cr', 'paragrafos_mistos', 'kerning_manual',
                   'espaco_sem_face', 'ss_sem_face', 'ligadura_sem_face', 'caixa_paragrafo', 'u200b', 'u200c',
                   'u200d', 'u00ad')


@pytest.mark.parametrize('nome', SEM_DIVERGENCIA)
def test_medida_palco_e_render_desenham_o_mesmo_texto(nome):
    """Fora da caixa alta, os tres lados tem as mesmas linhas, com os caracteres de formatacao incluidos."""
    c = corpus()[nome]
    assert texto_da_medida(c) == texto_do_render(c) == texto_do_palco(c), nome
    assert texto_do_render(c), nome


def _xfail(motivo, erro=AssertionError):
    return pytest.mark.xfail(strict=True, raises=erro, reason=motivo)


SS_MEDIDA = "ß na caixa alta: a medida mede 'SS' (str.upper) e o render desenha 'ß' (texto.desenho.caixa_alta " \
            "guarda o tamanho do texto)"
FI_MEDIDA = "ﬁ na caixa alta: a medida mede 'FI' (str.upper) e o render desenha 'ﬁ' (texto.desenho.caixa_alta " \
            "guarda o tamanho do texto)"


@pytest.mark.parametrize('nome', [
    pytest.param('ss_caixa_alta', marks=_xfail(SS_MEDIDA)),
    pytest.param('ligadura_fi_caixa_alta', marks=_xfail(FI_MEDIDA)),
    pytest.param('small_caps', marks=_xfail(SS_MEDIDA + '; ' + FI_MEDIDA + '; o mesmo em SMALL_CAPS')),
    pytest.param('small_caps_misto', marks=_xfail(SS_MEDIDA + '; o mesmo em SMALL_CAPS')),
    'caixa_paragrafo_mista',
])
def test_caixa_alta_medida_igual_ao_render(nome):
    c = corpus()[nome]
    assert texto_da_medida(c) == texto_do_render(c), nome


@pytest.mark.parametrize('nome', ['ss_caixa_alta', 'ligadura_fi_caixa_alta', 'small_caps', 'small_caps_misto',
                                  'caixa_paragrafo_mista'])
def test_caixa_alta_palco_igual_ao_render(nome):
    """O palco desenha o texto em maiusculas como o render, com o 'ß' e o 'ﬁ' mantidos (caixa_alta guarda o tamanho)."""
    c = corpus()[nome]
    assert texto_do_palco(c) == texto_do_render(c), nome


@pytest.mark.parametrize('nome', ['ss_caixa_alta', 'small_caps'])
@_xfail("ß e ﬁ na caixa alta: a tela confere 'SS' e 'FI' na face (caracteres_que_faltam com str.upper) e aceita "
        "a face sem 'ß' e sem 'ﬁ', que o render desenha")
def test_ss_caixa_alta_tela_confere_o_que_o_render_desenha(nome):
    """Os dois casos estao na face sem 'ß' e sem 'ﬁ'."""
    c = corpus()[nome]
    desenhados = ''.join(texto_do_render(c))
    faltam_no_render = [ch for ch in dict.fromkeys(desenhados)
                        if casamento.tem_tinta(ch) and not casamento.cobre(FACE_SEM, ord(ch))]
    assert 'ß' in faltam_no_render or 'ﬁ' in faltam_no_render
    assert derivado.caracteres_fora_da_face(_entrada(c), FACES) == faltam_no_render


@_xfail('controle solto (U+0007): a medida o tira da pagina e o render o desenha')
def test_controle_solto_medida_igual_ao_render():
    c = _camada(40, [_run('AB\x07CD')])
    assert texto_da_medida(c) == texto_do_render(c)


@_xfail('white-space:pre: o estilo do trecho no render leva, o da medida nao (a medida so o tem na classe da linha)')
def test_estilo_do_trecho_leva_white_space_pre_nos_dois():
    c = corpus()['paragrafos_mistos']
    doc, _plano = medicao.montar([c], _pares(c), FACES, PREFIXO)
    svg, _spans, _cores = rt.montar_svg(_entrada(c), PARES, PREFIXO)
    assert all('white-space:pre' in e for e in estilos(svg, 'tspan'))
    assert all('white-space:pre' in e for e in estilos(doc, 'span'))


@_xfail("peso_declarado: a medida le face['peso_declarado'] sem protecao e quebra sem a chave; o render usa 400",
        KeyError)
def test_face_sem_peso_declarado_tem_o_mesmo_peso_nos_dois():
    face = {k: v for k, v in FACE_SEM.items() if k != 'peso_declarado'}
    c = corpus()['cr']
    svg, _spans, _cores = rt.montar_svg(_entrada(c), {'Corpus-Regular': face}, PREFIXO)
    doc, _plano = medicao.montar([c], {'Corpus-Regular': face}, [face], PREFIXO)
    peso = re.compile(r'font-weight:(\d+)')
    assert {peso.search(e).group(1) for e in estilos(svg, 'tspan')} == {'400'}
    assert {peso.search(e).group(1) for e in estilos(doc, 'span')} == {'400'}
