# -*- coding: utf-8 -*-
"""O texto escrito no palco: o campo sobre o texto, o teclado, a marca do membro em que o texto passa da borda e a
caixa igual a do motor."""
import sys

import pytest

from apoio import leitura as alei
from apoio import pagina as apag
from apoio import relato as arel
from apoio import texto_editado as atex
from vapt.tela import estado as te


CAMPO = '#palco textarea.texto-no-palco'
JS_CAMPO = '''i => {
    const c = document.querySelector("#palco textarea.texto-no-palco");
    const t = document.querySelector('#palco .recorte[data-elemento="' + i + '"] .texto');
    if (!c) return null;
    const tr = t.querySelector(".trecho");
    const cs = getComputedStyle(c), ts = getComputedStyle(tr);
    const k = parseFloat(/scale\\(([0-9.e-]+)\\)/.exec(document.querySelector("#palco .mundo").style.transform)[1]);
    const rc = c.getBoundingClientRect(), r0 = tr.getBoundingClientRect();
    const base = t.querySelector(".linha .marco").getBoundingClientRect().bottom;
    return {valor: c.value, foco: document.activeElement === c, k: k, fonte: cs.fontFamily, fonteTexto: ts.fontFamily,
            corpo: parseFloat(cs.fontSize), corpoTexto: parseFloat(ts.fontSize), linha: parseFloat(cs.lineHeight),
            escondido: getComputedStyle(t).visibility, esq: rc.left, esqTexto: r0.left, topo: rc.top, alto: rc.height,
            base: base, largura: c.clientWidth, rolagem: c.scrollWidth, invalido: c.getAttribute("aria-invalid"),
            soLeitura: c.readOnly};
}'''


def _centro(pg, eid, rolar=False):
    if rolar:
        pg.evaluate('i => document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\')'
                    '.scrollIntoView({block: "center", inline: "center"})', eid)
    return pg.evaluate('i => { const r = document.querySelector(\'#palco .rotulo[data-elemento="\' + i + \'"]\')'
                       '.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }', eid)


def _edicoes(ted, job, gid):
    r = alei.rascunho_gravado(job)
    return ((r or {}).get('familias', {}).get(gid) or {}).get('edicoes', [])


