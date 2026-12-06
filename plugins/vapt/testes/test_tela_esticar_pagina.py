# -*- coding: utf-8 -*-
"""0.20.0, item 7 (decisao 222): achatar e esticar um elemento na pagina (tela.js, tela.css, tela.html), no Chromium
sem janela. Spec do item 7, secao 7.3, com as emendas do Duda: sem Alt+seta (E3; o teclado continua como na 0.19.7) e
com "Voltar à proporção" (E4).

Criterios cobertos aqui:
  - o circulo (grafismo) escolhido tem os 4 cantos quadrados e as 4 barrinhas do meio das bordas; o titulo (texto),
    so os cantos; o grupo, so os 4 cantos da caixa do grupo;
  - as barrinhas aparecem so com o elemento grande o bastante na tela, e o zoom refaz as alcas sem escolher de novo;
  - no fio fino nenhuma barrinha aparece, e o clique no meio continua movendo;
  - cursores e forma das barrinhas, com a mesma cor do canto no claro e no escuro;
  - o arraste da barrinha grava um esticar do eixo dela, preso ao meio da borda oposta, com a previa ao vivo e o
    encaixe na proporcao;
  - o campo Tamanho continua proporcional, e a linha dos eixos (com "Voltar à proporção") diz a largura e a altura;
  - a barra nao muda de altura; os limites por eixo, com as frases; o + depois do esticar volta ao meio; o teclado
    nao muda (E3); o Desfazer; a recusa forjada; a Ajuda; o destino da copia entre familias.
A transformacao da peca leva sx e sy (frente B): a imagem esticada no palco (a caixa do <img>) acompanha o rotulo.

Com VAPT_FOTOS_ESTICAR apontando para uma pasta, o teste das fotos grava shots7-*.png nela (para olhar o palco)."""
import json
import os
import re
import time
from pathlib import Path

import pytest

import test_tela_galeria as tg
import test_tela_palco as tp
from test_tela_grupo import HORIZONTAIS, _limpar_rascunho, conteudo_grupo, job_grupo  # noqa: F401 - fixtures
from vapt.tela import edicao as te_ed
from vapt.tela import rascunho as tr

ALCA = 10  # numero-neutro: o lado do canto na tela (tela.js, ALCA)
AO_LONGO, ATRAVES = 3 * ALCA, 2 * ALCA  # numero-neutro: a regra do tamanho das barrinhas (tela.js)
# a folga do arredondamento do fator: o dono e vapt.tela.edicao, e a pagina a recebe na tabela da meta vapt-vocabulario
FOLGA_ESCALA = te_ed.FOLGA_ESCALA
TELA = (2048, 720)  # numero-neutro: a tela do Duda (decisao 157), como test_tela_grupo
SALVO = ('() => (document.documentElement.dataset.rascunho === "salvo" && '
         'document.documentElement.dataset.previa === "pronta") ? "1" : ""')
PRONTA = '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""'
APROXIME = 'Aproxime o palco para ver as barrinhas.'  # a mesma palavra da Ajuda e do CHANGELOG

# a caixa do rotulo na peca (px do formato: o estilo mais o canto do mundo, que anda quando o elemento passa da borda
# e o palco ganha a sangria), x, y, largura e altura, e o retangulo dele na tela
JS_ROTULO = '''i => { const r = document.querySelector('#palco .rotulo[data-elemento="' + i + '"]');
  const f = document.querySelector('#palco .quadro-fundo');
  const x0 = -parseFloat(f.style.left), y0 = -parseFloat(f.style.top);
  const b = r.getBoundingClientRect();
  return {mundo: [parseFloat(r.style.left) + x0, parseFloat(r.style.top) + y0, parseFloat(r.style.width),
                  parseFloat(r.style.height)], tela: [b.left, b.top, b.width, b.height]}; }'''
JS_K = '''() => { const t = /scale\\(([0-9.e-]+)\\)/.exec(document.querySelector('#palco .mundo').style.transform);
  return t ? parseFloat(t[1]) : 1; }'''
JS_ALCAS = '''() => Array.from(document.querySelectorAll('#palco .rotulo.selecionado .alca')).map(a => {
  const b = a.getBoundingClientRect(); const s = getComputedStyle(a);
  return {canto: a.dataset.canto, lateral: a.classList.contains('alca-lateral'), w: b.width, h: b.height,
          x: b.left + b.width / 2, y: b.top + b.height / 2, cursor: s.cursor, fundo: s.backgroundColor,
          borda: s.borderTopColor}; })'''
JS_LINHA = '''() => { const n = document.getElementById('ed-tamanho-eixos');
  const b = document.getElementById('ed-proporcao');
  return {texto: n.querySelector('.eixos-texto').textContent, visivel: getComputedStyle(n).visibility,
          botao: !b.hidden && getComputedStyle(b).display !== 'none'}; }'''
JS_MENSAGEM = '() => document.getElementById("ed-mensagem").textContent'
JS_PECA = '''i => { const p = document.querySelector('#palco .recorte[data-elemento="' + i + '"] .peca');
  const b = p.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }'''


