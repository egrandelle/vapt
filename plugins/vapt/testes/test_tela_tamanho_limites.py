# -*- coding: utf-8 -*-
"""Os limites do Tamanho: de 25% a 1000% na previa e no Chromium."""
import pytest

from apoio import leitura as alei
from apoio import nao_mexido as anm
from apoio import pagina as apag
from vapt import limites
from vapt.tela import edicao as ed
from vapt.tela import estado as te


# a caixa de cada rotulo em px da peca: o mundo do palco cresce com o que passa da borda, e a moldura marca a peca
JS_CAIXAS_DA_PECA = '''() => { const o = {}; const q = document.querySelector('#palco .moldura');
  const x0 = parseFloat(q.style.left), y0 = parseFloat(q.style.top);
  document.querySelectorAll('#palco .rotulo').forEach(r => {
  o[r.dataset.elemento] = [parseFloat(r.style.left) - x0, parseFloat(r.style.top) - y0, parseFloat(r.style.width),
    parseFloat(r.style.height)]; }); return o; }'''
JS_ZOOM = '() => (document.getElementById("medida-palco").textContent.match(/exibição em [0-9]+%/) || [""])[0]'
SALVO = '() => (document.documentElement.dataset.rascunho === "salvo" && ' \
        'document.documentElement.dataset.previa === "pronta") ? "1" : ""'


def test_limites_do_tamanho_vao_de_25_a_1000_por_cento():
    assert limites.valor('tela.escala_max') == 10
    assert ed.limites_da_escala() == (0.25, 10.0)
    assert ed.escala_fora([{'elemento': 'a', 'acao': 'escalar', 'fator': 10.0}]) == []
    assert ed.escala_fora([{'elemento': 'a', 'acao': 'escalar', 'fator': 4.5}]) == []
    assert ed.escala_fora([{'elemento': 'a', 'acao': 'escalar', 'fator': 10.01}]) == ['a']
    assert ed.escala_fora([{'elemento': 'a', 'acao': 'escalar', 'fator': 5.0},
                           {'elemento': 'a', 'acao': 'escalar', 'fator': 2.0}]) == []
    assert ed.escala_fora([{'elemento': 'a', 'acao': 'escalar', 'fator': 5.0},
                           {'elemento': 'a', 'acao': 'escalar', 'fator': 2.1}]) == ['a']


def test_previa_aceita_1000_por_cento_e_recusa_acima(job95, conteudo95):
    assert conteudo95['estado']['edicao']['escala_max'] == 10
    apoio = anm.el(job95, 'apoio')
    gid = anm.gid(conteudo95)
    um = {'elemento': apoio, 'acao': 'escalar', 'fator': 10.0, 'fx': 0, 'fy': 1}
    assert conteudo95['editar']({'familia': gid, 'versao': None, 'edicoes': [um], 'quebras': []},
                                anm.ORIGEM) is not None
    acima = dict(um, fator=10.5)
    assert conteudo95['editar']({'familia': gid, 'versao': None, 'edicoes': [acima], 'quebras': []}, anm.ORIGEM) is None


def test_tamanho_ate_1000_e_de_volta_a_100_no_chromium(tmp_path):
    """No 970x250, o DA leva o apoio a 200%, 1000% e de volta a 100% pelo campo Tamanho. O apoio volta a caixa de
    partida (o ponto fixo de quem passa das duas bordas e o da edicao anterior); o titulo e o fundo nunca andam; a
    exibicao do palco fica a de antes da primeira edicao; o canto diz o tamanho final."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    j = anm.job(tmp_path)
    job = j['job']
    conteudo = te.montar(job)
    apoio, titulo, fundo = anm.el(j, 'apoio'), anm.el(j, 'titulo'), anm.el(j, 'fundo')
    msg = '() => document.getElementById("ed-mensagem").textContent'
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 1600, 1000)  # numero-neutro: px da janela do teste
        try:
            apag.abrir(pg, conteudo['estado'], anm.F970)
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            c0 = pg.evaluate(JS_CAIXAS_DA_PECA)
            zoom0 = pg.evaluate(JS_ZOOM)
            assert zoom0
            x, y = apag.ponto(pg, apoio)
            pg.mouse.click(x, y)
            for v in ('200', '1000', '100'):
                pg.fill('#ed-tamanho', v)
                pg.press('#ed-tamanho', 'Enter')
                apag.esperar(pg, SALVO)
                c = pg.evaluate(JS_CAIXAS_DA_PECA)
                for k in (titulo, fundo):
                    assert c[k] == pytest.approx(c0[k], abs=anm.TOL), (v, k)
                # a faixa de avisos e o apoio fora da peca nao mudam a exibicao do palco
                assert pg.evaluate(JS_ZOOM) == zoom0, v
            # os tres passos escalam em volta do mesmo ponto: a conta das edicoes devolve a caixa de partida, e o
            # apoio so pode ter encostado na linha de um vizinho pela intencao de alinhamento (decisao 185). Antes da
            # revisao, a volta a 100% o levava para cima dos produtos, a 0,6 da largura do formato
            eds = alei.edicoes(job, anm.gid(conteudo))
            assert len(eds) == 3 and len({(e.get('fx'), e.get('fy')) for e in eds}) == 1, eds
            caixas = anm.caixas(anm.previa(conteudo, eds))[anm.F970]
            assert c[apoio][:2] == pytest.approx(caixas[apoio][:2], abs=anm.TOL), (c[apoio], caixas[apoio])
            assert abs(c[apoio][0] - c0[apoio][0]) < 0.01 * 970 and abs(c[apoio][1] - c0[apoio][1]) < 0.02 * 250, \
                (c0[apoio], c[apoio])  # numero-neutro: o encaixe numa linha vizinha
            # o canto da alca diz o tamanho final, como o Tamanho digitado
            alcas = pg.evaluate('''() => Array.from(document.querySelectorAll("#palco .alca")).map(a => {
                const b = a.getBoundingClientRect(); return [b.left + b.width / 2, b.top + b.height / 2]; })''')
            canto = max(alcas, key=lambda a: a[0] + a[1])
            pg.mouse.move(canto[0], canto[1])
            pg.mouse.down()
            pg.mouse.move(canto[0] + 40, canto[1] + 20, steps=8)  # numero-neutro: px do arraste
            pg.mouse.up()
            apag.esperar(pg, SALVO)
            valor = pg.evaluate('() => document.getElementById("ed-tamanho").value')
            assert valor != '100' and ('O tamanho ficou em ' + valor + '%') in pg.evaluate(msg)
            # a frase repetida pelo motor aparece uma vez so na faixa de avisos
            faixa = pg.evaluate('() => Array.from(document.querySelectorAll("#variante-palco .var-palco-aviso"))'
                                '.map(s => s.textContent)')
            for t in faixa:
                frases = [f for f in t.split('. ') if f]
                assert len(frases) == len(set(frases)), t
        finally:
            nav.close()
        contagem = dict(srv.contagem)
    assert contagem['proibido'] == 0 and contagem['csrf_recusado'] == 0
