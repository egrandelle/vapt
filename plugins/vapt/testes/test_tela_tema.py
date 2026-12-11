# -*- coding: utf-8 -*-
"""0.13.0: o tema claro ou escuro da tela no Chromium, com a pagina de verdade.

Criterios cobertos aqui:
  - sem tema guardado, a tela segue o esquema de cores do sistema (o Chromium em modo escuro): o botao "Tema escuro"
    fica pressionado e a moldura escurece;
  - o texto da peca sem cor propria herda a tinta fixa da peca (#18181b) nos dois temas, nunca a cor do texto da
    moldura: a peca nunca muda com o tema;
  - o clique em "Tema claro" troca o tema na hora e grava a escolha no arquivo de preferencias (fora do job).
Tudo sintetico: o KV A de testes/sinteticos e o arquivo de preferencias em tmp_path.
"""
import time

import pytest

from apoio import moldura as amol
from apoio import pagina as apag
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import preferencias as tpref
from vapt.tela import servidor as ts
from sinteticos import kv_a_b as kv

TINTA_DA_PECA = 'rgb(24, 24, 27)'  # numero-neutro: #18181b, a tinta fixa da peca

# a cor herdada de cada .mundo do palco do KV e a de um trecho sem cor propria (a cor tirada do style, como no run do
# PSD sem FillColor, que o leitor deixa sem cor_hex)
JS_TINTAS = '''() => {
  const mundos = Array.from(document.querySelectorAll("#palco-kv .mundo")).map(m => getComputedStyle(m).color);
  const trecho = document.querySelector("#palco-kv .trecho");
  let herdada = null;
  if (trecho) { trecho.style.color = ""; herdada = getComputedStyle(trecho).color; }
  return {mundos: mundos, herdada: herdada, texto: getComputedStyle(document.body).color};
}'''


@pytest.fixture(scope='module')
def job_kv(tmp_path_factory):
    from vapt.chromium import navegador
    navegador.apontar_playwright()
    return kv.criar_job(tmp_path_factory.mktemp('tema'), 'a')['job']


class _Tela:
    """O servidor da tela com o arquivo de preferencias e a pagina num Chromium com o esquema de cores escolhido."""

    def __init__(self, pw, job, preferencias, esquema):
        conteudo = te.montar(job)
        self.srv = ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo),
                                   preferencias=preferencias)
        self.srv.__enter__()
        self.nav = apag.lancar(pw)
        # a entrada vai pelo pedido do contexto (apoio.pagina): a resposta 204 nao corre mais com a navegacao da pagina,
        # que antes pedia uma tentativa a mais com a maquina carregada
        self.pg = apag.Pagina.abrir(self.nav, self.srv, janela=(1366, 768), passo=None, tema=esquema).pg

    def __enter__(self):
        return self.pg

    def __exit__(self, *exc):
        self.nav.close()
        self.srv.__exit__(None, None, None)


def _pressionado(pg):
    return pg.evaluate('() => Array.from(document.querySelectorAll("#tema [data-tema]"))'
                       '.filter(b => b.getAttribute("aria-pressed") === "true").map(b => b.dataset.tema)')


def _funcoes(pg):
    pg.evaluate('() => document.querySelector("#passos [data-passo=funcoes]").click()')
    # o .mundo entra no palco do KV com as pecas e os trechos ja montados (tela.js, desenharPalco); as cores herdadas
    # nao esperam fonte nem imagem
    apag.esperar(pg, '() => document.querySelector("#palco-kv .mundo") ? "1" : ""')


def test_sem_tema_guardado_segue_o_sistema_e_a_peca_fica_com_a_tinta_dela(pw, job_kv, tmp_path):
    arq = tmp_path / 'dados-plugin' / tpref.ARQUIVO
    arq.parent.mkdir()
    with _Tela(pw, job_kv, arq, 'dark') as pg:
        assert pg.evaluate('() => document.documentElement.getAttribute("data-theme")') is None
        assert _pressionado(pg) == ['dark']
        _funcoes(pg)
        t = pg.evaluate(JS_TINTAS)
        # a moldura escureceu (o texto dela ficou claro), e a peca nao
        assert t['texto'] != TINTA_DA_PECA, t
        assert t['mundos'] and set(t['mundos']) == {TINTA_DA_PECA}, t
        assert t['herdada'] == TINTA_DA_PECA, t
    assert not arq.exists()  # so ver a tela nunca grava preferencia