# ------------------------------------------------------------------ 0.25.0: a folga e a reserva da escala
def test_folga_vem_da_tabela_e_a_reserva_da_escala_e_a_dos_limites():
    """A folga do arredondamento chega na tabela da meta vapt-vocabulario (decisao 232). O ESCALA_PADRAO continua no
    tela.js como reserva, para o estado sem escala_min ou escala_max, e e igual aos limites do Vapt."""
    from vapt.tela import vocabulario_da_pagina as vp
    js = (tp.PASTA_TELA / 'tela.js').read_text(encoding='utf-8')
    assert vp.da_pagina()['folga_escala'] == te_ed.FOLGA_ESCALA == 1e-4
    assert re.search(r'const FOLGA_ESCALA = V\.folga_escala;', js)
    m = re.search(r'const ESCALA_PADRAO = \[([0-9.e+-]+), ([0-9.e+-]+)\];', js)
    assert m, 'tela.js sem o ESCALA_PADRAO'
    assert (float(m.group(1)), float(m.group(2))) == te_ed.limites_da_escala()


# ------------------------------------------------------------------ 7.3.17 o destino da copia entre familias (antes da pagina do modulo: o Playwright sincrono
# nao abre dentro de outro)
def test_destino_da_copia_nao_mostra_a_linha_so_pela_copia(tmp_path):
    from playwright.sync_api import sync_playwright

    import test_copia_entre_familias_pagina as tcp
    import test_familia_diagonal as tfd
    import test_tela_edicao as tted
    import test_tela_familia_0100 as tf
    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    j = tcp._job_deitado(tmp_path)
    job, conteudo, g, el = j['job'], j['conteudo'], j['gid'], j['el']
    destino, origem = g['v1080x1350'], g['v1080x1920']
    circ = el['circulo']
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = tf._pagina(pw, srv)
        try:
            # na origem, o circulo esticado pela barrinha e
            tf._abrir_familia(pg, conteudo['estado'], origem)
            x, y = _ponto(pg, circ)
            pg.mouse.click(x, y)
            a = _alcas(pg)
            assert 'e' in a
            _arrastar(pg, a['e']['x'], a['e']['y'], 40, 0)  # numero-neutro: px de tela
            tted._esperar_salvo(pg)
            assert [e['acao'] for e in tcp._familia(job, origem)['edicoes']] == ['esticar']
            assert pg.evaluate(JS_LINHA)['texto'].startswith('Largura ')
            # no destino, a copia do layout: o circulo copiado e o novo 100%, sem a linha dos eixos
            tf._abrir_familia(pg, conteudo['estado'], destino)
            tcp._abrir_copiar(pg)
            tcp._responder(pg, 'sim')
            tp._esperar(pg, tcp.JS_COM_A_COPIA)
            tcp._caixas_paradas(pg)
            # a caixa copiada leva a marca do esticado (frente B, edicoes_da_copia)
            assert any(e['acao'] == 'caixa' and e['elemento'] == circ and e.get('esticado') is True
                       for e in tcp._familia(job, destino)['edicoes'])
            x, y = _ponto(pg, circ)
            pg.mouse.click(x, y)
            assert not pg.evaluate(JS_LINHA)['texto'].startswith('Largura ')
            # esticar ali faz a linha aparecer
            a = _alcas(pg)
            assert 'e' in a
            _arrastar(pg, a['e']['x'], a['e']['y'], 30, 0)  # numero-neutro: px de tela
            tted._esperar_salvo(pg)
            assert tcp._familia(job, destino)['edicoes'][-1]['acao'] == 'esticar'
            assert pg.evaluate(JS_LINHA)['texto'].startswith('Largura ')
            assert tfd  # o modulo da familia diagonal e usado pelo _job_deitado
        finally:
            nav.close()


# ------------------------------------------------------------------ a pagina, uma por modulo
@pytest.fixture(scope='module')
def tela(job_grupo, conteudo_grupo):  # noqa: F811 - as fixtures importadas de test_tela_grupo
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    job = job_grupo['job']
    _limpar_rascunho(job)
    estado = conteudo_grupo['estado']
    gid = next(g for g, f in conteudo_grupo['familias'].items() if 'h1' in f['formatos'])
    base = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    elementos = base['membros'][0]['palco']['elementos']
    titulo = next(e['id'] for e in elementos if e['funcao'] == 'titulo')
    garrafa, copo, circulo = job_grupo['grupo']
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo_grupo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo_grupo)) as srv, sync_playwright() as pw:
        nav, pg = tp._pagina_da_tela(pw, srv, *TELA)
        try:
            yield {'pg': pg, 'srv': srv, 'job': job, 'gid': gid, 'estado': estado, 'conteudo': conteudo_grupo,
                   'titulo': titulo, 'circulo': circulo, 'garrafa': garrafa, 'copo': copo,
                   'grupo': job_grupo['grupo']}
        finally:
            nav.close()
        contagem = dict(srv.contagem)
    _limpar_rascunho(job)
    assert contagem['proibido'] == 0 and contagem['csrf_recusado'] == 0


def _rascunho(t):
    arq = t['job'] / tr.ARQUIVO
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else None


def _edicoes(t):
    return (((_rascunho(t) or {}).get('familias') or {}).get(t['gid']) or {}).get('edicoes') or []


