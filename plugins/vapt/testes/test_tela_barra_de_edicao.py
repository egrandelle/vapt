# -*- coding: utf-8 -*-
"""A barra de edicao do palco: duas linhas, a grade, a altura que nao muda com a frase e a ajuda com todos os gestos."""
import pytest

from apoio import leitura as alei
from apoio import pagina as apag


JS_BARRA = """() => {
  const q = s => document.querySelector(s).getBoundingClientRect();
  const n = document.getElementById('elemento-escolhido');
  return {grupo: q('.barra-grupo').top, alinhar: q('.barra-alinhar').top, barra: q('#barra-edicao').height,
          cortado: n.scrollHeight > n.clientHeight + 1 || n.scrollWidth > n.clientWidth + 1, texto: n.textContent};
}"""


JS_LINHA_DO_ELEMENTO = """() => {
  // o meio de cada controle a vista da linha 1 (os botoes e a caixa do Tamanho, dentro dos blocos). F7: o bloco que
  // sai da vista (display none no bloco Texto) nao tem caixa; o filtro e pela caixa, e nao pelo display do botao
  const tops = Array.from(document.querySelectorAll('.barra-grupo .botao-vista, .barra-grupo .tamanho-caixa'))
    .filter(n => n.getClientRects().length > 0).map(n => {
      const r = n.getBoundingClientRect(); return Math.round((r.top + r.bottom) / 2); });
  const nomes = Array.from(document.querySelectorAll('.botao-alinhar .rotulo-botao'))
    .map(n => n.getBoundingClientRect().width);
  return {tops: tops, nomes: nomes, barra: document.querySelector('.barra-edicao').getBoundingClientRect().height};
}"""
# numero-neutro: a barra da melhoria t4 nessas janelas, quatro linhas (botoes do elemento, Posicao, nome, frase)
BARRA_DE_DUAS_LINHAS_PX = 149


JS_GRADE = """() => {
  const caixa = n => n.getBoundingClientRect();
  const aVista = n => { const cs = getComputedStyle(n);
    return cs.display !== 'none' && cs.visibility !== 'hidden' && caixa(n).width > 0; };
  const linha = sel => Array.from(document.querySelectorAll(sel)).filter(aVista).map(caixa);
  const barra = caixa(document.getElementById('barra-edicao'));
  const l1 = linha('.barra-grupo .botao-vista, .barra-grupo .tamanho-caixa');
  const l2 = linha('.barra-alinhar .barra-rotulo, .barra-alinhar .botao-vista');
  const inicio = rs => rs.length ? Math.min.apply(null, rs.map(r => r.left)) : null;
  return {esquerda: barra.left, direita: barra.right, altura: barra.height,
          inicio: [inicio(l1), inicio(l2)],
          fim: [caixa(document.getElementById('ed-apagar')).right, caixa(document.getElementById('ed-ajuda')).right],
          alturas: l1.concat(linha('.barra-alinhar .botao-vista')).map(r => Math.round(r.height)),
          topos: [caixa(document.querySelector('.barra-grupo')).top, caixa(document.querySelector('.barra-alinhar')).top],
          semEscolha: document.getElementById('barra-edicao').classList.contains('sem-escolha')};
}"""
RESPIRO_DA_BARRA_PX = 16  # numero-neutro: o respiro dos lados da barra (tela.css, .barra-edicao)
ALTURA_DO_CONTROLE_PX = 28  # numero-neutro: a altura de todo controle da barra (tela.css, .botao-vista)


JS_MEDIDAS = """() => {
  const n = document.getElementById('elemento-escolhido');
  const p = document.getElementById('palco').getBoundingClientRect();
  return {barra: Math.round(document.getElementById('barra-edicao').getBoundingClientRect().height),
          palco: [Math.round(p.top), Math.round(p.height)], cortada: n.scrollWidth > n.clientWidth + 1,
          texto: n.textContent};
}"""