JS_PONTA = '''i => {
    const r = document.querySelector('#palco .rotulo[data-elemento="' + i + '"]').getBoundingClientRect();
    const ts = Array.from(document.querySelectorAll('#palco .recorte[data-elemento="' + i + '"] .texto .linha'));
    const l = ts[0].querySelectorAll('.trecho');
    const b = l[l.length - 1].getBoundingClientRect();
    return {rotulo: [r.left, r.top, r.right, r.bottom], ponta: [b.right - 4, b.top + b.height / 2]};
}'''


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_pagina_marca_o_membro_em_que_o_texto_passa_da_borda(relato, tmp_path):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    job = arel.copia(relato, tmp_path)
    conteudo = te.montar(job)
    gid = next(g for g, f in conteudo['familias'].items() if 'f970x250' in f['formatos'])
    el = arel.titulo(conteudo, gid)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 1600, 900)  # numero-neutro: janela do teste
        try:
            apag.abrir(pg, conteudo['estado'], 'f970x250')
            apag.focar(pg, el)
            pg.keyboard.press('Enter')
            pg.evaluate('() => document.getElementById("ed-texto").click()')
            pg.fill('#ed-campo-texto', arel.ALTO)
            pg.evaluate('() => document.getElementById("ed-texto-aplicar").click()')
            apag.esperar(pg, '() => document.getElementById("editor-texto").hidden ? "1" : ""')
            apag.esperar_salvo(pg)
            apag.esperar(pg, '() => document.getElementById("texto-borda").hidden ? "" : "1"')
            vista = pg.evaluate('''() => ({
                faixa: document.getElementById("texto-borda-texto").textContent,
                membro: Array.from(document.querySelectorAll("#membros-lista .membro.na-borda"))
                  .map(b => b.dataset.formato),
                confirmar: document.getElementById("confirmar-familia").disabled,
                titulo: document.getElementById("confirmar-familia").title,
                rotulo: !!document.querySelector("#palco .rotulo.passa-da-borda"),
                linhas: Array.from(document.querySelectorAll("#palco .texto.editado .linha")).map(l => l.textContent),
                aprovar: !!document.getElementById("ed-quebra-aprovar") || !!document.getElementById("aprovar-quebra")
            })''')
        finally:
            nav.close()
    assert 'f970x250' in vista['membro'], vista
    assert '970x250' in vista['faixa'] and 'passa da borda' in vista['faixa'], vista
    # 0.9.6 (aprovacao soberana): "Confirmar familia" fica ligado; o aviso vai no title (antes: desligado)
    assert vista['confirmar'] is False and 'passa da borda' in vista['titulo'], vista
    assert vista['rotulo'] is True and vista['aprovar'] is False, vista
    assert vista['linhas'] == arel.ALTO.split('\n'), vista
    gravada = alei.rascunho_gravado(job)['familias'][gid]
    assert not gravada.get('quebras')


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_duplo_clique_escreve_o_texto_no_palco_nas_linhas_do_da(relato, tmp_path):
    """Item 1 do relato: o duplo clique no texto abre o campo ali mesmo, sobre o texto, na mesma face e corpo na
    escala do palco. O campo nunca quebra sozinho e cresce com a linha mais longa; Enter quebra a linha; as teclas do
    palco nao valem dentro dele; Ctrl+Enter aplica pelo caminho do editor de baixo, com as linhas do DA."""
    from apoio import pagina as ted

    def corpo(pg, job, gid, titulo, _logo):
        x, y = _centro(pg, titulo)
        pg.mouse.dblclick(x, y)
        apag.esperar(pg, '() => document.querySelector("%s") ? "1" : ""' % CAMPO)
        v = pg.evaluate(JS_CAMPO, titulo)
        assert v['valor'] == '\n'.join(arel.LINHAS_KV) and v['foco'], v
        assert v['fonte'] == v['fonteTexto'], v
        assert v['corpo'] == pytest.approx(v['corpoTexto'] * v['k'], rel=0.02), v
        assert v['escondido'] == 'hidden', v
        assert abs(v['esq'] - v['esqTexto']) <= 2, v  # numero-neutro: 2 px de tela
        assert v['topo'] < v['base'] < v['topo'] + v['linha'], v  # a primeira linha de base cai na primeira linha
        assert not _edicoes(ted, job, gid)  # abrir nao grava nada
        assert 'Ctrl+Enter' in pg.evaluate('() => document.getElementById("ed-mensagem").textContent')
        # o texto longo do relato: uma linha so, sem quebra automatica; Enter quebra onde o DA quer
        primeira, segunda = atex.LONGO.split('\n')
        pg.keyboard.press('Control+a')
        pg.keyboard.type(primeira)
        v = pg.evaluate(JS_CAMPO, titulo)
        assert v['rolagem'] <= v['largura'] + 1 and v['alto'] == pytest.approx(v['linha'], abs=1), v
        pg.keyboard.press('Enter')
        pg.keyboard.type(segunda)
        v2 = pg.evaluate(JS_CAMPO, titulo)
        assert v2['alto'] == pytest.approx(2 * v2['linha'], abs=1), v2  # numero-neutro: duas linhas
        # as teclas do palco ficam na escrita: nada anda, nada some, nada vai ao rascunho
        # (Ctrl+Z dentro do campo e o desfazer da escrita, do proprio campo)
        for tecla in ('ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'):
            pg.keyboard.press(tecla)
        pg.evaluate('() => { const c = document.querySelector("%s"); c.value = c.value; '
                    'c.setSelectionRange(c.value.length, c.value.length); }' % CAMPO)
        pg.keyboard.press('Backspace')
        pg.keyboard.type(atex.LONGO[-1])
        assert pg.evaluate(JS_CAMPO, titulo)['valor'] == atex.LONGO
        assert not _edicoes(ted, job, gid)
        assert apag.quantos_no_palco(pg, titulo) == 1
        pg.keyboard.press('Control+Enter')
        apag.esperar(pg, '() => document.querySelector("%s") ? "" : "1"' % CAMPO)
        apag.esperar_salvo(pg)
        edicoes = _edicoes(ted, job, gid)
        assert [(e['acao'], e.get('texto')) for e in edicoes] == [('texto', atex.LONGO)], edicoes
        fim = pg.evaluate('''() => ({
            foco: (document.activeElement || {}).dataset ? document.activeElement.dataset.elemento : null,
            msg: document.getElementById("ed-mensagem").textContent,
            linhas: Array.from(document.querySelectorAll("#palco .texto.editado .linha")).map(l => l.textContent)})''')
        assert fim['foco'] == titulo and 'vale só nesta família' in fim['msg'], fim
        assert fim['linhas'] == atex.LONGO.split('\n'), fim

    arel.na_tela_do_relato(relato, tmp_path, corpo)


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_texto_no_palco_pelo_teclado_recusa_e_clique_fora(relato, tmp_path):
    """F2 e Enter no texto escolhido abrem o campo; Esc desiste; o texto igual nao grava; o vazio e o caractere fora
    da fonte ficam no campo com o motivo; o clique fora aplica sem escolher nem mover outro elemento; o duplo clique
    no logo nao abre nada; o campo segue o zoom; o clique tremido nao vira arraste."""
    from apoio import pagina as ted

    def aberto(pg):
        return pg.evaluate('() => !!document.querySelector("%s")' % CAMPO)

    def msg(pg):
        return pg.evaluate('() => document.getElementById("ed-mensagem").textContent')

    def corpo(pg, job, gid, titulo, logo):
        # F2 no titulo (ainda nao escolhido) escolhe e abre; Esc desiste sem gravar e o foco volta ao elemento
        apag.focar(pg, titulo)
        pg.keyboard.press('F2')
        assert aberto(pg)
        pg.keyboard.type('HOX')
        pg.keyboard.press('Escape')
        assert not aberto(pg) and not _edicoes(ted, job, gid)
        estado = pg.evaluate('''i => ({foco: document.activeElement.dataset.elemento,
            escolhido: (document.querySelector("#palco .rotulo.selecionado") || {dataset: {}}).dataset.elemento,
            visivel: getComputedStyle(document.querySelector('#palco .recorte[data-elemento="' + i + '"] .texto'))
              .visibility})''', titulo)
        assert estado == {'foco': titulo, 'escolhido': titulo, 'visivel': 'visible'}, estado
        # Enter no titulo ja escolhido abre; Ctrl+Enter sem mudanca fecha sem gravar
        pg.keyboard.press('Enter')
        assert aberto(pg)
        pg.keyboard.press('Control+Enter')
        assert not aberto(pg) and not _edicoes(ted, job, gid)
        # o texto vazio fica no campo, com o motivo
        pg.keyboard.press('Enter')
        pg.keyboard.press('Control+a')
        pg.keyboard.press('Delete')
        pg.keyboard.press('Control+Enter')
        assert aberto(pg) and pg.evaluate(JS_CAMPO, titulo)['invalido'] == 'true'
        assert 'ficou vazio' in msg(pg) and not _edicoes(ted, job, gid)
        # o caractere fora da fonte: a recusa volta ao campo, com o texto do DA
        pg.keyboard.type('HAÇ')
        pg.keyboard.press('Control+Enter')
        apag.esperar(pg, '''() => { const c = document.querySelector("%s");
            return c && !c.readOnly && c.getAttribute("aria-invalid") === "true" ? "1" : ""; }''' % CAMPO)
        assert pg.evaluate(JS_CAMPO, titulo)['valor'] == 'HAÇ' and 'Ç' in msg(pg)
        assert not [e for e in _edicoes(ted, job, gid) if e['acao'] == 'texto']
        # o campo segue o zoom
        pg.evaluate('() => document.getElementById("aproximar").click()')  # sincrono: zoom chama reajustar
        v = pg.evaluate(JS_CAMPO, titulo)
        assert abs(v['esq'] - v['esqTexto']) <= 2 and v['topo'] < v['base'] < v['topo'] + v['linha'], v
        # o clique fora (no logo) aplica: o titulo continua escolhido e o logo nao anda. F1 (4.1, 10/12): o Ajustar
        # enquadra a peca, e o Aproximar a partir dele leva o logo para fora da vista; o palco rola ate ele
        pg.evaluate('() => document.querySelector("%s").focus()' % CAMPO)
        pg.keyboard.press('Control+a')
        pg.keyboard.type('HOX')
        x, y = _centro(pg, logo, rolar=True)
        pg.mouse.click(x, y)
        apag.esperar(pg, '() => document.querySelector("%s") ? "" : "1"' % CAMPO)
        apag.esperar_salvo(pg)
        edicoes = _edicoes(ted, job, gid)
        assert [(e['acao'], e.get('texto')) for e in edicoes] == [('texto', 'HOX')], edicoes
        assert pg.evaluate('() => document.querySelector("#palco .rotulo.selecionado").dataset.elemento') == titulo
        # o duplo clique no logo nao abre nada
        x, y = _centro(pg, logo, rolar=True)
        pg.mouse.dblclick(x, y)
        apag.quadros(pg)  # o tratador do gesto e o que ele agenda ja rodaram
        assert not aberto(pg)
        # o clique tremido (2 px de tela) nao grava mover; o arraste de 20 px grava
        pg.mouse.move(x, y)
        pg.mouse.down()
        pg.mouse.move(x + 2, y, steps=2)  # numero-neutro: 2 px de tela
        pg.mouse.up()
        apag.parado(pg)
        assert len(_edicoes(ted, job, gid)) == 1
        pg.mouse.move(x, y)
        pg.mouse.down()
        pg.mouse.move(x + 20, y, steps=4)  # numero-neutro: 20 px de tela
        pg.mouse.up()
        apag.esperar_salvo(pg)
        assert [e['acao'] for e in _edicoes(ted, job, gid)] == ['texto', 'mover']
        # o duplo clique tremido no titulo abre o campo e nao grava mover
        x, y = _centro(pg, titulo, rolar=True)
        pg.mouse.move(x, y)
        pg.mouse.down()
        pg.mouse.move(x + 2, y)  # numero-neutro: 2 px de tela
        pg.mouse.up()
        pg.mouse.down(click_count=2)
        pg.mouse.up(click_count=2)
        apag.esperar(pg, '() => document.querySelector("%s") ? "1" : ""' % CAMPO)
        assert [e['acao'] for e in _edicoes(ted, job, gid)] == ['texto', 'mover']
        pg.keyboard.press('Escape')
        texto = pg.evaluate(apag.JS_TEXTO_DA_MOLDURA)
        assert '—' not in texto and '–' not in texto

    arel.na_tela_do_relato(relato, tmp_path, corpo)


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
@pytest.mark.parametrize('texto', ['HAX O\nHOAXAV', '\nHAX O\nHOAXAV'])
def test_caixa_da_tela_bate_com_a_do_motor_tambem_com_a_primeira_linha_vazia(relato, tmp_path, texto):
    # a previa ancora o texto editado pela primeira linha de base, como o render: a primeira linha vazia ocupa uma
    # entrelinha e o texto desce (antes a tela o deixava uma entrelinha acima do render)
    from apoio import pagina as ted
    vista = {}

    def corpo(pg, job, gid, titulo, _logo):
        arel.aplicar_no_editor(pg, ted, titulo, texto)
        vista['caixa'] = [float(v) for v in pg.evaluate(arel.JS_CAIXA_EDITADA).split(',')]

    arel.na_tela_do_relato(relato, tmp_path / 'tela', corpo)
    job = arel.copia(relato, tmp_path / 'motor')
    arel.gravar(job, texto)
    no_motor = arel.editado(arel.deriv(job, 'f1080x1080'), relato['layer_id'])['caixa_texto_editado']
    assert vista['caixa'] == pytest.approx(no_motor, abs=3), (vista['caixa'], no_motor)  # numero-neutro: px


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_rotulo_cobre_o_texto_que_cresceu_e_o_duplo_clique_ali_abre_o_campo(relato, tmp_path):
    from apoio import pagina as ted

    def corpo(pg, job, gid, titulo, _logo):
        arel.aplicar_no_editor(pg, ted, titulo, atex.LONGO)
        g = pg.evaluate(JS_PONTA, titulo)
        # a moldura (o rotulo) vai ate a ponta da linha que cresceu
        assert g['rotulo'][2] >= g['ponta'][0] + 3, g  # numero-neutro: px de tela
        pg.mouse.dblclick(*g['ponta'])
        apag.esperar(pg, '() => document.querySelector("%s") ? "1" : ""' % CAMPO)
        assert pg.evaluate(JS_CAMPO, titulo)['valor'] == atex.LONGO
        # em escrita, a etiqueta do rotulo some (o contorno do campo passava por cima dela)
        assert pg.evaluate('''i => getComputedStyle(document.querySelector('#palco .rotulo[data-elemento="' + i +
                              '"] .etiqueta')).visibility''', titulo) == 'hidden'
        pg.keyboard.press('Escape')
        # a faixa da borda chama o membro de arquivo, como o resto da tela
        assert pg.evaluate('() => document.getElementById("ver-borda").textContent') == 'Ver o arquivo'

    arel.na_tela_do_relato(relato, tmp_path, corpo)


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_no_970_o_campo_fica_legivel_e_a_etiqueta_do_logo_nao_tapa_o_titulo(relato, tmp_path):
    def corpo(pg, job, gid, titulo, logo):
        # F1 (4.7, 10/12): os nomes abrem desligados; aqui o "Nomes" fica ligado, para a etiqueta do logo aparecer.
        # F1 (4.1): o Ajustar enquadra a peca; o "Ver o que passa da borda" volta a exibicao do relato, com o mundo inteiro
        assert pg.evaluate('() => document.getElementById("ver-sangria").hidden') is False
        pg.evaluate('() => { document.getElementById("ver-nomes").click(); document.getElementById("ver-sangria").click(); }')
        apag.quadros(pg)
        x, y = _centro(pg, titulo)
        # no 970x250 ajustado, a etiqueta do logo cobre o meio do titulo; o duplo clique passa por ela
        em_cima = pg.evaluate('''([x, y]) => { const n = document.elementFromPoint(x, y);
            return [!!n.closest(".etiqueta"), n.closest(".rotulo").dataset.elemento]; }''', [x, y])
        assert em_cima == [True, logo], em_cima
        pg.mouse.dblclick(x, y)
        apag.esperar(pg, '() => document.querySelector("%s") ? "1" : ""' % CAMPO)
        assert pg.evaluate('() => document.querySelector("%s").dataset.elemento' % CAMPO) == titulo
        v = pg.evaluate(JS_CAMPO, titulo)
        assert v['corpo'] >= 14 - 0.1, v  # numero-neutro: CAMPO_CORPO_MIN_PX da tela
        assert v['corpo'] == pytest.approx(v['corpoTexto'] * v['k'], rel=0.02), v
        pg.keyboard.press('Escape')

    # 0.10.0 (decisao 199): a familia de um arquivo so (o 970x250) nao mostra mais a faixa "Como fica em cada arquivo",
    # e o palco ganhou a altura dela. A janela perde essa altura, para o palco ter a exibicao do relato, com a etiqueta
    # do logo sobre o titulo
    arel.na_tela_do_relato(relato, tmp_path, corpo, formato='f970x250', janela=(1600, 790))  # numero-neutro: px


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_rotulo_do_texto_editado_tem_a_altura_da_tinta_no_palco(relato, tmp_path):
    from apoio import pagina as ted
    js = '''i => {
      const r = document.querySelector('#palco .rotulo[data-elemento="' + i + '"]').getBoundingClientRect();
      const t = document.querySelector('#palco .recorte[data-elemento="' + i + '"] .texto').dataset.caixaTinta
        .split(',').map(parseFloat);
      const k = parseFloat(/scale\\(([0-9.e-]+)\\)/.exec(document.querySelector('#palco .mundo').style.transform)[1]);
      return {rotulo: r.height / k, tinta: t[3] - t[1]};
    }'''
    vista = {}

    def corpo(pg, job, gid, titulo, _logo):
        vista['antes'] = pg.evaluate(js, titulo)
        arel.aplicar_no_editor(pg, ted, titulo, 'HAX O\nHOAXAV')
        vista['depois'] = pg.evaluate(js, titulo)

    arel.na_tela_do_relato(relato, tmp_path, corpo, formato='f970x250')
    # antes: o rotulo de 4 linhas (182 px no 970x250); depois: o das 2 linhas do DA, da altura da tinta
    assert vista['depois']['rotulo'] == pytest.approx(vista['depois']['tinta'], abs=3), vista  # numero-neutro: px
    assert vista['depois']['rotulo'] < vista['antes']['rotulo'] * 0.6, vista
