# -*- coding: utf-8 -*-
"""F1 da critica da tela (10/12/2026), Familias confiaveis, escrita antes do codigo. O passo 4 mostra o que o DA
escolheu e o que esta acontecendo:
  - 4.2: a miniatura do cartao da familia mostra a versao escolhida, como o palco; sem escolha, a mesma regra do palco
    (a primeira que nao pede ajuste, e so entao a primeira);
  - 4.3: com a familia confirmada, o cartao leva o selo "Confirmada" e a galeria diz a versao confirmada. Trocar de
    versao tira a confirmacao (tela.js, escolherNoRascunho), e o cartao e a nota voltam;
  - T5: a aba das Familias diz quantas estao confirmadas, sobre o total;
  - 4.7: o palco abre com os nomes desligados; a etiqueta aparece no elemento sob o mouse e no escolhido;
  - 4.4: o palco diz que monta a previa, avisa quando demora e diz quando ela nao veio, com "Tentar de novo";
  - 4.1: o "Ajustar" enquadra a peca, e nao o que passa da borda; "Ver o que passa da borda" volta a mostrar tudo.
So a pagina muda; o estado servido fica igual. Tudo sintetico: o job da galeria (apoio.galeria)."""
import copy

import pytest

from apoio import job as ajob
from apoio import pagina as apag
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts

JANELA = (1440, 900)  # numero-neutro: a janela do teste, em px
NOTA_CONFIRMADA = 'Versão %d confirmada. Trocar de versão pede nova confirmação.'
NOTA_ESCOLHA = 'Escolha uma versão para começar. A escolha fica salva no rascunho.'
JS_PRONTO_PALCO = '() => document.getElementById("palco").dataset.pronto || ""'


@pytest.fixture(scope='module')
def conteudo(job_galeria):
    return te.montar(job_galeria)


def _grupo_com_galeria(estado):
    for o in estado['orientacoes']:
        for g in o['grupos']:
            if g.get('arquivo_de_edicao') == 'vertical2':
                return o, g
    raise AssertionError('vertical2')


def _cartao(pg, gid, seletor):
    return pg.evaluate('([g, s]) => { const b = document.querySelector(\'#composicoes [data-grupo="\' + g + \'"]\');'
                       ' const n = b && b.querySelector(s); return n ? n.textContent : null; }', [gid, seletor])


def _variante_do_cartao(pg, gid):
    return pg.evaluate('g => { const m = document.querySelector(\'#composicoes [data-grupo="\' + g + \'"] .mini-palco\');'
                       ' return m ? (m.dataset.variante || "") : null; }', gid)


def _aba_familias(pg):
    return pg.evaluate('() => document.querySelector(\'#passos [data-passo="pecas"]\').textContent.trim()')


def _clicar_versao(pg, n):
    pg.evaluate('n => document.querySelector("#variantes [role=tab]:nth-child(" + n + ")").click()', n)
    apag.esperar(pg, JS_PRONTO_PALCO)
    apag.rede_ociosa(pg)