@pytest.mark.parametrize('janela', [(2048, 720), (1280, 800)], ids=['2048x720', '1280x800'])
def test_barra_em_duas_linhas_e_resumo_do_grupo_inteiro(job_escala, conteudo_escala, janela):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, *janela) as (_srv, pg, _gid):
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        for eid in grupo[1:]:
            apag.shift_clique(pg, eid)
        pg.evaluate('() => { document.getElementById("ed-mensagem").textContent = ""; }')
        b = pg.evaluate(JS_BARRA)
        assert not b['cortado'], b
        assert b['texto'].startswith('Escolhidos juntos: 3 elementos'), b
        # melhoria t4: Posicao (antes Alinhar pela) fica sempre numa linha propria, abaixo dos botoes do elemento
        # (antes, na tela larga do Duda, as duas dividiam a primeira linha e a de alinhar encostava a direita)
        assert b['alinhar'] > b['grupo'], b


@pytest.mark.parametrize('janela', [(1024, 768), (1600, 900), (1920, 1080)], ids=['1024x768', '1600x900', '1920x1080'])
def test_alinhamento_do_texto_nao_tira_os_nomes_nem_desce_o_apagar(job_escala, conteudo_escala, janela):  # noqa: F811
    # 0.12.0 (revisao): os tres botoes do alinhamento do texto cabem na linha dos botoes do elemento a 1024 px (o
    # Apagar nao desce sozinho). Melhoria t4: os seis botoes de Posicao (antes Alinhar pela) tem o nome a vista em
    # toda janela de 1280 px ou mais (a faixa de 1660 a 1790 px da barra que os tirava saiu com a grade). F7 (4.8): o
    # bloco Texto so aparece com o texto escolhido; a linha mais larga e a do titulo, e a garrafa mede os nomes
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, *janela) as (_srv, pg, gid):
        x, y = apag.ponto(pg, alei.titulo(conteudo_escala, gid))
        pg.mouse.click(x, y)
        apag.esperar(pg, '() => document.querySelector(".barra-edicao.com-texto") ? "1" : ""')
        b = pg.evaluate(JS_LINHA_DO_ELEMENTO)
        assert len(b['tops']) == 12, b  # numero-neutro: os 11 botoes da linha 1 e a caixa do Tamanho, todos a vista
        assert max(b['tops']) - min(b['tops']) <= 1, b  # numero-neutro: px, uma linha so
        assert b['barra'] == pytest.approx(BARRA_DE_DUAS_LINHAS_PX, abs=1) or janela[0] != 1024, b
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        apag.esperar(pg, '() => document.querySelector(".barra-edicao.com-texto") ? "" : "1"')
        g = pg.evaluate(JS_LINHA_DO_ELEMENTO)
        assert max(g['tops']) - min(g['tops']) <= 1 and g['barra'] == b['barra'], (g, b)  # numero-neutro: px
        if janela[0] != 1024:  # numero-neutro: a janela menor
            assert len(g['nomes']) == 6 and min(g['nomes']) > 10, g  # numero-neutro: os seis nomes a vista


@pytest.mark.parametrize('janela', [(1280, 800), (1920, 1080)], ids=['1280x800', '1920x1080'])
def test_barra_em_grade_alinha_as_linhas_e_nao_muda_de_altura(job_escala, conteudo_escala, janela):  # noqa: F811
    """Melhoria t4: a barra e uma grade. Os primeiros controles das linhas 1 e 2 comecam no mesmo x (o respiro da
    barra); Apagar e Como editar terminam na borda direita do miolo; todo controle tem 28 px; e a barra tem a mesma
    altura sem escolha e com escolha (o palco nao pula embaixo do mouse)."""
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, *janela) as (_srv, pg, _gid):
        pg.keyboard.press('Escape')
        antes = pg.evaluate(JS_GRADE)
        assert antes['semEscolha'], antes
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        apag.esperar(pg, '() => document.querySelector(".barra-edicao.sem-escolha") ? "" : "1"')
        b = pg.evaluate(JS_GRADE)
        assert b['altura'] == antes['altura'], (b, antes)
        assert b['topos'][1] > b['topos'][0], b
        eixo = b['esquerda'] + RESPIRO_DA_BARRA_PX
        assert b['inicio'][0] == pytest.approx(eixo, abs=1) and b['inicio'][1] == pytest.approx(eixo, abs=1), b
        borda = b['direita'] - RESPIRO_DA_BARRA_PX
        assert b['fim'][0] == pytest.approx(borda, abs=2) and b['fim'][1] == pytest.approx(borda, abs=2), b
        assert b['alturas'] and all(a == ALTURA_DO_CONTROLE_PX for a in b['alturas']), b


