# -*- coding: utf-8 -*-
"""F5 da critica da tela de 10/12 (0.33.0), "Funções mais rápidas", no Chromium.

Cada decisao do Duda de 11/12 tem um caso aqui:
  - 2.1: a grade abre com os grupos do tipo da camada (texto: Texto; imagem: Imagem e fundo e Marca; pasta: tudo) e
    o resto fica atras de "Outras funções (N)", com N certo. A funcao propria de fora abre o resto sem mudar a ordem
    da frente; a funcao herdada da pasta nao abre;
  - S10: a explicacao de cada funcao e a do dono (vapt.vocabulario.funcoes_de_camada.TEXTO), pelo aria-describedby
    e sem title, num lugar de altura fixa: a grade nao se mexe com o mouse em nenhuma funcao (1280 e 1024);
  - 2.4: o nome sob o mouse ou com o foco fica marcado no KV; ao sair, voltam as escolhidas;
  - 2.5: Shift e Ctrl com clique e o botao "Escolher várias"; um clique numa funcao vale para todas, coberta
    inclusive, num POST so; a pasta no meio do trecho do Shift fica de fora; Esc volta a uma camada so; a seta, na
    escolha de varias, so leva o foco, e Shift com seta estende; aria-current so na atual, aria-pressed nas escolhidas;
    depois de trocar de prancheta, a seta anda um nome so (os ouvintes de teclado eram ligados de novo);
  - S7 e S8: "Copiar o pedido" poe "quero sugestões" na area de transferencia e diz "Copiado..."; a falha da copia
    diz a frase de reserva; a frase e o aviso da miniatura aparecem nas mesmas condicoes de antes;
  - 2.8: o aviso "Mais N" com N certo (1 e 2), fora de #faltam e de #arvore-conta, numa regiao viva que existe desde a
    partida, por 7 s, e parado com o mouse sobre o Faltam ou sobre o aviso; com a subida maior que os pedidos
    novos, vale o menor;
  - os textos novos da pagina.
Da revisao da F5: o foco que fica no painel depois de "Tirar a função"; a caixa da explicacao fora da regiao viva; o
nome que sai da escolha segue marcado no KV; a coberta decidida sem pendencia na escolha de varias; o Cmd (Meta)
como o Ctrl; o mapa dos grupos por tipo de camada contra o laudo; a borda no alto contraste; a legenda do KV inteira
na janela estreita.
Tudo sintetico: o KV hostil com duas camadas cobertas (apoio.foto_da_tela.psd_com_cobertas) e o KV do relato, com
duas pranchetas (sinteticos.kv_relato)."""
import contextlib
import json
import re
import shutil
import time

import pytest

from apoio import foto_da_tela as afot
from apoio import material as amat
from apoio import pagina as apag
from apoio import partida as apar
from apoio import servidor as asrv
from sinteticos import kv_relato as kr
from vapt import contratos
from vapt.chromium import navegador
from vapt.tela import atos as ta
from vapt.tela import estatico
from vapt.tela import estado as te
from vapt.tela import funcoes as tf
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts
from vapt.vocabulario import funcoes_de_camada as vf

TEXTO, IMAGEM = amat.NOME_APOIO, 'quadrado-sintetico'
PASTA, NA_PASTA, LINHA = amat.NOME_FORM, amat.NOME_IMG, 'linha-sintetica'
SOLTO, FUNDO = 'solto-sintetico', 'fundo-sintetico'
INVERTIDA, ACEITA = afot.COBERTA_INVERTIDA, afot.COBERTA_ACEITA
ORDEM = ['base', 'marca', 'texto', 'global', 'fora', 'indeterminado']
MAIS = 'Mais %d: a função nova pede tamanho e âncora no passo 3.'

# os grupos de funcao a vista (fora de um pai escondido) e todos, na ordem do painel
JS_GRUPOS = '''() => Array.from(document.querySelectorAll("#detalhe .classe-funcao"))
  .filter(s => !s.closest("[hidden]")).map(s => s.dataset.classe)'''
JS_TODOS_OS_GRUPOS = '() => Array.from(document.querySelectorAll("#detalhe .classe-funcao")).map(s => s.dataset.classe)'
# os nomes da lista com aria-current e com aria-pressed="true"
JS_ATUAL = '''() => Array.from(document.querySelectorAll("#arvore button[aria-current]"))
  .map(b => b.querySelector(".nome").textContent)'''
JS_ESCOLHIDAS = '''() => Array.from(document.querySelectorAll('#arvore button[aria-pressed="true"]'))
  .map(b => b.querySelector(".nome").textContent)'''
JS_COM_PRESSED = '() => document.querySelectorAll("#arvore button[aria-pressed]").length'
JS_FOCO = '() => { const n = document.activeElement.querySelector(".nome"); return n ? n.textContent : null; }'
# as marcas no KV: a caixa de cada uma, na ordem
JS_MARCAS = '''() => Array.from(document.querySelectorAll("#palco-kv .marca-peca"))
  .map(m => [m.style.left, m.style.top, m.style.width, m.style.height].join(" ")).sort()'''
JS_PASSANDO = '() => document.getElementById("palco-kv").classList.contains("passando")'
# o topo e a altura de um no, medidos dentro do painel que rola (o mouse pode rolar o painel)
JS_NO_PAINEL = '''s => { const d = document.getElementById("detalhe");
  const r = document.querySelector(s).getBoundingClientRect();
  return [Math.round(r.top - d.getBoundingClientRect().top + d.scrollTop), Math.round(r.height)]; }'''
# o elemento com o foco: a tag e o texto quando ele esta no painel, so a tag quando esta fora
JS_FOCO_NO_PAINEL = '''() => { const a = document.activeElement;
  return document.getElementById("detalhe").contains(a) ? [a.tagName, a.textContent] : a.tagName; }'''