def _abrir(t, edicoes=None):
    """A pagina aberta de novo na familia do packshot, sem rascunho ou com as edicoes dadas gravadas direto no arquivo
    (o rascunho forjado; a primeira gravacao vem da propria pagina, para o arquivo ter os campos do servidor)."""
    pg, srv = t['pg'], t['srv']
    pg.set_viewport_size({'width': TELA[0], 'height': TELA[1]})
    pg.emulate_media(color_scheme='light')
    if edicoes is not None:
        if _rascunho(t) is None:
            _abrir(t)
            _escolher(t, t['circulo'])
            pg.keyboard.press('ArrowRight')
            tp._esperar(pg, SALVO)
        r = _rascunho(t)
        r['familias'][t['gid']]['edicoes'] = edicoes
        r['familias'][t['gid']]['confirmada'] = False
        r['familias'][t['gid']].pop('confirmacao', None)
        (t['job'] / tr.ARQUIVO).write_text(json.dumps(r), encoding='utf-8')
    else:
        _limpar_rascunho(t['job'])
    pg.goto(srv.url_pagina, wait_until='load')
    tp._esperar(pg, tp.JS_PRONTO)
    pg.evaluate('() => document.querySelector("#passos [data-passo=pecas]").click()')
    tp._esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
    tg._abrir(pg, t['estado'], 'h1')
    tp._esperar(pg, PRONTA)


def _ponto(pg, eid):
    import test_tela_grupo as tgr
    return tgr._ponto(pg, eid)


def _escolher(t, eid):
    pg = t['pg']
    x, y = _ponto(pg, eid)
    pg.mouse.click(x, y)
    assert pg.evaluate('() => Array.from(document.querySelectorAll("#palco .rotulo.selecionado"))'
                       '.map(r => r.dataset.elemento)') == [eid]


def _alcas(pg):
    return {a['canto']: a for a in pg.evaluate(JS_ALCAS)}


def _arrastar(pg, x, y, dx, dy, passos=6, antes_de_soltar=None):
    pg.mouse.move(x, y)
    pg.mouse.down()
    pg.mouse.move(x + dx, y + dy, steps=passos)
    lido = antes_de_soltar() if antes_de_soltar else None
    pg.mouse.up()
    return lido


def _puxar(t, canto, dx, dy=0, antes_de_soltar=None):
    """Puxa a alca do escolhido e espera a gravacao e a previa."""
    pg = t['pg']
    a = _alcas(pg)[canto]
    lido = _arrastar(pg, a['x'], a['y'], dx, dy, antes_de_soltar=antes_de_soltar)
    tp._esperar(pg, SALVO)
    return lido


def _xy(edicoes, eid):
    """O tamanho por eixo do elemento (vapt.tela.edicao.escalas_xy, a conta que a pagina espelha)."""
    return te_ed.escalas_xy(edicoes).get(eid, (1.0, 1.0))


def _foto(pg, nome, clip=None):
    pasta = os.environ.get('VAPT_FOTOS_ESTICAR')
    if not pasta:
        return
    Path(pasta).mkdir(parents=True, exist_ok=True)
    pg.wait_for_timeout(300)  # numero-neutro: ms, o fim das entradas animadas antes da foto
    pg.screenshot(path=str(Path(pasta) / ('shots7-%s.png' % nome)), clip=clip)


def _clip_do_rotulo(pg, eid, folga=60):
    r = pg.evaluate(JS_ROTULO, eid)['tela']
    return {'x': max(0, r[0] - folga), 'y': max(0, r[1] - folga), 'width': r[2] + 2 * folga,
            'height': r[3] + 2 * folga}


def _clip_da_barra(pg):
    b = pg.evaluate('() => { const r = document.getElementById("barra-edicao").getBoundingClientRect(); '
                    'return [r.left, r.top, r.width, r.height]; }')
    return {'x': b[0], 'y': b[1], 'width': b[2], 'height': b[3]}


# ------------------------------------------------------------------ 7.3.1 as alcas
def test_alcas_do_circulo_do_titulo_e_do_grupo(tela):
    t, pg = tela, tela['pg']
    _abrir(t)
    _escolher(t, t['circulo'])
    a = _alcas(pg)
    assert sorted(k for k, v in a.items() if not v['lateral']) == ['ne', 'nw', 'se', 'sw']
    assert sorted(k for k, v in a.items() if v['lateral']) == ['e', 'n', 's', 'w']
    _escolher(t, t['titulo'])
    a = _alcas(pg)
    assert sorted(a) == ['ne', 'nw', 'se', 'sw'] and not any(v['lateral'] for v in a.values())
    # o grupo: so os 4 cantos da caixa do grupo, nenhuma barrinha
    import test_tela_grupo as tgr
    pg.keyboard.press('Escape')
    for eid in t['grupo']:
        tgr._shift_clique(pg, eid)
    assert pg.evaluate('() => document.querySelectorAll("#palco .caixa-grupo .alca").length') == 4  # numero-neutro
    assert pg.evaluate('() => document.querySelectorAll("#palco .alca-lateral").length') == 0
    assert pg.evaluate(JS_LINHA)['visivel'] == 'hidden'
    assert _edicoes(t) == []