@pytest.mark.parametrize('janela', [(1280, 800), (2048, 720)], ids=['1280x800', '2048x720'])
def test_ajuda_cabe_e_como_editar_mostra_todos_os_gestos(job_escala, conteudo_escala, janela):  # noqa: F811
    job = job_escala['job']
    with apag.tela(conteudo_escala, job, *janela) as (_srv, pg, _gid):
        pg.keyboard.press('Escape')
        antes = pg.evaluate(JS_MEDIDAS)
        assert not antes['cortada'], antes
        # "Como editar" abre a lista dos gestos por cima do palco: nada na barra nem no palco muda de lugar
        pg.click('#ed-ajuda')
        assert pg.evaluate('() => document.getElementById("ed-ajuda").getAttribute("aria-expanded")') == 'true'
        painel = pg.evaluate("""() => { const p = document.getElementById('ed-ajuda-painel');
          const b = p.getBoundingClientRect();
          return {visivel: !p.hidden && b.height > 0, dentro: b.left >= 0 && b.top >= 0 &&
                  b.right <= innerWidth && b.bottom <= innerHeight, texto: p.textContent}; }""")
        assert painel['visivel'] and painel['dentro'], painel
        for parte in ('Shift', 'Escolher vários', 'retângulo', 'Tamanho', 'Alinhar', 'Ctrl+Z', 'família'):
            assert parte in painel['texto'], (parte, painel['texto'])
        assert pg.evaluate(JS_MEDIDAS)['barra'] == antes['barra']
        assert pg.evaluate(JS_MEDIDAS)['palco'] == antes['palco']
        pg.keyboard.press('Escape')
        assert pg.evaluate('() => document.getElementById("ed-ajuda-painel").hidden') is True


@pytest.mark.parametrize('janela', [(1280, 800), (1366, 768)], ids=['1280x800', '1366x768'])
def test_barra_nao_muda_de_altura_com_a_frase(job_escala, conteudo_escala, janela):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, *janela) as (_srv, pg, gid):
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        sem_frase = pg.evaluate(JS_MEDIDAS)
        # decisao 199: a pagina abre no arquivo de edicao (o h3). Nele, a garrafa a 120% sai de dentro do circulo, e a
        # decisao do DA (a relacao do KV desfeita, 199, 3) aparece fora da barra e muda a altura do palco; este teste
        # mede so a frase do Tamanho, entao os dois tamanhos ficam dentro do circulo (110% e 105%)
        apag.tamanho(pg, '110')
        apag.esperar_edicoes(pg, job, gid, 1)
        pg.evaluate(apag.QUADROS, 2)  # numero-neutro: quadros, o palco se ajusta (ResizeObserver e o quadro seguinte)
        uma = pg.evaluate(JS_MEDIDAS)
        apag.tamanho(pg, '105')
        apag.esperar_edicoes(pg, job, gid, 2)
        pg.evaluate(apag.QUADROS, 2)  # numero-neutro: quadros, o palco se ajusta (ResizeObserver e o quadro seguinte)
        duas = pg.evaluate(JS_MEDIDAS)
        assert len(pg.evaluate(apag.MSG)) > 100  # numero-neutro: a frase longa do Tamanho
        assert sem_frase['barra'] == uma['barra'] == duas['barra'], (sem_frase, uma, duas)
        assert uma['palco'] == duas['palco'], (uma, duas)