JS_MAIS = '''() => { const m = document.getElementById("mais-faltam");
  return m ? {texto: m.textContent, visivel: m.classList.contains("visivel"), papel: m.getAttribute("role"),
              escondido: m.hidden, no_faltam: document.getElementById("faltam").contains(m),
              na_conta: document.getElementById("arvore-conta").contains(m)} : null; }'''


@pytest.fixture(scope='module')
def modelo(tmp_path_factory):
    """O job novo sem briefing com o KV das duas camadas cobertas; cada teste trabalha numa copia."""
    job, _funcoes = apar.criar(tmp_path_factory.mktemp('rapidas'), psd=afot.psd_com_cobertas)
    return job


@pytest.fixture
def job(modelo, tmp_path):
    destino = tmp_path / 'job'
    shutil.copytree(modelo, destino)
    return destino


def _ids(job):
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    return {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}


@contextlib.contextmanager
def _tela(pw, job, janela=(1280, 800), conteudo=None):
    """O passo 2 aberto e parado, com a area de transferencia liberada para a origem da tela. Junta os POST de
    /api/rascunho (o corpo de cada um) e os erros da pagina, que nao podem existir."""
    conteudo = conteudo or te.montar(job)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo)) as srv:
        nav = apag.lancar(pw)
        try:
            ctx = nav.new_context(viewport={'width': janela[0], 'height': janela[1]}, device_scale_factor=1,
                                  reduced_motion='reduce')
            ctx.grant_permissions(['clipboard-read', 'clipboard-write'], origin=srv.origem)
            apag.entrar(ctx, srv)
            pg = ctx.new_page()
            # a pagina registrada no apoio, que conta os pedidos em voo (apag.rede_ociosa)
            p = apag.Pagina(ctx, pg, srv)
            pg.on('request', p._saiu)
            pg.on('requestfinished', p._voltou)
            pg.on('requestfailed', p._voltou)
            erros, posts = [], []
            pg.on('pageerror', lambda e: erros.append(str(e)))
            pg.on('request', lambda r: posts.append(json.loads(r.post_data))
                  if r.method == 'POST' and r.url.endswith('/api/rascunho') else None)
            pg.goto(srv.url_pagina, wait_until='load')
            apag.esperar(pg, apag.JS_PRONTO)
            apag.passo(pg, 'funcoes')
            afot.assentar(pg)
            pg.posts = posts
            yield pg
            assert not erros, erros
        finally:
            nav.close()


def _nome(lid):
    return '#arvore button[data-camada="%d"]' % lid


def _chip(f):
    return '#detalhe button[data-funcao="%s"]' % f


def _longe(pg):
    v = pg.viewport_size
    pg.mouse.move(v['width'] - 3, v['height'] - 3)


def _faltam(pg):
    t = pg.text_content('#faltam')
    return 1 if t == 'Falta 1' else int(t.split()[-1])


def _fora_da_frente(frente):
    return sum(1 for f in vf.FUNCOES if f.classe not in frente)


def _rascunho(job):
    return json.loads((job / tr.ARQUIVO).read_text(encoding='utf-8'))