def test_tema_claro_troca_na_hora_e_fica_guardado(pw, job_kv, tmp_path):
    arq = tmp_path / 'dados-plugin' / tpref.ARQUIVO
    arq.parent.mkdir()
    with _Tela(pw, job_kv, arq, 'dark') as pg:
        # o servidor grava o arquivo antes de responder ao POST /preferencias
        with pg.expect_response('**/preferencias'):
            pg.evaluate('() => document.getElementById("tema-claro").click()')
        apag.esperar(pg, '() => document.documentElement.getAttribute("data-theme") || ""', 'light')
        assert _pressionado(pg) == ['light']
        assert tpref.ler(arq) == 'claro'
        _funcoes(pg)
        t = pg.evaluate(JS_TINTAS)
        assert set(t['mundos']) == {TINTA_DA_PECA} and t['herdada'] == TINTA_DA_PECA, t
    # a proxima janela, ainda com o sistema escuro, abre clara
    with _Tela(pw, job_kv, arq, 'dark') as pg:
        assert pg.evaluate('() => document.documentElement.getAttribute("data-theme")') == 'light'
        assert _pressionado(pg) == ['light']


BLEED = {'light': ('rgba(120, 120, 230, 0.26)', 'rgba(60, 60, 200, 0.55)'),
         'dark': ('rgba(120, 120, 255, 0.2)', 'rgba(150, 150, 255, 0.6)')}


def test_sangria_do_mockup_nos_dois_temas_e_a_peca_nao_muda(job_palco, pw):
    """O formato 400x240 do PSD de test_tela_palco tem o fundo que sangra: a parte de fora fica no tom --bleed, com o
    tracejado --bleed-stroke em volta, nos dois temas. A sangria nunca pega o clique e sai no Ver limpo. A peca dentro
    do formato e a mesma imagem nos dois temas. O selo so de ver fica no rodape, depois do passo."""
    conteudo = te.montar(job_palco)
    fotos = {}
    with ts.ServidorTela(conteudo) as srv:
        nav, pg = apag.pagina_da_tela(pw, srv, 1440, 1000)  # numero-neutro: a janela do mockup
        try:
            r = pg.evaluate(amol.JS_RODAPE)
            assert r['texto'] == 'Só para ver, nada é gravado' and r['estado'] == '', r
            amol.conferir_rodape(r, 1440, 1000)  # numero-neutro: a janela do mockup
            apag.abrir_formato(pg, conteudo['estado'], 'perto')
            # F1 (4.1, 10/12): o Ajustar enquadra a peca; a sangria aparece com o "Ver o que passa da borda"
            pg.evaluate('() => document.getElementById("ver-sangria").click()')
            apag.quadros(pg)
            for tema in ('light', 'dark'):
                # o estilo calculado muda na hora; a pagina abre com o movimento reduzido, sem transicao
                pg.emulate_media(color_scheme=tema)
                s = pg.evaluate(amol.JS_SANGRIA)
                assert s['n'] > 0, s
                bleed, traco = BLEED[tema]
                assert pg.evaluate(amol.JS_COR, '--bleed') == bleed and pg.evaluate(
                    amol.JS_COR, '--bleed-stroke') == traco
                assert all(bleed in f for f in s['fundos']), (tema, s)
                assert set(s['eventos']) == {'none'} and 'fora' not in ' '.join(s['no_ponto']), s
                amol.conferir_traco(s, traco)
                assert s['mundo'] == 'rgb(24, 24, 27)', s
                # o Ver limpo tira a sangria e o tracejado; a foto da peca dentro do formato, sem nada por cima
                pg.evaluate('() => document.getElementById("ver-limpo").click()')  # sincrono (classList.toggle)
                limpo = pg.evaluate(amol.JS_SANGRIA)
                assert set(limpo['limpo']) == {'none'} and limpo['traco'][0] == 'none', limpo
                c = pg.evaluate(amol.JS_CAIXA, '#palco .moldura')
                fotos[tema] = pg.screenshot(clip={'x': c[0] + 2, 'y': c[1] + 2, 'width': c[2] - c[0] - 4,
                                                  'height': c[3] - c[1] - 4})
                pg.evaluate('() => document.getElementById("ver-limpo").click()')
        finally:
            nav.close()
    assert fotos['light'] == fotos['dark']