# ------------------------------------------------------------------ 7.3.2 a regra do tamanho, em dois zooms
def _confere_regra(pg, eid):
    r = pg.evaluate(JS_ROTULO, eid)
    k = pg.evaluate(JS_K)
    w, h = r['mundo'][2] * k, r['mundo'][3] * k
    a = _alcas(pg)
    laterais = sorted(c for c, v in a.items() if v['lateral'])
    esperado = (['n', 's'] if w >= AO_LONGO and h >= ATRAVES else []) + \
        (['e', 'w'] if h >= AO_LONGO and w >= ATRAVES else [])
    assert laterais == sorted(esperado), (eid, w, h, laterais)
    for c in ('nw', 'ne', 'sw', 'se'):
        assert a[c]['w'] == pytest.approx(ALCA, abs=0.5) and a[c]['h'] == pytest.approx(ALCA, abs=0.5), (c, k)
    return laterais


def test_regra_do_tamanho_das_barrinhas_em_dois_zooms(tela):
    t, pg = tela, tela['pg']
    _abrir(t)
    for eid in (t['circulo'], t['garrafa'], t['copo']):
        _escolher(t, eid)
        assert len(_confere_regra(pg, eid)) == 4, eid
    # afastar sem escolher de novo: as alcas sao refeitas com a escala nova (ajustar chama marcarSelecao)
    vistas = []
    for _ in range(8):  # numero-neutro: cliques de Afastar, ate o copo perder barrinha
        pg.evaluate('() => document.getElementById("afastar").click()')
        pg.wait_for_timeout(50)  # numero-neutro: ms
        vistas.append(_confere_regra(pg, t['copo']))
        if len(vistas[-1]) < 4:
            break
    assert len(vistas[-1]) < 4, vistas
    # a linha dos eixos pede para aproximar (o copo estica, nao tem esticar e falta barrinha)
    assert pg.evaluate(JS_LINHA) == {'texto': APROXIME, 'visivel': 'visible', 'botao': False}
    # aproximar de volta: as barrinhas voltam, sem escolher de novo
    for _ in range(len(vistas)):
        pg.evaluate('() => document.getElementById("aproximar").click()')
        pg.wait_for_timeout(50)  # numero-neutro: ms
    assert len(_confere_regra(pg, t['copo'])) == 4
    assert pg.evaluate(JS_LINHA)['visivel'] == 'hidden'
    assert _edicoes(t) == []


# ------------------------------------------------------------------ 7.3.3 o fio fino
def test_fio_fino_nao_tem_barrinha_e_o_meio_move(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t, [{'elemento': circ, 'acao': 'esticar', 'fator_x': 1, 'fator_y': 0.25, 'fx': 0.5, 'fy': 0.5}])
    _escolher(t, circ)
    # afasta ate a altura na tela ficar abaixo de 2*ALCA
    for _ in range(10):  # numero-neutro: cliques de Afastar
        r = pg.evaluate(JS_ROTULO, circ)
        if r['mundo'][3] * pg.evaluate(JS_K) < ATRAVES:
            break
        pg.evaluate('() => document.getElementById("afastar").click()')
        pg.wait_for_timeout(50)  # numero-neutro: ms
    r = pg.evaluate(JS_ROTULO, circ)
    assert r['mundo'][3] * pg.evaluate(JS_K) < ATRAVES
    assert pg.evaluate('() => document.querySelectorAll("#palco .alca-lateral").length') == 0
    # a linha mostra a largura e a altura: o esticar vale
    linha = pg.evaluate(JS_LINHA)
    assert linha['texto'] == 'Largura 100% · Altura 25%' and linha['visivel'] == 'visible' and linha['botao']
    # o arraste no meio do fio move
    n = len(_edicoes(t))
    x, y = r['tela'][0] + r['tela'][2] / 2, r['tela'][1] + r['tela'][3] / 2
    _arrastar(pg, x, y, 30, 0)
    tp._esperar(pg, SALVO)
    eds = _edicoes(t)
    assert len(eds) == n + 1 and eds[-1]['acao'] == 'mover' and eds[-1]['elemento'] == circ


# ------------------------------------------------------------------ 7.3.4 cursores e forma
def test_cursores_forma_e_cor_das_barrinhas(tela):
    t, pg = tela, tela['pg']
    _abrir(t)
    for tema in ('light', 'dark'):
        pg.emulate_media(color_scheme=tema)
        _escolher(t, t['circulo'])
        a = _alcas(pg)
        assert a['n']['cursor'] == 'ns-resize' and a['s']['cursor'] == 'ns-resize'
        assert a['e']['cursor'] == 'ew-resize' and a['w']['cursor'] == 'ew-resize'
        assert a['n']['w'] > a['n']['h'] and a['s']['w'] > a['s']['h']
        assert a['e']['h'] > a['e']['w'] and a['w']['h'] > a['w']['w']
        assert a['nw']['w'] == pytest.approx(a['nw']['h'], abs=0.01)
        for c in ('n', 's', 'e', 'w'):
            assert (a[c]['fundo'], a[c]['borda']) == (a['nw']['fundo'], a['nw']['borda']), (tema, c)
    pg.emulate_media(color_scheme='light')