# ------------------------------------------------------------------ 2.1: os grupos do tipo primeiro
def test_grupos_da_frente_por_tipo_e_outras_com_o_numero(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        # texto: so Texto na frente; o resto atras do botao, fechado, com as 14 de fora
        pg.click(_nome(ids[TEXTO]))
        assert pg.evaluate(JS_GRUPOS) == ['texto']
        assert pg.evaluate(JS_TODOS_OS_GRUPOS) == ['texto', 'base', 'marca', 'global', 'fora', 'indeterminado']
        assert pg.text_content('#abrir-outras') == 'Outras funções (%d)' % _fora_da_frente({'texto'}) == \
            'Outras funções (14)'
        assert pg.get_attribute('#abrir-outras', 'aria-expanded') == 'false'
        assert pg.get_attribute('#abrir-outras', 'aria-controls') == 'outras-funcoes'
        # nenhuma funcao some: as de tras ficam no painel, so escondidas
        assert pg.evaluate('() => document.querySelectorAll("#detalhe button[data-funcao]").length') == len(vf.IDS)
        pg.click('#abrir-outras')
        assert pg.get_attribute('#abrir-outras', 'aria-expanded') == 'true'
        assert pg.evaluate(JS_GRUPOS) == ['texto', 'base', 'marca', 'global', 'fora', 'indeterminado']
        pg.click('#abrir-outras')
        assert pg.evaluate(JS_GRUPOS) == ['texto']
        # imagem: Imagem e fundo e Marca, com as 11 de fora
        pg.click(_nome(ids[IMAGEM]))
        assert pg.evaluate(JS_GRUPOS) == ['base', 'marca']
        assert pg.text_content('#abrir-outras') == 'Outras funções (%d)' % _fora_da_frente({'base', 'marca'}) == \
            'Outras funções (11)'
        assert pg.get_attribute('#abrir-outras', 'aria-expanded') == 'false'
        # pasta: tudo aberto, na ordem fixa, sem o botao
        pg.click(_nome(ids[PASTA]))
        assert pg.evaluate(JS_GRUPOS) == ORDEM
        assert pg.query_selector('#abrir-outras') is None
        # texto e imagem juntos: a frente soma os grupos dos dois, na ordem fixa
        pg.click(_nome(ids[TEXTO]))
        pg.click(_nome(ids[IMAGEM]), modifiers=['Control'])
        assert pg.evaluate(JS_GRUPOS) == ['base', 'marca', 'texto']
        assert pg.text_content('#abrir-outras') == 'Outras funções (%d)' % _fora_da_frente({'base', 'marca', 'texto'})


# a foto escrita a mao do 2.1: o tipo da camada (laudo/1) e os grupos que abrem primeiro. Pasta (grupo), prancheta
# e outro tipo ficam fora do mapa e mostram todos os grupos
FOTO_GRUPOS_DO_TIPO = {
    'texto': ['texto'], 'pixel': ['base', 'marca'], 'smart_embutido': ['base', 'marca'],
    'smart_linkado': ['base', 'marca'], 'forma': ['base', 'marca'], 'cor_solida': ['base', 'marca'],
    'preenchimento': ['base', 'marca'], 'ajuste': ['global'],
}
TIPOS_COM_TUDO = {'grupo', 'prancheta', 'outro'}


def test_mapa_dos_grupos_por_tipo_de_camada_e_o_do_laudo():
    """Os KVs sinteticos nao tem camada de ajuste nem de tipo outro: o mapa do tela.js e conferido pela fonte."""
    js = (estatico.PASTA_TELA / 'tela.js').read_text(encoding='utf-8')
    corpo = re.search(r'const CLASSES_DO_TIPO = \{(.*?)\};', js, re.S).group(1)
    mapa = {t: re.findall(r"'(\w+)'", cs) for t, cs in re.findall(r'(\w+): \[([^\]]*)\]', corpo)}
    assert len(mapa) == corpo.count(':')
    assert mapa == FOTO_GRUPOS_DO_TIPO
    esquema = json.loads((contratos.PASTA_ESQUEMAS / 'laudo-1.json').read_text(encoding='utf-8'))
    tipos = set(esquema['$defs']['camada']['properties']['tipo']['enum'])
    assert set(mapa) | TIPOS_COM_TUDO == tipos and not set(mapa) & TIPOS_COM_TUDO
    assert {c for cs in mapa.values() for c in cs} <= {f.classe for f in vf.FUNCOES}


def test_funcao_de_fora_abre_outras_sem_mudar_a_ordem_e_a_herdada_nao_abre(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        pg.click(_nome(ids[TEXTO]))
        pg.click('#abrir-outras')
        antes = (pg.evaluate(JS_TODOS_OS_GRUPOS), pg.evaluate(JS_NO_PAINEL, _chip('grafismo')))
        pg.click(_chip('grafismo'))
        # a grade nao pula: a mesma ordem, o chip no mesmo lugar e o resto aberto
        assert (pg.evaluate(JS_TODOS_OS_GRUPOS), pg.evaluate(JS_NO_PAINEL, _chip('grafismo'))) == antes
        assert pg.get_attribute('#abrir-outras', 'aria-expanded') == 'true'
        assert pg.get_attribute(_chip('grafismo'), 'aria-pressed') == 'true'
        # reaberta, a camada com funcao de fora mostra Texto primeiro e o resto aberto
        pg.click(_nome(ids[IMAGEM]))
        pg.click(_nome(ids[TEXTO]))
        assert pg.evaluate(JS_TODOS_OS_GRUPOS)[0] == 'texto'
        assert pg.evaluate(JS_GRUPOS) == ['texto', 'base', 'marca', 'global', 'fora', 'indeterminado']
        assert pg.get_attribute('#abrir-outras', 'aria-expanded') == 'true'
        # a funcao herdada da pasta (Fundo, de fora do Texto) nao abre tudo
        pg.click(_nome(ids[PASTA]))
        pg.click(_chip('fundo'))
        pg.click(_nome(ids[NA_PASTA]))
        assert 'da pasta' in pg.inner_text(_nome(ids[NA_PASTA]))
        assert pg.evaluate(JS_GRUPOS) == ['texto']
        assert pg.get_attribute('#abrir-outras', 'aria-expanded') == 'false'


# ------------------------------------------------------------------ S10: a explicacao de cada funcao
@pytest.mark.parametrize('largura, altura', [(1280, 800), (1024, 768)])
def test_explicacao_de_cada_funcao_e_a_do_dono_e_a_grade_fica_parada(pw, job, largura, altura):
    ids = _ids(job)
    with _tela(pw, job, janela=(largura, altura)) as pg:
        pg.click(_nome(ids[PASTA]))
        _longe(pg)
        caixa, grade = '#detalhe .explica-funcao', '#detalhe .classe-funcao'
        assert pg.text_content('#detalhe .explica-linha.atual') == 'Passe o mouse numa função para ver o que ela faz.'
        # a caixa fica dentro da regiao viva do painel: ela sai da arvore de acessibilidade, e o leitor le a explicacao
        # so pelo aria-describedby, sem anuncio a cada troca
        assert pg.get_attribute('#detalhe', 'aria-live') == 'polite'
        assert pg.get_attribute(caixa, 'aria-hidden') == 'true'
        parada = {(tuple(pg.evaluate(JS_NO_PAINEL, caixa)), tuple(pg.evaluate(JS_NO_PAINEL, grade)))}
        # nada de title na grade: o leitor de tela le a explicacao uma vez, pelo aria-describedby
        assert pg.evaluate('() => document.querySelectorAll("#detalhe .grade-funcoes [title]").length') == 0
        for f in vf.IDS:
            ref = pg.get_attribute(_chip(f), 'aria-describedby')
            assert ref and pg.evaluate('i => document.getElementById(i).textContent', ref) == vf.TEXTO[f], f
            pg.hover(_chip(f))
            assert pg.text_content('#detalhe .explica-linha.atual') == vf.TEXTO[f], f
            parada.add((tuple(pg.evaluate(JS_NO_PAINEL, caixa)), tuple(pg.evaluate(JS_NO_PAINEL, grade))))
        _longe(pg)
        parada.add((tuple(pg.evaluate(JS_NO_PAINEL, caixa)), tuple(pg.evaluate(JS_NO_PAINEL, grade))))
        assert len(parada) == 1, parada
        # com o foco, a mesma linha
        pg.focus(_chip('cta'))
        assert pg.text_content('#detalhe .explica-linha.atual') == vf.TEXTO['cta']
        # a explicacao vem da tabela da pagina, igual a do dono
        assert pg.evaluate('() => JSON.parse(document.querySelector("meta[name=vapt-vocabulario]").content)'
                           '.funcoes.map(f => [f.id, f.texto])') == [[i, vf.TEXTO[i]] for i in vf.IDS]


# ------------------------------------------------------------------ 2.4: a marca no KV
def test_marca_no_kv_ao_passar_o_mouse_e_com_o_foco_e_a_volta_as_escolhidas(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        pg.click(_nome(ids[IMAGEM]))
        _longe(pg)
        do_quadrado = pg.evaluate(JS_MARCAS)
        pg.click(_nome(ids[TEXTO]))
        _longe(pg)
        do_texto = pg.evaluate(JS_MARCAS)
        assert do_quadrado and do_texto and do_quadrado != do_texto
        assert not pg.evaluate(JS_PASSANDO)
        # o mouse num nome que nao esta escolhido marca a camada dele, tracejada
        pg.hover(_nome(ids[IMAGEM]))
        assert pg.evaluate(JS_MARCAS) == do_quadrado and pg.evaluate(JS_PASSANDO)
        assert pg.evaluate(JS_ATUAL) == [TEXTO]
        _longe(pg)
        assert pg.evaluate(JS_MARCAS) == do_texto and not pg.evaluate(JS_PASSANDO)
        # o foco num nome tambem marca, e a escolha nao muda
        pg.focus(_nome(ids[IMAGEM]))
        assert pg.evaluate(JS_MARCAS) == do_quadrado and pg.evaluate(JS_PASSANDO)
        assert pg.evaluate(JS_ATUAL) == [TEXTO]
        pg.focus('#arvore-busca')
        assert pg.evaluate(JS_MARCAS) == do_texto and not pg.evaluate(JS_PASSANDO)
        # a pasta sob o mouse marca as camadas de dentro
        pg.hover(_nome(ids[PASTA]))
        assert pg.get_attribute('#palco-kv', 'data-marcadas') == '2'
        _longe(pg)
        assert pg.evaluate(JS_MARCAS) == do_texto
        # com Escolher várias, o nome com o foco que sai da escolha segue marcado no KV, tracejado
        pg.click(_nome(ids[TEXTO]))
        pg.click('#arvore-varias')
        pg.click(_nome(ids[IMAGEM]))
        _longe(pg)
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO, IMAGEM] and pg.evaluate(JS_FOCO) == IMAGEM
        pg.keyboard.press('Enter')
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO] and pg.evaluate(JS_FOCO) == IMAGEM
        assert pg.evaluate(JS_MARCAS) == do_quadrado and pg.evaluate(JS_PASSANDO)
        # posto de volta, o KV mostra as escolhidas; o foco fora da lista volta a escolhida
        pg.keyboard.press('Enter')
        assert pg.get_attribute('#palco-kv', 'data-marcadas') == '2' and not pg.evaluate(JS_PASSANDO)
        pg.keyboard.press('Enter')
        pg.focus('#arvore-busca')
        assert pg.evaluate(JS_MARCAS) == do_texto and not pg.evaluate(JS_PASSANDO)
        # com o mouse: o clique que tira o nome deixa a marca dele, porque o mouse segue em cima
        pg.click(_nome(ids[IMAGEM]))
        pg.click(_nome(ids[IMAGEM]))
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO]
        assert pg.evaluate(JS_MARCAS) == do_quadrado and pg.evaluate(JS_PASSANDO)