def test_cartao_e_aba_seguem_a_versao_escolhida_e_a_confirmacao(job_galeria, conteudo):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    ajob.limpar_rascunho(job_galeria)
    estado = conteudo['estado']
    total = len([g for o in estado['orientacoes'] for g in o['grupos']])
    _o, g = _grupo_com_galeria(estado)
    vs = conteudo['previas']['vertical2']['galeria']['variantes']
    assert len(vs) >= 3
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job_galeria, modo_teste=True,
                         atos=ta.atos_do_job(job_galeria, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            p = apag.Pagina.abrir(nav, srv, janela=JANELA)
            pg = p.pg
            apag.abrir(pg, estado, 'vertical2')
            # T5: as confirmadas sobre o total (o job da galeria ja abre com uma familia confirmada pelo servidor)
            n0 = int(_aba_familias(pg).split()[1])
            assert _aba_familias(pg) == 'Famílias %d de %d' % (n0, total), _aba_familias(pg)
            # 4.2: sem escolha, o cartao mostra a versao que o palco mostra
            assert _variante_do_cartao(pg, g['id']) == apag.variante_no_palco(pg)
            # 4.2: a versao 3 escolhida vai ao cartao
            _clicar_versao(pg, 3)
            assert apag.variante_no_palco(pg) == vs[2]['id']
            apag.ate_que(pg, lambda: _variante_do_cartao(pg, g['id']) == vs[2]['id'])
            assert _cartao(pg, g['id'], '.mini-selo') == 'Versões para escolher'
            # 4.3: confirmada, o cartao, a nota da galeria e a aba mudam
            apag.esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"')
            apag.clicar(pg, '#confirmar-familia')
            apag.confirmar_dialogo(pg)
            apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')
            apag.ate_que(pg, lambda: _cartao(pg, g['id'], '.mini-selo') == 'Confirmada')
            assert pg.evaluate('g => document.querySelector(\'#composicoes [data-grupo="\' + g + \'"] .mini-selo\')'
                               '.classList.contains("selo-confirmada")', g['id'])
            assert pg.evaluate('() => document.getElementById("nota-galeria").textContent') == \
                NOTA_CONFIRMADA % vs[2]['ordem']
            assert _aba_familias(pg) == 'Famílias %d de %d' % (n0 + 1, total), _aba_familias(pg)
            assert _variante_do_cartao(pg, g['id']) == vs[2]['id']
            # trocar de versao tira a confirmacao: tudo volta
            _clicar_versao(pg, 1)
            apag.ate_que(pg, lambda: _cartao(pg, g['id'], '.mini-selo') == 'Versões para escolher')
            assert pg.evaluate('() => document.getElementById("nota-galeria").textContent') == NOTA_ESCOLHA
            assert _aba_familias(pg) == 'Famílias %d de %d' % (n0, total)
            apag.ate_que(pg, lambda: _variante_do_cartao(pg, g['id']) == vs[0]['id'])
            texto = pg.evaluate(apag.JS_TEXTO_DA_MOLDURA)
            assert not apag.IDENTIFICADOR.findall(texto), apag.IDENTIFICADOR.findall(texto)
            p.ctx.close()
        finally:
            nav.close()
    ajob.limpar_rascunho(job_galeria)


def test_cartao_sem_escolha_usa_a_regra_do_palco(conteudo):
    """4.2: a primeira versao pede ajuste e a segunda nao: o palco abre na segunda, e o cartao tambem."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    c = copy.deepcopy(conteudo)
    vs = c['previas']['vertical2']['galeria']['variantes']
    for v in vs:
        v['avisos'], v['falhas'] = [], []
    vs[0]['falhas'] = [{'codigo': 'distancia_menor_que_na_mestre', 'texto': 'O título e o texto ficam perto.'}]
    _o, g = _grupo_com_galeria(c['estado'])
    navegador.apontar_playwright()
    with ts.ServidorTela(c) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, *JANELA)
        try:
            apag.abrir(pg, c['estado'], 'vertical2')
            assert apag.variante_no_palco(pg) == vs[1]['id']
            apag.ate_que(pg, lambda: _variante_do_cartao(pg, g['id']) == vs[1]['id'])
        finally:
            nav.close()


def test_nomes_desligados_na_abertura_e_etiqueta_no_mouse_e_no_escolhido(job_galeria, conteudo):
    """4.7, na tela que edita: so nela o palco responde ao mouse."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    ajob.limpar_rascunho(job_galeria)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job_galeria, modo_teste=True,
                         atos=ta.atos_do_job(job_galeria, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, *JANELA)
        try:
            apag.abrir(pg, conteudo['estado'], 'mesma')
            assert pg.evaluate('() => document.getElementById("ver-nomes").getAttribute("aria-pressed")') == 'false'
            assert pg.evaluate('() => document.getElementById("palco").classList.contains("sem-nomes")')
            visiveis = '() => Array.from(document.querySelectorAll("#palco .rotulo")).filter(r => { ' \
                       'const e = r.querySelector(".etiqueta"); return e && getComputedStyle(e).visibility !== "hidden"; })' \
                       '.map(r => r.dataset.elemento)'
            assert pg.evaluate(visiveis) == []
            ids = pg.evaluate('() => Array.from(document.querySelectorAll("#palco .rotulo"))'
                              '.map(r => r.dataset.elemento)')
            assert len(ids) >= 2
            # o primeiro elemento que o mouse alcanca no palco
            sob = next(i for i in ids if pg.evaluate(apag.JS_PONTO, i))
            x, y = apag.ponto(pg, sob)
            pg.mouse.move(x, y)
            apag.quadros(pg)
            assert sob in pg.evaluate(visiveis)
            # revisao da F1: a etiqueta que so aparece no mouse nao pega o clique nem o arraste do elemento
            assert pg.evaluate('i => getComputedStyle(document.querySelector(\'#palco .rotulo[data-elemento="\' + i +'
                               ' \'"] .etiqueta\')).pointerEvents', sob) == 'none'
            pg.mouse.move(1, 1)
            apag.quadros(pg)
            apag.escolher(pg, ids[1])
            apag.quadros(pg)
            assert pg.evaluate(visiveis) == [ids[1]]
            # o botao liga todas, como antes
            pg.evaluate('() => document.getElementById("ver-nomes").click()')
            assert sorted(pg.evaluate(visiveis)) == sorted(ids)
        finally:
            nav.close()
    ajob.limpar_rascunho(job_galeria)


def _primeiro_palco(estado):
    o = estado['orientacoes'][0]
    g = o['grupos'][0]
    fid = g.get('arquivo_de_edicao') or g['composicoes'][0]['formatos'][0]['id']
    _o, _g, co = apag.onde(estado, fid)
    return fid, '%dx%d' % (co['largura'], co['altura'])


def _faixa(pg):
    return pg.evaluate('() => { const n = document.getElementById("espera-palco");'
                       ' return n && !n.hidden ? n.querySelector("p").textContent.trim() : ""; }')


def test_palco_avisa_enquanto_a_previa_nao_chega_e_quando_ela_falha(conteudo):
    """4.4: o pedido da previa fica preso; a faixa diz que monta, avisa depois de 5 s e, com a falha, oferece
    "Tentar de novo", que traz a previa."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    fid, medida = _primeiro_palco(conteudo['estado'])
    padrao = '**/api/previa/' + fid
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo) as srv, sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            presos = []
            p = apag.Pagina.abrir(nav, srv, janela=JANELA, passo=None, relogio=True,
                                  rotas=[(padrao, lambda r: presos.append(r))])
            pg = p.pg
            pg.evaluate('() => document.querySelector(\'#passos [data-passo="pecas"]\').click()')
            apag.ate_que(pg, lambda: presos)
            assert _faixa(pg) == 'Montando a prévia do %s.' % medida, _faixa(pg)
            # o nome da peca fica no topo desde o clique
            assert medida in pg.evaluate('() => document.getElementById("nome-palco").textContent')
            p.avancar(5000)
            assert _faixa(pg) == 'Ainda montando. Você pode abrir outra família enquanto isso.', _faixa(pg)
            # a previa falha
            for r in presos:
                r.fulfill(status=500, content_type='application/json', body='{}')
            apag.ate_que(pg, lambda: _faixa(pg).startswith('A prévia não veio.'))
            assert pg.evaluate('() => document.getElementById("espera-palco-tentar").textContent') == 'Tentar de novo'
            assert not pg.evaluate('() => document.getElementById("espera-palco-tentar").hidden')
            # tentar de novo, agora sem a rota presa
            pg.unroute(padrao)
            pg.evaluate('() => document.getElementById("espera-palco-tentar").click()')
            apag.esperar(pg, JS_PRONTO_PALCO)
            assert _faixa(pg) == ''
            assert pg.evaluate('() => document.querySelectorAll("#palco .peca").length') > 0
            p.ctx.close()
        finally:
            nav.close()


def _com_sangria_larga(c, fid):
    """O modelo do palco com o mundo muito maior que a peca: um grafismo que passa da borda de cada lado."""
    m = c['previas'][fid]
    W, H = m['largura'], m['altura']
    m['mundo'] = [-2 * W, -2 * H, 3 * W, 3 * H]
    return c


def test_ajustar_enquadra_a_peca_e_o_botao_mostra_o_que_passa_da_borda(conteudo):
    """4.1: com o mundo cinco vezes maior que a peca, o Ajustar da a mesma escala da peca sem sangria. "Ver o que
    passa da borda" volta a enquadrar o mundo inteiro, e desligar volta a peca."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    fid = 'mesma'
    largo = _com_sangria_larga(copy.deepcopy(conteudo), fid)
    navegador.apontar_playwright()
    escalas = {}
    for nome, c in (('justo', conteudo), ('largo', largo)):
        with ts.ServidorTela(c) as srv, sync_playwright() as pw:
            nav, pg = apag.pagina_da_tela(pw, srv, *JANELA)
            try:
                apag.abrir(pg, c['estado'], fid)
                escalas[nome] = apag.escala_do_palco(pg)
                if nome == 'largo':
                    b = '#ver-sangria'
                    assert pg.evaluate('s => document.querySelector(s).textContent', b) == 'Ver o que passa da borda'
                    assert pg.evaluate('s => document.querySelector(s).getAttribute("aria-pressed")', b) == 'false'
                    apag.clicar(pg, b)
                    apag.quadros(pg)
                    escalas['borda'] = apag.escala_do_palco(pg)
                    assert pg.evaluate('s => document.querySelector(s).getAttribute("aria-pressed")', b) == 'true'
                    apag.clicar(pg, b)
                    apag.quadros(pg)
                    escalas['de_volta'] = apag.escala_do_palco(pg)
                    # a peca cabe no palco: a caixa da escala tem o tamanho da peca
                    caixa = pg.evaluate('() => { const r = document.querySelector("#palco .escala")'
                                        '.getBoundingClientRect(); return [r.width, r.height]; }')
                    m = c['previas'][fid]
                    assert abs(caixa[0] - m['largura'] * escalas['de_volta']) < 1.5, caixa
                    assert abs(caixa[1] - m['altura'] * escalas['de_volta']) < 1.5, caixa
            finally:
                nav.close()
    assert abs(escalas['largo'] - escalas['justo']) < 1e-3, escalas
    assert escalas['borda'] < escalas['largo'] / 3, escalas
    assert abs(escalas['de_volta'] - escalas['largo']) < 1e-3, escalas


# ------------------------------------------------------------------ revisao da F1 (10/12)
def _dois_palcos(estado):
    """Os arquivos de edicao das duas primeiras familias da primeira orientacao: (fid, gid) de cada."""
    o = estado['orientacoes'][0]
    saida = []
    for g in o['grupos'][:2]:
        saida.append((g.get('arquivo_de_edicao') or g['composicoes'][0]['formatos'][0]['id'], g['id']))
    assert len(saida) == 2, o
    return saida


def _clicar_cartao(pg, gid):
    pg.evaluate('g => document.querySelector(\'#composicoes [data-grupo="\' + g + \'"]\').click()', gid)


def test_tentar_de_novo_e_a_espera_seguem_o_arquivo_aberto_agora(conteudo):
    """A faixa nasce no primeiro arquivo e e reaproveitada no segundo: "Tentar de novo" abre o segundo, e o aviso de
    espera longa conta so o tempo do segundo."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    (fa, _ga), (fb, gb) = _dois_palcos(conteudo['estado'])  # noqa: F841
    presos = []
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo) as srv, sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            def prender(f):
                return lambda r: presos.append((f, r))
            rotas = [('**/api/previa/' + f, prender(f)) for f in (fa, fb)]
            p = apag.Pagina.abrir(nav, srv, janela=JANELA, passo=None, relogio=True, rotas=rotas)
            pg = p.pg
            pg.evaluate('() => document.querySelector(\'#passos [data-passo="pecas"]\').click()')
            apag.ate_que(pg, lambda: any(f == fa for f, _r in presos))
            # A em 0 s, B em 3 s, A em 3,5 s e B de novo em 4 s: o aviso de espera longa conta so a ultima chamada
            p.avancar(3000)
            for g, f in ((gb, fb), (_ga, fa), (gb, fb)):
                _clicar_cartao(pg, g)
                apag.ate_que(pg, lambda f=f: pg.evaluate('() => document.getElementById("palco").dataset.formato') == f)
                p.avancar(500)
            # 8,5 s: o tempo da primeira chamada do B ja passou, o da ultima nao
            p.avancar(3500)
            assert _faixa(pg).startswith('Montando a prévia do'), _faixa(pg)
            p.avancar(1000)
            assert _faixa(pg) == 'Ainda montando. Você pode abrir outra família enquanto isso.', _faixa(pg)
            for _f, r in presos:
                r.fulfill(status=500, content_type='application/json', body='{}')
            apag.ate_que(pg, lambda: _faixa(pg) == 'A prévia não veio.')
            for f in (fa, fb):
                pg.unroute('**/api/previa/' + f)
            pg.evaluate('() => document.getElementById("espera-palco-tentar").click()')
            apag.esperar(pg, JS_PRONTO_PALCO)
            assert apag.no_palco(pg) == fb
            assert _faixa(pg) == ''
            p.ctx.close()
        finally:
            nav.close()


def test_galeria_de_antes_nao_grava_na_familia_que_esta_abrindo(job_galeria, conteudo):
    """Enquanto a previa da familia nova monta, a galeria ainda e a do arquivo de antes. O clique numa versao dela nao
    grava nada na familia nova nem na de antes."""
    from playwright.sync_api import sync_playwright

    from apoio import leitura as alei
    from vapt.chromium import navegador
    ajob.limpar_rascunho(job_galeria)
    # a faixa tem a galeria, e o 640x320 e a outra familia da mesma orientacao
    _o, gal, _co = apag.onde(conteudo['estado'], 'faixa')
    _o, outra, _co = apag.onde(conteudo['estado'], 'mesma')
    fid_outra = 'mesma'
    presos = []
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job_galeria, modo_teste=True,
                         atos=ta.atos_do_job(job_galeria, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            # a previa da outra familia fica presa desde a abertura (o cartao dela ja a pede)
            p = apag.Pagina.abrir(nav, srv, janela=JANELA,
                                  rotas=[('**/api/previa/' + fid_outra, lambda r: presos.append(r))])
            pg = p.pg
            apag.abrir(pg, conteudo['estado'], 'faixa')
            antes = copy.deepcopy((alei.rascunho_gravado(job_galeria) or {}).get('familias', {}))
            _clicar_cartao(pg, outra['id'])
            apag.ate_que(pg, lambda: pg.evaluate('() => document.getElementById("palco").dataset.formato') == fid_outra)
            pg.evaluate('() => document.querySelector("#variantes [role=tab]:nth-child(2)").click()')
            for r in presos:
                r.continue_()
            pg.unroute('**/api/previa/' + fid_outra)
            apag.esperar(pg, JS_PRONTO_PALCO)
            apag.rede_ociosa(pg)
            # o rascunho que o clique gravaria sai pelo autosave, logo depois da mudanca: espera um pouco
            pg.wait_for_timeout(2500)
            apag.rede_ociosa(pg)
            depois = (alei.rascunho_gravado(job_galeria) or {}).get('familias', {})
            for gid in (gal['id'], outra['id']):
                assert (depois.get(gid) or {}).get('versao') == (antes.get(gid) or {}).get('versao'), (gid, antes, depois)
                assert bool((depois.get(gid) or {}).get('confirmada')) == bool((antes.get(gid) or {}).get('confirmada'))
            p.ctx.close()
        finally:
            nav.close()
    ajob.limpar_rascunho(job_galeria)


def test_cartao_com_previa_que_falhou_nao_pede_de_novo_a_cada_escolha(job_galeria, conteudo):
    """A previa do cartao de outra familia falha uma vez; escolher versoes na familia aberta nao a pede de novo."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    ajob.limpar_rascunho(job_galeria)
    # a faixa tem a galeria, e o 640x320 e a outra familia da mesma orientacao
    _o, gal, _co = apag.onde(conteudo['estado'], 'faixa')
    _o, outra, _co = apag.onde(conteudo['estado'], 'mesma')
    fid_outra = 'mesma'
    pedidos = []

    def falhar(r):
        pedidos.append(1)
        r.fulfill(status=500, content_type='application/json', body='{}')
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job_galeria, modo_teste=True,
                         atos=ta.atos_do_job(job_galeria, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            p = apag.Pagina.abrir(nav, srv, janela=JANELA, rotas=[('**/api/previa/' + fid_outra, falhar)])
            pg = p.pg
            apag.abrir(pg, conteudo['estado'], 'faixa')
            apag.rede_ociosa(pg)
            n = len(pedidos)
            assert n >= 1
            for v in (2, 3, 1):
                _clicar_versao(pg, v)
            assert len(pedidos) == n, (n, len(pedidos))
            p.ctx.close()
        finally:
            nav.close()
    ajob.limpar_rascunho(job_galeria)


def test_aproximar_a_partir_do_ajustar_fica_no_meio_da_peca(conteudo):
    """Com o mundo cinco vezes maior que a peca, o Aproximar a partir do Ajustar deixa o meio da peca no meio do palco,
    e nao o canto do que passa da borda."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    fid = 'mesma'
    c = _com_sangria_larga(copy.deepcopy(conteudo), fid)
    navegador.apontar_playwright()
    with ts.ServidorTela(c) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, *JANELA)
        try:
            apag.abrir(pg, c['estado'], fid)
            pg.evaluate('() => document.getElementById("aproximar").click()')
            apag.quadros(pg)
            r = pg.evaluate('''() => { const a = document.getElementById("palco"), q = a.querySelector(".moldura");
              const ra = a.getBoundingClientRect(), rq = q.getBoundingClientRect();
              return [rq.left + rq.width / 2 - (ra.left + a.clientLeft + a.clientWidth / 2),
                      rq.top + rq.height / 2 - (ra.top + a.clientTop + a.clientHeight / 2)]; }''')
            assert abs(r[0]) < 2 and abs(r[1]) < 2, r
        finally:
            nav.close()