# ------------------------------------------------------------------ 7.3.5 e 7.3.6 o arraste da barrinha e
def test_arrastar_a_barrinha_e_grava_o_esticar(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    antes = pg.evaluate(JS_ROTULO, circ)
    k = pg.evaluate(JS_K)

    def durante():
        return pg.evaluate('''i => ({
          recorte: Array.from(document.querySelectorAll('#palco .recorte[data-elemento="' + i + '"]'))
            .map(n => n.style.transform),
          rotulo: document.querySelector('#palco .rotulo[data-elemento="' + i + '"]').style.transform,
          linha: document.querySelector('#ed-tamanho-eixos .eixos-texto').textContent})''', circ)
    vivo = _puxar(t, 'e', 60, antes_de_soltar=durante)  # numero-neutro: px de tela para a direita
    # 7.3.6: durante o arraste, o recorte estica com dois valores e o rotulo nao tem transform
    assert vivo['recorte'] and all(re.fullmatch(r'scale\([0-9.]+, 1\)', s) for s in vivo['recorte']), vivo
    assert vivo['rotulo'] in ('', 'none'), vivo
    assert vivo['linha'].startswith('Largura ') and vivo['linha'].endswith('· Altura 100%'), vivo
    eds = _edicoes(t)
    assert len(eds) == 1
    e = eds[0]
    assert {k_: e[k_] for k_ in ('elemento', 'acao', 'fator_y', 'fx', 'fy')} == {
        'elemento': circ, 'acao': 'esticar', 'fator_y': 1, 'fx': 0, 'fy': 0.5}
    assert e['fator_x'] == pytest.approx((antes['mundo'][2] + 60 / k) / antes['mundo'][2], abs=1e-3)
    # depois da previa: o rotulo mais largo, com a mesma altura, o mesmo topo e a mesma esquerda (+-0,5 px da tela,
    # contados na peca: o circulo passa da borda direita, e o palco ganha a sangria e anda na tela)
    depois = pg.evaluate(JS_ROTULO, circ)
    tol = 0.5 / k  # numero-neutro: meio px da tela
    assert depois['mundo'][2] == pytest.approx(antes['mundo'][2] * e['fator_x'], abs=tol)
    assert depois['tela'][2] == pytest.approx(antes['tela'][2] + 60, abs=1.0)
    assert depois['mundo'][3] == pytest.approx(antes['mundo'][3], abs=tol)
    assert depois['mundo'][0] == pytest.approx(antes['mundo'][0], abs=tol)
    assert depois['mundo'][1] == pytest.approx(antes['mundo'][1], abs=tol)
    _foto(pg, 'depois-arraste-e', _clip_do_rotulo(pg, circ, 120))
    assert pg.evaluate(JS_MENSAGEM).startswith('A largura ficou em ')


def test_a_imagem_da_peca_estica_com_o_rotulo(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    _puxar(t, 'e', 60)  # numero-neutro: px de tela
    rot = pg.evaluate(JS_ROTULO, circ)['tela']
    assert pg.evaluate(JS_PECA, circ) == pytest.approx(rot, abs=1.0)


# ------------------------------------------------------------------ 7.3.7 o encaixe na proporcao
def test_arraste_encaixa_na_proporcao(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t, [{'elemento': circ, 'acao': 'esticar', 'fator_x': 1.3, 'fator_y': 1, 'fx': 0, 'fy': 0.5}])
    _escolher(t, circ)
    r = pg.evaluate(JS_ROTULO, circ)['tela']
    alvo = r[3] - r[2] + 3  # numero-neutro: px de tela, a menos de 6 px do ponto em que largura e altura se igualam
    vivo = _puxar(t, 'e', alvo, antes_de_soltar=lambda: pg.evaluate(JS_LINHA)['texto'])
    assert vivo == 'Na proporção'
    eds = _edicoes(t)
    assert eds[-1]['acao'] == 'esticar' and eds[-1]['fator_y'] == 1
    sx, sy = _xy(eds, circ)
    assert sx == pytest.approx(sy, rel=FOLGA_ESCALA)
    assert pg.evaluate(JS_LINHA)['visivel'] == 'hidden'


# ------------------------------------------------------------------ 7.3.8 o campo e a linha
def test_campo_tamanho_e_linha_dos_eixos(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    assert pg.evaluate(JS_LINHA) == {'texto': '', 'visivel': 'hidden', 'botao': False}
    _puxar(t, 'e', 40)  # numero-neutro: px de tela
    assert pg.evaluate('() => document.getElementById("ed-tamanho").value') == '100'
    linha = pg.evaluate(JS_LINHA)
    assert re.fullmatch(r'Largura 1\d\d(,\d)?% · Altura 100%', linha['texto']), linha
    assert linha['visivel'] == 'visible' and linha['botao']
    _foto(pg, 'linha-eixos-com-botao', _clip_da_barra(pg))
    # digitar 200: um escalar com fator 2, e a deformacao fica
    pg.fill('#ed-tamanho', '200')
    pg.press('#ed-tamanho', 'Enter')
    tp._esperar(pg, SALVO)
    eds = _edicoes(t)
    assert eds[-1]['acao'] == 'escalar' and eds[-1]['fator'] == 2
    linha = pg.evaluate(JS_LINHA)
    assert linha['texto'].endswith('· Altura 200%') and linha['botao']
    # largura 200% e depois altura 200%: o campo mostra 100 e a linha, os dois eixos, sem o botao
    _abrir(t, [{'elemento': circ, 'acao': 'esticar', 'fator_x': 2, 'fator_y': 1, 'fx': 0, 'fy': 0.5},
               {'elemento': circ, 'acao': 'esticar', 'fator_x': 1, 'fator_y': 2, 'fx': 0.5, 'fy': 0}])
    _escolher(t, circ)
    assert pg.evaluate('() => document.getElementById("ed-tamanho").value') == '100'
    assert pg.evaluate(JS_LINHA) == {'texto': 'Largura 200% · Altura 200%', 'visivel': 'visible', 'botao': False}
    # num elemento sem esticar, a linha fica vazia
    _escolher(t, t['garrafa'])
    assert pg.evaluate(JS_LINHA) == {'texto': '', 'visivel': 'hidden', 'botao': False}


# ------------------------------------------------------------------ 7.3.9 Voltar a proporcao
def test_voltar_a_proporcao(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    antes = pg.evaluate(JS_ROTULO, circ)
    _puxar(t, 'e', 0.2 * antes['tela'][2])  # numero-neutro: a largura a 120%
    _puxar(t, 'e', 10)  # numero-neutro: px de tela, um segundo esticar da largura
    eds = _edicoes(t)
    assert [e['acao'] for e in eds] == ['esticar', 'esticar']
    pg.evaluate('() => document.getElementById("ed-proporcao").click()')
    tp._esperar(pg, SALVO)
    eds = _edicoes(t)
    assert len(eds) == 3
    e = eds[-1]
    assert e['acao'] == 'esticar' and e['fator_y'] == 1 and (e['fx'], e['fy']) == (0, 0.5)
    sx, sy = _xy(eds, circ)
    assert sx == pytest.approx(sy, rel=FOLGA_ESCALA) and sy == 1
    depois = pg.evaluate(JS_ROTULO, circ)
    tol = 0.5 / pg.evaluate(JS_K)  # numero-neutro: meio px da tela, contado na peca
    assert depois['mundo'][0] == pytest.approx(antes['mundo'][0], abs=tol)
    assert depois['mundo'][2] == pytest.approx(antes['mundo'][2], abs=tol)
    assert pg.evaluate(JS_LINHA)['visivel'] == 'hidden'
    # a frase diz de que e o numero, como as outras frases de tamanho
    assert pg.evaluate(JS_MENSAGEM).startswith('A largura e a altura ficaram iguais, em 100%, em todos os arquivos '
                                               'desta família. 100% é o tamanho antes das suas edições.')


def test_voltar_a_proporcao_a_peca_fica_com_a_borda_parada(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    peca = pg.evaluate(JS_PECA, circ)
    _puxar(t, 'e', 0.2 * pg.evaluate(JS_ROTULO, circ)['tela'][2])  # numero-neutro: a largura a 120%
    esticada = pg.evaluate(JS_PECA, circ)
    assert esticada[0] == pytest.approx(peca[0], abs=0.5) and esticada[3] == pytest.approx(peca[3], abs=0.5)
    assert esticada[2] == pytest.approx(1.2 * peca[2], abs=1.0)


# ------------------------------------------------------------------ 7.3.10 a altura da barra
def test_altura_da_barra_nao_muda(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    altura = '() => document.getElementById("barra-edicao").getBoundingClientRect().height'
    palco = '() => { const r = document.getElementById("palco").getBoundingClientRect(); return [r.top, r.height]; }'
    for largura in (1280, 1920):
        _abrir(t, [{'elemento': circ, 'acao': 'esticar', 'fator_x': 1.2, 'fator_y': 1, 'fx': 0, 'fy': 0.5}])
        pg.set_viewport_size({'width': largura, 'height': TELA[1]})
        pg.wait_for_timeout(300)  # numero-neutro: ms, o reajuste da janela
        pg.keyboard.press('Escape')
        medidas = [(pg.evaluate(altura), pg.evaluate(palco))]
        _escolher(t, t['titulo'])
        medidas.append((pg.evaluate(altura), pg.evaluate(palco)))
        _escolher(t, circ)
        assert pg.evaluate(JS_LINHA)['botao']
        medidas.append((pg.evaluate(altura), pg.evaluate(palco)))
        _escolher(t, t['garrafa'])
        medidas.append((pg.evaluate(altura), pg.evaluate(palco)))
        for h, p in medidas[1:]:
            assert h == pytest.approx(medidas[0][0], abs=0.5), (largura, medidas)
            assert p == pytest.approx(medidas[0][1], abs=0.5), (largura, medidas)
    pg.set_viewport_size({'width': TELA[0], 'height': TELA[1]})


# ------------------------------------------------------------------ 7.3.11 os limites por eixo
def test_limites_por_eixo(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    # afasta ate o circulo ficar pequeno o bastante para o arraste passar de 1000%, ainda com as barrinhas e e w
    for _ in range(10):  # numero-neutro: cliques de Afastar
        if pg.evaluate(JS_ROTULO, circ)['tela'][2] < 60:  # numero-neutro: px de tela
            break
        pg.evaluate('() => document.getElementById("afastar").click()')
        pg.wait_for_timeout(50)  # numero-neutro: ms
    assert 'e' in _alcas(pg)
    w = pg.evaluate(JS_ROTULO, circ)['tela'][2]
    _puxar(t, 'e', 11 * w)  # numero-neutro: alem de 1000%
    eds = _edicoes(t)
    assert eds[-1]['acao'] == 'esticar' and eds[-1]['fator_x'] == 10 and eds[-1]['fator_y'] == 1
    assert pg.evaluate(JS_MENSAGEM).startswith('A largura chegou a 1000%, o máximo.')
    # com a largura no teto, Aumentar fica desligado e diz por que
    assert pg.evaluate('() => document.getElementById("ed-aumentar").disabled') is True
    assert pg.evaluate('() => document.getElementById("ed-aumentar").title').startswith('A largura já está em 1000%')
    # os dois eixos a 0,3: 2000 no Tamanho e aceito (cada eixo fica em 600%)
    _abrir(t, [{'elemento': circ, 'acao': 'esticar', 'fator_x': 0.3, 'fator_y': 0.3, 'fx': 0.5, 'fy': 0.5}])
    _escolher(t, circ)
    pg.fill('#ed-tamanho', '2000')
    pg.press('#ed-tamanho', 'Enter')
    tp._esperar(pg, SALVO)
    eds = _edicoes(t)
    assert eds[-1]['acao'] == 'escalar' and eds[-1]['fator'] == 20
    # o numero que leva a largura acima de 1000%: a frase diz o eixo e a faixa do Tamanho aqui
    pg.fill('#ed-tamanho', '4000')
    pg.press('#ed-tamanho', 'Enter')
    assert pg.evaluate(JS_MENSAGEM) == ('Com esse número, a largura passaria de 1000%. Aqui o Tamanho vai de 83,3% a '
                                        '3333,3%.')
    assert pg.evaluate('() => document.getElementById("ed-tamanho").getAttribute("aria-invalid")') == 'true'
    assert len(_edicoes(t)) == len(eds)
    # depois de um Diminuir, o numero que o campo mostra e aceito de volta
    pg.keyboard.press('Escape')
    pg.evaluate('() => document.getElementById("ed-diminuir").click()')
    tp._esperar(pg, SALVO)
    n = len(_edicoes(t))
    valor = pg.evaluate('() => document.getElementById("ed-tamanho").value')
    pg.fill('#ed-tamanho', valor)
    pg.press('#ed-tamanho', 'Enter')
    assert pg.evaluate('() => document.getElementById("ed-tamanho").getAttribute("aria-invalid")') is None
    assert len(_edicoes(t)) == n


def test_grupo_com_um_esticado_confere_cada_eixo_no_numero_digitado(tela):
    """O grupo do mesmo tamanho por igual (o campo mostra 100) com um membro esticado: o numero digitado que leva a
    largura do esticado acima de 1000% e recusado pela pagina, como o Vapt recusa (escala_fora por eixo). Antes, a
    pagina deixava passar, e a previa e o rascunho davam erro."""
    t, pg = tela, tela['pg']
    import test_tela_grupo as tgr
    circ, gar = t['circulo'], t['garrafa']
    _abrir(t, [{'elemento': circ, 'acao': 'esticar', 'fator_x': 1.5, 'fator_y': 1, 'fx': 0.5, 'fy': 0.5}])
    _escolher(t, circ)
    tgr._shift_clique(pg, gar)
    assert pg.evaluate(tgr.JS_ESCOLHIDOS) == sorted([circ, gar])
    assert pg.evaluate('() => document.getElementById("ed-tamanho").value') == '100'
    antes = list(_edicoes(t))
    # 900% leva a largura do circulo a 1350%: o Vapt recusa
    assert te_ed.escala_fora(antes + [{'elemento': gar, 'elementos': [gar, circ], 'acao': 'escalar', 'fator': 9}],
                             antes) == [circ]
    pg.fill('#ed-tamanho', '900')
    pg.press('#ed-tamanho', 'Enter')
    assert pg.evaluate('() => document.getElementById("ed-tamanho").getAttribute("aria-invalid")') == 'true'
    assert pg.evaluate(JS_MENSAGEM) == ('Com esse número, um dos elementos escolhidos passaria do limite. Aqui o '
                                        'Tamanho vai de 25% a 666,7%.')
    pg.wait_for_timeout(1500)  # numero-neutro: ms, o tempo de uma previa que nao deve sair
    assert pg.evaluate('() => document.documentElement.dataset.previa') != 'erro'
    assert _edicoes(t) == antes
    # dentro da faixa do eixo, o grupo continua mudando por igual
    pg.fill('#ed-tamanho', '600')
    pg.press('#ed-tamanho', 'Enter')
    tp._esperar(pg, SALVO)
    eds = _edicoes(t)
    assert len(eds) == len(antes) + 1 and eds[-1]['acao'] == 'escalar' and eds[-1]['fator'] == 6
    assert sorted(eds[-1]['elementos']) == sorted([circ, gar])
    assert pg.evaluate('() => document.documentElement.dataset.previa') != 'erro'


# ------------------------------------------------------------------ 7.3.12 o + depois do esticar
def test_mais_depois_do_esticar_cresce_em_volta_do_meio(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    _puxar(t, 'e', 40)  # numero-neutro: px de tela
    pg.evaluate('i => document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\').focus()', circ)
    pg.keyboard.press('+')
    tp._esperar(pg, SALVO)
    e = _edicoes(t)[-1]
    # o circulo nao chega a borda da peca: o ponto fixo e o meio (sem fx e fy)
    assert e['acao'] == 'escalar' and 'fx' not in e and 'fy' not in e


# ------------------------------------------------------------------ 7.3.13 o teclado (E3: como na 0.19.7)
def test_teclado_continua_movendo(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    url = pg.url
    for tecla, passo in (('Alt+ArrowRight', 1), ('ArrowRight', 1), ('Shift+ArrowRight', 10), ('Alt+Shift+ArrowRight', 10)):
        n = len(_edicoes(t))
        time.sleep(0.9)  # numero-neutro: s, mais que a juncao das setas (tela.js, JUNTAR_TECLAS_MS)
        pg.evaluate('i => document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\').focus()', circ)
        pg.keyboard.press(tecla)
        tp._esperar(pg, SALVO)
        eds = _edicoes(t)
        assert len(eds) == n + 1 and eds[-1]['acao'] == 'mover' and eds[-1]['elemento'] == circ, (tecla, eds)
        assert eds[-1]['dx'] > 0 and eds[-1]['dy'] == 0
        assert eds[-1]['dx'] == pytest.approx(passo / 880, abs=2e-6), tecla  # numero-neutro: o h3 tem 880 px
    assert pg.url == url
    assert not [e for e in _edicoes(t) if e['acao'] == 'esticar']


# ------------------------------------------------------------------ 7.3.14 Desfazer
def test_desfazer_tira_o_esticar(tela):
    t, pg = tela, tela['pg']
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    antes = pg.evaluate(JS_ROTULO, circ)['mundo']
    _puxar(t, 'e', 50)  # numero-neutro: px de tela
    assert pg.evaluate(JS_ROTULO, circ)['mundo'] != pytest.approx(antes, abs=0.01)
    pg.evaluate('() => document.getElementById("ed-desfazer").click()')
    tp._esperar(pg, SALVO)
    assert _edicoes(t) == []
    assert pg.evaluate(JS_ROTULO, circ)['mundo'] == pytest.approx(antes, abs=0.01)


# ------------------------------------------------------------------ 7.3.15 a recusa forjada
def test_esticar_forjado_do_titulo_sai_com_a_frase(tela):
    t, pg = tela, tela['pg']
    _abrir(t, [{'elemento': t['titulo'], 'acao': 'esticar', 'fator_x': 1.5, 'fator_y': 1, 'fx': 0, 'fy': 0.5}])
    tp._esperar(pg, SALVO)
    assert not [e for e in _edicoes(t) if e['acao'] == 'esticar']
    assert pg.evaluate(JS_MENSAGEM) == te_ed.TEXTO_ESTICAR_TEXTO
    assert t['estado']['edicao']['esticar']['frases'][t['titulo']] == te_ed.TEXTO_ESTICAR_TEXTO


# ------------------------------------------------------------------ 7.3.16 a Ajuda
def test_ajuda_fala_da_barrinha():
    texto = (tp.PASTA_TELA / 'tela.html').read_text(encoding='utf-8')
    ajuda = texto[texto.index('id="ed-ajuda-painel"'):texto.index('id="ed-ajuda-fechar"')]
    assert 'meio de uma borda' in ajuda and 'aproxime o palco' in ajuda and 'novo 100%' in ajuda
    assert 'Voltar à proporção' in ajuda
    assert 'Alt' not in ajuda  # E3: o teclado nao achata nem estica
    # o botao fica na linha do "Escolhido:", ao lado de "Como editar" (nao embaixo do Tamanho)
    assert 'embaixo do Tamanho' not in ajuda and 'linha do Escolhido' in ajuda
    # E1 e E2: o icone de CTA e o elemento sem funcao tambem ficam sem barrinha, e a Ajuda diz (a pagina nao mostra a
    # frase do servidor: o elemento so fica sem barrinha)
    assert 'ícone de CTA' in ajuda and 'passo 2' in ajuda
    changelog = (tp.RAIZ_PLUGIN.parent.parent / 'CHANGELOG.md').read_text(encoding='utf-8')
    entrada = changelog[changelog.index('## 0.20.0'):changelog.index('## 0.19.7')]
    assert 'ícone de CTA' in entrada and 'passo 2' in entrada


# ------------------------------------------------------------------ as fotos do palco (com VAPT_FOTOS_ESTICAR)
def test_fotos_do_palco(tela):
    t, pg = tela, tela['pg']
    if not os.environ.get('VAPT_FOTOS_ESTICAR'):
        pytest.skip('sem VAPT_FOTOS_ESTICAR')
    circ = t['circulo']
    _abrir(t)
    _escolher(t, circ)
    _foto(pg, 'circulo-alcas', _clip_do_rotulo(pg, circ, 120))
    clip = _clip_do_rotulo(pg, circ, 160)
    clip['width'] += 120
    _puxar(t, 'e', 90, antes_de_soltar=lambda: _foto(pg, 'durante-arraste', clip))  # numero-neutro: px de tela
    _foto(pg, 'depois-arraste', clip)
    _foto(pg, 'barra-linha-eixos', _clip_da_barra(pg))
    _foto(pg, 'tela-inteira')