# ------------------------------------------------------------------ 2.5: varias camadas de uma vez
def test_shift_e_ctrl_um_clique_grava_todas_num_post_so_e_a_coberta_sai_da_pendencia(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        pg.click(_nome(ids[TEXTO]))
        assert pg.evaluate(JS_COM_PRESSED) == 0
        # Shift: do texto ate a coberta, na ordem da lista; Ctrl soma a de cima
        pg.click(_nome(ids[INVERTIDA]), modifiers=['Shift'])
        pg.click(_nome(ids[SOLTO]), modifiers=['Control'])
        assert pg.text_content('#detalhe h2') == '4 camadas escolhidas'
        assert pg.evaluate(JS_ESCOLHIDAS) == [SOLTO, TEXTO, IMAGEM, INVERTIDA]
        # aria-current so na atual (a ultima clicada); as outras so com aria-pressed
        assert pg.evaluate(JS_ATUAL) == [SOLTO]
        assert pg.evaluate(JS_COM_PRESSED) == pg.evaluate('() => document.querySelectorAll("#arvore button").length')
        assert pg.text_content('#detalhe .nomes-escolhidas') == '%s, %s, %s e %s.' % (SOLTO, TEXTO, IMAGEM, INVERTIDA)
        assert pg.text_content('#detalhe .nota-varias') == 'Para voltar a uma camada só, clique num nome ou aperte Esc.'
        assert 'Camada coberta no KV' in pg.inner_text('#detalhe')
        afot.assentar(pg)
        n = len(pg.posts)
        pg.click(_chip('grafismo'))
        afot.assentar(pg)
        # um POST so, com as quatro funcoes
        novos = pg.posts[n:]
        assert len(novos) == 1, len(novos)
        assert {k: v['funcao'] for k, v in novos[0]['funcoes'].items()} == \
            {str(ids[x]): 'grafismo' for x in (SOLTO, TEXTO, IMAGEM, INVERTIDA)}
        assert {k: v['funcao'] for k, v in _rascunho(job)['funcoes'].items()} == \
            {str(ids[x]): 'grafismo' for x in (SOLTO, TEXTO, IMAGEM, INVERTIDA)}
        assert pg.text_content('#detalhe .estado-funcao') == 'Todas com a função grafismo.'
        assert pg.text_content('#detalhe .tirar') == 'Tirar a função de todas'
        # a coberta escolhida saiu da pendencia; a outra fica
        cobertas = [d for _g, t, d in afot.ler_faltam(pg)['itens'] if t == afot.TEXTO_COBERTA]
        assert cobertas == [ACEITA]
        # o clique sem tecla volta a uma camada so
        pg.click(_nome(ids[TEXTO]))
        assert pg.evaluate(JS_COM_PRESSED) == 0 and pg.evaluate(JS_ATUAL) == [TEXTO]
        assert pg.text_content('#detalhe .tirar') == 'Tirar a função'
        # o Cmd do Mac (Meta) soma como o Ctrl, como diz a dica
        pg.click(_nome(ids[IMAGEM]), modifiers=['Meta'])
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO, IMAGEM] and pg.evaluate(JS_ATUAL) == [IMAGEM]


def test_pasta_no_meio_do_shift_fica_de_fora_e_entra_na_ponta(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        pg.click(_nome(ids[IMAGEM]))
        pg.click(_nome(ids[LINHA]), modifiers=['Shift'])
        assert pg.evaluate(JS_ESCOLHIDAS) == [IMAGEM, INVERTIDA, ACEITA, LINHA]
        assert pg.text_content('#detalhe h2') == '4 camadas escolhidas'
        assert pg.get_attribute(_nome(ids[PASTA]), 'aria-pressed') == 'false'
        # o trecho que termina na pasta leva a pasta
        pg.click(_nome(ids[IMAGEM]))
        pg.click(_nome(ids[PASTA]), modifiers=['Shift'])
        assert pg.evaluate(JS_ESCOLHIDAS) == [IMAGEM, INVERTIDA, ACEITA, PASTA]
        assert pg.text_content('#detalhe h2') == '3 camadas e 1 pasta escolhidas'


def test_escolher_varias_e_esc_volta_a_uma_camada_so(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        assert pg.text_content('#arvore-varias') == 'Escolher várias'
        assert pg.get_attribute('#arvore-varias', 'aria-pressed') == 'false'
        assert pg.text_content('#arvore-varias-dica') == 'Ou clique com Shift ou Ctrl (Cmd no Mac).'
        pg.click(_nome(ids[TEXTO]))
        pg.click('#arvore-varias')
        assert pg.get_attribute('#arvore-varias', 'aria-pressed') == 'true'
        assert pg.text_content('#arvore-varias-dica') == 'Cada clique põe ou tira uma camada.'
        # ligado, o clique simples poe e tira
        pg.click(_nome(ids[IMAGEM]))
        pg.click(_nome(ids[FUNDO]))
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO, IMAGEM, FUNDO]
        pg.click(_nome(ids[IMAGEM]))
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO, FUNDO]
        assert pg.text_content('#detalhe .nota-varias') == \
            'Para voltar a uma camada só, desligue Escolher várias ou aperte Esc.'
        # Esc num campo de escrever nao faz nada
        pg.focus('#arvore-busca')
        pg.keyboard.press('Escape')
        assert pg.evaluate(JS_ESCOLHIDAS) == [TEXTO, FUNDO]
        # Esc com o foco no painel: uma camada so, a atual, com o foco no nome dela, e o botao desligado
        pg.focus(_chip('grafismo'))
        pg.keyboard.press('Escape')
        assert pg.get_attribute('#arvore-varias', 'aria-pressed') == 'false'
        assert pg.evaluate(JS_COM_PRESSED) == 0 and pg.evaluate(JS_ATUAL) == [FUNDO]
        assert pg.evaluate(JS_FOCO) == FUNDO
        assert pg.text_content('#detalhe h2') == FUNDO
        # Esc tambem na lista, com Ctrl; desligar o botao com varias volta a ultima clicada
        pg.click(_nome(ids[SOLTO]), modifiers=['Control'])
        pg.keyboard.press('Escape')
        assert pg.evaluate(JS_ATUAL) == [SOLTO] and pg.evaluate(JS_COM_PRESSED) == 0
        pg.click('#arvore-varias')
        pg.click(_nome(ids[TEXTO]))
        pg.click('#arvore-varias')
        assert pg.evaluate(JS_ATUAL) == [TEXTO] and pg.evaluate(JS_COM_PRESSED) == 0


def test_seta_na_escolha_de_varias_so_leva_o_foco_e_shift_estende(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        # uma camada so: a seta escolhe o nome de baixo
        pg.click(_nome(ids[SOLTO]))
        pg.keyboard.press('ArrowDown')
        assert pg.evaluate(JS_FOCO) == TEXTO and pg.evaluate(JS_ATUAL) == [TEXTO]
        # varias: a seta so leva o foco, e a escolha fica
        pg.click(_nome(ids[SOLTO]), modifiers=['Control'])
        pg.click(_nome(ids[IMAGEM]), modifiers=['Control'])
        assert pg.evaluate(JS_ESCOLHIDAS) == [SOLTO, TEXTO, IMAGEM]
        pg.keyboard.press('ArrowDown')
        assert pg.evaluate(JS_FOCO) == INVERTIDA
        assert pg.evaluate(JS_ESCOLHIDAS) == [SOLTO, TEXTO, IMAGEM] and pg.evaluate(JS_ATUAL) == [IMAGEM]
        # Shift com seta estende o trecho do ponto de partida (a ultima clicada) ate o nome novo
        pg.keyboard.press('Shift+ArrowDown')
        assert pg.evaluate(JS_FOCO) == ACEITA
        assert pg.evaluate(JS_ESCOLHIDAS) == [IMAGEM, INVERTIDA, ACEITA]


def test_seta_anda_um_nome_so_depois_de_trocar_de_prancheta(pw, tmp_path):
    job, _ids_relato, quadros = _relato(tmp_path)
    with _tela(pw, job) as pg:
        nomes = pg.evaluate('() => Array.from(document.querySelectorAll("#arvore button[data-camada]"))'
                            '.map(b => b.querySelector(".nome").textContent)')
        assert len(nomes) >= 3
        for quadro in (quadros['02'], quadros['01']):
            apag.passo(pg, 'lido')
            apag.clicar(pg, '#lido-quadros button[data-quadro="%s"]' % quadro)
            afot.assentar(pg)
        apag.passo(pg, 'funcoes')
        afot.assentar(pg)
        assert pg.evaluate('() => Array.from(document.querySelectorAll("#arvore button[data-camada]"))'
                           '.map(b => b.querySelector(".nome").textContent)') == nomes
        pg.click('#arvore button[data-camada]')
        pg.keyboard.press('ArrowDown')
        assert pg.evaluate(JS_FOCO) == nomes[1] and pg.evaluate(JS_ATUAL) == [nomes[1]]


def _relato(tmp_path):
    """O KV do relato com o rascunho na prancheta "01" (como test_tela_passo_2_do_servidor._relato, sem funcao)."""
    job, ids, laudo = kr.criar(tmp_path)
    apar.antes(job)
    quadros = {q['nome']: q['id'] for q in laudo['documento']['quadros']}
    _conteudo, s = apar.servidor(job)
    try:
        biscoito = asrv.entrar(s)
        p1 = apar.passo_1(apar.estado(s, biscoito), quadro=quadros['01'])
        assert apar.rascunho(s, biscoito, {}, dict({'funcoes': {}, 'design': {}}, **p1)) == 200
    finally:
        s.parar()
    return job, ids, quadros


# ------------------------------------------------------------------ S7 e S8: o pedido de sugestoes e o aviso
def test_copiar_o_pedido_poe_quero_sugestoes_na_area_de_transferencia(pw, job):
    with _tela(pw, job) as pg:
        assert tf.FRASE_PEDIR_SUGESTOES in pg.inner_text('#detalhe')
        assert tf.AVISO_MINIATURA in pg.inner_text('#detalhe')
        assert pg.get_attribute('#copiar-pedido', 'aria-describedby') == 'pedir-frase'
        # a regiao viva do aviso ja existe, vazia, antes do clique
        assert pg.evaluate('() => { const s = document.querySelector("#detalhe .pedido-copiado");'
                           ' return [s.getAttribute("role"), s.textContent, s.getClientRects().length > 0]; }') == \
            ['status', '', True]
        pg.click('#copiar-pedido')
        pg.wait_for_selector('#detalhe .pedido-copiado:not(.falhou):not(:empty)')
        assert pg.text_content('#detalhe .pedido-copiado') == 'Copiado. Cole no chat do Claude.'
        assert pg.evaluate('() => navigator.clipboard.readText()') == 'quero sugestões'


def test_copia_que_falha_diz_a_frase_de_reserva(pw, job):
    with _tela(pw, job) as pg:
        pg.evaluate('() => { navigator.clipboard.writeText = () => Promise.reject(new Error("recusada")); '
                    'document.execCommand = () => false; }')
        pg.click('#copiar-pedido')
        pg.wait_for_selector('#detalhe .pedido-copiado.falhou:not(:empty)')
        assert pg.text_content('#detalhe .pedido-copiado') == 'Não deu para copiar. Escreva ao Claude: quero sugestões'


def test_frase_e_aviso_nas_mesmas_condicoes_de_antes(pw, job):
    """O painel sem camada, com escrita e sem sugestao: a frase, o botao e o aviso. Com uma camada, nenhum. As
    sugestoes chegadas e mostradas ficam em test_tela_funcoes.py."""
    ids = _ids(job)
    with _tela(pw, job) as pg:
        assert pg.query_selector('#copiar-pedido') is not None
        pg.click(_nome(ids[TEXTO]))
        texto = pg.inner_text('#detalhe')
        assert tf.FRASE_PEDIR_SUGESTOES not in texto and tf.AVISO_MINIATURA not in texto
        assert pg.query_selector('#copiar-pedido') is None


def test_janela_so_de_ver_sem_escolher_varias_e_sem_pedido(pw, job):
    """Na janela so de ver nada se escolhe em lote: o botao e a dica saem, e o Shift escolhe uma camada so. A frase e
    o aviso da miniatura tambem nao aparecem ali (sem escrita e sem sugestao), como antes."""
    ids = _ids(job)
    navegador.apontar_playwright()
    with ts.ServidorTela(te.montar(job)) as srv:
        nav = apag.lancar(pw)
        try:
            pg = apag.Pagina.abrir(nav, srv, janela=(1280, 800), passo='funcoes').pg
            afot.assentar(pg)
            assert pg.evaluate('() => document.getElementById("arvore-varias").parentNode.hidden') is True
            texto = pg.inner_text('#detalhe')
            assert 'Nesta janela a tela só mostra.' in texto
            assert tf.FRASE_PEDIR_SUGESTOES not in texto
            assert tf.AVISO_MINIATURA not in texto
            pg.click(_nome(ids[TEXTO]))
            pg.click(_nome(ids[IMAGEM]), modifiers=['Shift'])
            assert pg.evaluate(JS_COM_PRESSED) == 0 and pg.evaluate(JS_ATUAL) == [IMAGEM]
            pg.click(_nome(ids[TEXTO]), modifiers=['Control'])
            assert pg.evaluate(JS_COM_PRESSED) == 0 and pg.evaluate(JS_ATUAL) == [TEXTO]
        finally:
            nav.close()


# ------------------------------------------------------------------ 2.8: o aviso "Mais N"
def test_mais_n_com_o_numero_certo_fora_do_faltam_e_da_conta(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        # a regiao viva nasce vazia, na partida, sem hidden
        assert pg.evaluate(JS_MAIS) == {'texto': '', 'visivel': False, 'papel': 'status', 'escondido': False,
                                        'no_faltam': False, 'na_conta': False}
        # uma funcao nova numa camada sem funcao: o Faltam sobe 1 (2 pedidos novos, 1 camada a menos)
        pg.click(_nome(ids[TEXTO]))
        antes = _faltam(pg)
        pg.click(_chip('texto_de_apoio'))
        pg.wait_for_selector('#mais-faltam.visivel:not(:empty)')
        assert _faltam(pg) == antes + 1
        assert pg.evaluate(JS_MAIS) == {'texto': MAIS % 1, 'visivel': True, 'papel': 'status', 'escondido': False,
                                        'no_faltam': False, 'na_conta': False}
        assert pg.text_content('#faltam') == 'Faltam %d' % (antes + 1)
        assert 'Mais' not in pg.text_content('#arvore-conta')
        # o mouse sobre o Faltam segura o aviso alem dos 7 s; fora dele, o aviso sai
        pg.hover('#faltam')
        pg.wait_for_timeout(7500)
        assert pg.evaluate(JS_MAIS)['visivel']
        _longe(pg)
        pg.wait_for_function('() => !document.getElementById("mais-faltam").classList.contains("visivel")',
                             timeout=5000)
        assert pg.evaluate(JS_MAIS)['texto'] == ''
        # a mesma funcao noutra camada nao pede nada novo: sem aviso
        pg.click(_nome(ids[NA_PASTA]))
        pg.click(_chip('texto_de_apoio'))
        afot.assentar(pg)
        assert pg.evaluate(JS_MAIS)['texto'] == ''
        # duas camadas fora da peca ganham Imagem: o Faltam sobe 2
        for nome in (FUNDO, SOLTO):
            pg.click(_nome(ids[nome]))
            apag.clicar(pg, _chip('fora_da_peca'))
        afot.assentar(pg)
        pg.click(_nome(ids[FUNDO]))
        pg.click(_nome(ids[SOLTO]), modifiers=['Control'])
        antes = _faltam(pg)
        pg.click(_chip('imagem'))
        pg.wait_for_selector('#mais-faltam.visivel:not(:empty)')
        visto = time.monotonic()
        assert _faltam(pg) == antes + 2
        assert pg.evaluate(JS_MAIS)['texto'] == MAIS % 2
        # sem o mouse no Faltam, o aviso fica uns 7 s
        _longe(pg)
        pg.wait_for_function('() => !document.getElementById("mais-faltam").classList.contains("visivel")',
                             timeout=12000)
        assert 6 <= time.monotonic() - visto <= 9
        # o lote conta de uma vez: a funcao nova (2 pedidos) numa camada com funcao e noutra sem funcao (1 a menos) da
        # Mais 1. Gravar camada por camada daria Mais 2 na primeira e nada na segunda
        pg.click(_nome(ids[FUNDO]))
        pg.click(_nome(ids[LINHA]), modifiers=['Control'])
        antes = _faltam(pg)
        pg.click(_chip('grafismo'))
        pg.wait_for_selector('#mais-faltam.visivel:not(:empty)')
        assert _faltam(pg) == antes + 1
        assert pg.evaluate(JS_MAIS)['texto'] == MAIS % 1
        # o mouse sobre o proprio aviso tambem o segura; fora dele, o aviso sai
        pg.hover('#mais-faltam')
        pg.wait_for_timeout(7500)
        assert pg.evaluate(JS_MAIS)['visivel']
        _longe(pg)
        pg.wait_for_function('() => !document.getElementById("mais-faltam").classList.contains("visivel")',
                             timeout=5000)
        # a subida maior que os pedidos novos: de Fora da peca para Outra funcao, o Faltam sobe 3 (a observacao, a
        # regra e a ancora da camada) e os pedidos novos de tamanho e ancora sao 2. O aviso diz o menor
        pg.click(_nome(ids[IMAGEM]))
        pg.click('#abrir-outras')
        pg.click(_chip('fora_da_peca'))
        afot.assentar(pg)
        antes = _faltam(pg)
        pg.click(_chip('indeterminado'))
        pg.wait_for_selector('#mais-faltam.visivel:not(:empty)', timeout=5000)
        assert _faltam(pg) == antes + 3
        assert pg.evaluate(JS_MAIS)['texto'] == MAIS % 2


# ------------------------------------------------------------------ os textos novos da pagina
def test_textos_novos_do_passo_2(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        assert pg.text_content('#detalhe .nota').startswith('Escolha uma ou mais camadas à esquerda.')
        assert pg.text_content('#passo-funcoes .mesa-topo .medida') == \
            'As camadas escolhidas ficam marcadas. Passe o mouse num nome para achar a camada no KV.'
        pg.click(_nome(ids[TEXTO]))
        pg.click(_chip('titulo'))
        assert pg.text_content('#detalhe .tirar') == 'Tirar a função'
        # na camada de dentro, a funcao propria volta a herdar
        pg.click(_nome(ids[PASTA]))
        pg.click(_chip('fundo'))
        pg.click(_nome(ids[NA_PASTA]))
        pg.click(_chip('titulo'))
        assert pg.text_content('#detalhe .tirar') == 'Voltar a herdar da pasta'
        # varias com funcoes diferentes
        pg.click(_nome(ids[TEXTO]))
        pg.click(_nome(ids[IMAGEM]), modifiers=['Control'])
        assert pg.text_content('#detalhe .estado-funcao') == \
            'Hoje elas têm funções diferentes. Um clique abaixo dá a mesma função a todas.'
        assert pg.text_content('#detalhe .tirar') == 'Tirar a função de todas'
        pg.click(_nome(ids[SOLTO]))
        pg.click(_nome(ids[IMAGEM]), modifiers=['Control'])
        assert pg.text_content('#detalhe .estado-funcao') == 'Um clique numa função vale para todas as escolhidas.'
        assert pg.query_selector('#detalhe .tirar') is None
        pg.click(_nome(ids[TEXTO]), modifiers=['Control'])
        assert pg.text_content('#detalhe .estado-funcao') == \
            'Hoje elas têm funções diferentes. Um clique abaixo dá a mesma função a todas.'


# ------------------------------------------------------------------ da revisao da F5
def test_tirar_a_funcao_deixa_o_foco_no_painel(pw, job):
    """O botao de tirar some depois do clique: o foco fica no titulo do painel, e o Tab seguinte entra na grade. Antes
    o foco caia no comeco da pagina."""
    ids = _ids(job)
    with _tela(pw, job) as pg:
        pg.click(_nome(ids[TEXTO]))
        pg.click(_chip('titulo'))
        pg.focus('#detalhe .tirar')
        pg.keyboard.press('Enter')
        afot.assentar(pg)
        assert pg.query_selector('#detalhe .tirar') is None
        assert pg.evaluate(JS_FOCO_NO_PAINEL) == ['H2', TEXTO]
        pg.keyboard.press('Tab')
        assert pg.evaluate('() => !!document.activeElement.closest("#detalhe .grade-funcoes")')
        # com varias, o "Tirar a função de todas"
        pg.click(_nome(ids[IMAGEM]), modifiers=['Control'])
        pg.click(_chip('grafismo'))
        pg.focus('#detalhe .tirar')
        assert pg.text_content('#detalhe .tirar') == 'Tirar a função de todas'
        pg.keyboard.press('Enter')
        afot.assentar(pg)
        assert pg.query_selector('#detalhe .tirar') is None
        assert pg.evaluate(JS_FOCO_NO_PAINEL) == ['H2', '2 camadas escolhidas']
        # o controle que fica no painel segue com o foco, como antes
        pg.focus(_chip('titulo'))
        pg.keyboard.press('Enter')
        afot.assentar(pg)
        assert pg.evaluate('() => document.activeElement.dataset.funcao') == 'titulo'


def test_coberta_decidida_nao_volta_como_pendencia_na_escolha_de_varias(pw, job):
    ids = _ids(job)
    with _tela(pw, job) as pg:
        pg.click(_nome(ids[INVERTIDA]))
        pg.click('#detalhe button[data-coberta="inverte"]')
        afot.assentar(pg)
        cobertas = [d for _g, t, d in afot.ler_faltam(pg)['itens'] if t == afot.TEXTO_COBERTA]
        assert cobertas == [ACEITA]
        pg.click(_nome(ids[IMAGEM]))
        pg.click(_nome(ids[INVERTIDA]), modifiers=['Shift'])
        assert pg.evaluate(JS_ESCOLHIDAS) == [IMAGEM, INVERTIDA]
        assert pg.query_selector('#detalhe .coberta') is None
        # a coberta sem decisao segue na caixa, sozinha
        pg.click(_nome(ids[ACEITA]), modifiers=['Shift'])
        assert pg.evaluate(JS_ESCOLHIDAS) == [IMAGEM, INVERTIDA, ACEITA]
        assert pg.text_content('#detalhe .coberta .nota') == ('Uma das escolhidas, %s, fica atrás de outras no KV. A '
                                                              'função que você escolher abaixo resolve a pendência.'
                                                              % ACEITA)


def test_alto_contraste_da_borda_as_pecas_novas(pw, job):
    """O alto contraste do Windows tira o fundo e a sombra: o cartao do pedido, o "Outras funções", o balao "Mais N"
    e a caixa da explicacao ganham a borda do sistema, e a ponta do balao sai."""
    ids = _ids(job)
    borda = '''s => { const c = getComputedStyle(document.querySelector(s));
      return [c.borderTopStyle, c.borderTopWidth, c.borderTopColor]; }'''
    with _tela(pw, job) as pg:
        pg.emulate_media(forced_colors='active')
        sistema = pg.evaluate('''() => { const p = document.createElement("p"); p.style.color = "CanvasText";
          document.body.appendChild(p); const c = getComputedStyle(p).color; p.remove(); return c; }''')
        assert pg.evaluate(borda, '#detalhe .pedir-sugestoes.passo-pedido') == ['solid', '1px', sistema]
        pg.click(_nome(ids[TEXTO]))
        assert pg.evaluate(borda, '#abrir-outras') == ['solid', '1px', sistema]
        pg.hover(_chip('titulo'))
        assert pg.evaluate(borda, '#detalhe .explica-funcao.lendo')[2] == sistema
        pg.click(_chip('texto_de_apoio'))
        pg.wait_for_selector('#mais-faltam.visivel:not(:empty)')
        assert pg.evaluate(borda, '#mais-faltam') == ['solid', '1px', sistema]
        assert pg.evaluate('() => getComputedStyle(document.getElementById("mais-faltam"), "::before").display') == \
            'none'


@pytest.mark.parametrize('largura, altura', [(1280, 800), (1100, 700), (1024, 700)])
def test_legenda_do_kv_inteira_na_janela_estreita(pw, job, largura, altura):
    """A legenda ensina a passar o mouse num nome. Na janela estreita ela quebra em duas linhas e nao e cortada; a
    1280 fica numa linha so, na pilula de antes."""
    with _tela(pw, job, janela=(largura, altura)) as pg:
        medida = pg.evaluate('''() => { const e = document.querySelector("#passo-funcoes .mesa-topo .medida");
          const t = e.parentNode.getBoundingClientRect(), m = e.closest(".mesa").getBoundingClientRect();
          return {largo: e.scrollWidth <= e.clientWidth, alto: e.scrollHeight <= e.clientHeight,
                  dentro: t.left >= m.left && t.right <= m.right, altura: Math.round(t.height)}; }''')
        assert medida['largo'] and medida['alto'] and medida['dentro'], medida
        if largura == 1280:
            assert medida['altura'] == 32, medida
        else:
            assert medida['altura'] > 32, medida
