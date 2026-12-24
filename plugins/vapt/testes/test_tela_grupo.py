# -*- coding: utf-8 -*-
"""M7b, D1: varios elementos escolhidos juntos no palco andam e mudam de tamanho como um grupo (decisoes-v1.md, 167 e
168; secao 9.8 da arquitetura), escrito antes do codigo.

Criterios de pronto cobertos aqui:
  - mover e escalar aceitam a lista dos elementos do grupo (elementos), com o ponto fixo do escalar em fracao da caixa
    que junta o grupo no formato: cada membro da familia escala o grupo em volta do mesmo ponto dele, e as distancias
    entre os elementos do grupo mudam na mesma razao do tamanho (nada se afasta);
  - a intencao de alinhamento (168) nunca separa o grupo: os elementos do mesmo grupo nao se alinham entre si, e o
    grupo que encosta na linha de outro elemento anda inteiro, tambem o elemento do grupo que nao e de conteudo;
  - o esquema do rascunho e o do briefing aceitam a lista so em mover e escalar, com dois elementos ou mais e sem
    repetir; a previa recusa o elemento que o KV nao tem;
  - a derivacao da familia confirmada e a previa da tela levam o grupo do mesmo jeito: a garrafa, o copo e o circulo
    do packshot sintetico escalam juntos em volta do mesmo ponto em todos os formatos da familia;
  - na tela (Chromium sem janela): Shift+clique, o botao "Escolher vários" e o retangulo de selecao escolhem o grupo;
    arrastar, as setas, Diminuir e Aumentar e o canto da caixa do grupo gravam uma edicao so, com a lista;
  - a linha guia do arraste e a do motor: a previa leva as entradas do encaixe do arquivo de edicao, e a guia
    que aparece antes de soltar e a linha em que o motor encaixa depois de soltar.
Tudo sintetico: laudo montado a mao, PSD sintetico gerado na hora e a fonte de autoteste do motor."""
import copy
import itertools
import json

import pytest

from apoio import leitura as alei
from apoio import job as ajob
from apoio import grupo as agru
from apoio import pagina as apag
from apoio import kv_b as akvb
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.tela import edicao as ed
from vapt.tela import rascunho as tr


# ------------------------------------------------------------------ as edicoes do grupo, sem job
def test_escalar_o_grupo_em_volta_do_mesmo_ponto_em_cada_formato():
    caixas = {'a': [100.0, 40.0, 130.0, 145.0], 'b': [140.0, 90.0, 170.0, 145.0], 'c': [75.0, 30.0, 195.0, 150.0]}
    edicoes = [{'elemento': 'a', 'elementos': ['a', 'b', 'c'], 'acao': 'escalar', 'fator': 0.8, 'fx': 0.5, 'fy': 1.0}]
    for W, H in ((400, 200), (840, 400)):
        depois, apagados, _t, mexidos = ed.aplicar(caixas, edicoes, W, H)
        assert apagados == [] and sorted(mexidos) == ['a', 'b', 'c']
        agru.confere_grupo(caixas, depois, 0.8, 0.5, 1.0, ['a', 'b', 'c'], tol=1e-9)


def test_escalar_o_grupo_sem_ponto_fixo_usa_o_meio_da_caixa_do_grupo():
    caixas = {'a': [0.0, 0.0, 10.0, 10.0], 'b': [90.0, 40.0, 100.0, 50.0]}
    edicoes = [{'elemento': 'a', 'elementos': ['a', 'b'], 'acao': 'escalar', 'fator': 2.0}]
    depois = ed.aplicar(caixas, edicoes, 100, 50)[0]
    agru.confere_grupo(caixas, depois, 2.0, 0.5, 0.5, ['a', 'b'], tol=1e-9)
    # o elemento so continua escalando em volta do meio dele, como antes
    so = ed.aplicar(caixas, [{'elemento': 'a', 'acao': 'escalar', 'fator': 2.0}], 100, 50)[0]
    assert so['a'] == pytest.approx([-5.0, -5.0, 15.0, 15.0]) and so['b'] == caixas['b']


def test_mover_o_grupo_anda_todos_igual_em_proporcao_ao_formato():
    caixas = {'a': [10.0, 20.0, 30.0, 40.0], 'b': [50.0, 60.0, 70.0, 80.0], 'c': [0.0, 0.0, 5.0, 5.0]}
    edicoes = [{'elemento': 'a', 'elementos': ['a', 'b'], 'acao': 'mover', 'dx': 0.1, 'dy': -0.05}]
    depois, _ap, _t, mexidos = ed.aplicar(caixas, edicoes, 200, 400)
    assert depois['a'] == pytest.approx([30.0, 0.0, 50.0, 20.0])
    assert depois['b'] == pytest.approx([70.0, 40.0, 90.0, 60.0])
    assert depois['c'] == caixas['c'] and mexidos == ['a', 'b']


def test_grupo_sem_o_elemento_apagado_escala_o_resto():
    caixas = {'a': [0.0, 0.0, 10.0, 10.0], 'b': [20.0, 0.0, 30.0, 10.0], 'c': [200.0, 200.0, 210.0, 210.0]}
    edicoes = [{'elemento': 'c', 'acao': 'apagar'},
               {'elemento': 'a', 'elementos': ['a', 'b', 'c'], 'acao': 'escalar', 'fator': 2.0, 'fx': 0.0, 'fy': 0.0}]
    depois, apagados, _t, mexidos = ed.aplicar(caixas, edicoes, 400, 400)
    assert apagados == ['c'] and 'c' not in depois and mexidos == ['a', 'b']
    agru.confere_grupo(caixas, depois, 2.0, 0.0, 0.0, ['a', 'b'], tol=1e-9)


def test_grupos_saem_da_ultima_edicao_de_cada_elemento():
    g = [{'elemento': 'a', 'elementos': ['a', 'b', 'c'], 'acao': 'mover', 'dx': 0.0, 'dy': 0.1}]
    assert ed.grupos(g) == [['a', 'b', 'c']]
    # escalar o mesmo grupo depois: continua um grupo so
    assert ed.grupos(g + [dict(g[0], acao='escalar', fator=0.9)]) == [['a', 'b', 'c']]
    # mexer num elemento sozinho tira ele do grupo; o resto continua junto
    assert ed.grupos(g + [{'elemento': 'a', 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}]) == [['b', 'c']]
    # o elemento apagado sai do grupo, e o grupo de um elemento so nao e grupo
    assert ed.grupos(g + [{'elemento': 'b', 'acao': 'apagar'}, {'elemento': 'c', 'acao': 'apagar'}]) == []
    # o texto editado nao mexe no grupo
    assert ed.grupos(g + [{'elemento': 'a', 'acao': 'texto', 'texto': 'X'}]) == [['a', 'b', 'c']]
    assert ed.grupos([{'elemento': 'a', 'acao': 'mover', 'dx': 0.0, 'dy': 0.0}]) == []


def test_alinhamento_nao_separa_o_grupo():
    # a e b sao do mesmo grupo: as esquerdas a 3 px (abaixo da tolerancia de 19 px em 1920) ficam como estao
    caixas = {'a': [100.0, 100.0, 200.0, 150.0], 'b': [103.0, 300.0, 180.0, 350.0]}
    novas, alinhados = ed.normalizar(caixas, ['a', 'b'], 1920, 1080, grupos=[['a', 'b']])
    assert novas == caixas and alinhados == []


def test_grupo_que_encosta_na_linha_de_outro_elemento_anda_inteiro():
    # o grupo, mexido por ultimo, para com b a 4 px da esquerda do titulo t: o grupo inteiro anda os mesmos 4 px ate a
    # linha de t, tambem o circulo c, que nao e de conteudo e vai junto (acompanham); t fica (decisao 185)
    caixas = {'a': [500.0, 600.0, 560.0, 700.0], 'b': [104.0, 400.0, 180.0, 450.0], 't': [100.0, 50.0, 400.0, 90.0]}
    circulo = {'c': [450.0, 380.0, 700.0, 720.0]}
    novas, alinhados = ed.normalizar(caixas, ['a', 'b', 'c'], 1920, 1080, grupos=[['a', 'b', 'c']],
                                     acompanham=circulo)
    assert novas['t'] == caixas['t']
    assert novas['b'][0] == pytest.approx(100.0)
    for k, c in list(caixas.items()) + list(circulo.items()):
        if k != 't':
            assert novas[k] == pytest.approx([c[0] - 4.0, c[1], c[2] - 4.0, c[3]]), k
    assert [(a['elementos'], a['eixo']) for a in alinhados] == [(['b', 't'], 'x')]


def test_grupo_volta_inteiro_para_a_linha_do_kv():
    # no KV, b e t dividiam a esquerda: o grupo mexido volta inteiro para a linha do titulo (a primeira passada)
    caixas = {'a': [500.0, 600.0, 560.0, 700.0], 'b': [104.0, 400.0, 180.0, 450.0], 't': [100.0, 50.0, 400.0, 90.0]}
    kv = {'a': [250.0, 300.0, 280.0, 350.0], 'b': [50.0, 200.0, 90.0, 225.0], 't': [50.0, 25.0, 200.0, 45.0]}
    novas, _a = ed.normalizar(caixas, ['a', 'b'], 1920, 1080, kv_caixas=kv, kv_tamanho=(960, 540),
                              grupos=[['a', 'b']])
    assert novas['t'] == caixas['t']
    assert novas['b'][0] == pytest.approx(100.0) and novas['a'][0] == pytest.approx(496.0)


# ------------------------------------------------------------------ os esquemas
def _rascunho(edicoes):
    return {'esquema': tr.ESQUEMA, 'job_id': '0' * 32, 'laudo_sha256': '0' * 64, 'origem': 'rascunho',
            'atualizado_em': '2026-11-11T10:00:00', 'familias': {'h-1': {'versao': None, 'confirmada': False,
                                                                       'edicoes': edicoes}}}


@pytest.mark.parametrize('edicao, vale', [
    ({'elemento': 'el41', 'elementos': agru.GRUPO, 'acao': 'escalar', 'fator': 0.8, 'fx': 0.5, 'fy': 1.0}, True),
    ({'elemento': 'el41', 'elementos': agru.GRUPO, 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}, True),
    ({'elemento': 'el41', 'elementos': ['el41'], 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}, False),
    ({'elemento': 'el41', 'elementos': ['el41', 'el41'], 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}, False),
    ({'elemento': 'el41', 'elementos': agru.GRUPO, 'acao': 'apagar'}, False),
    ({'elemento': 'el41', 'elementos': agru.GRUPO, 'acao': 'texto', 'texto': 'X'}, False),
    ({'elemento': 'el41', 'elementos': ['el41', 7], 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}, False),
])
def test_esquemas_aceitam_a_lista_do_grupo_so_em_mover_e_escalar(edicao, vale):
    def passa(dado, esquema):
        try:
            contratos.validar(dado, esquema)
            return True
        except contratos.ErroContrato:
            return False
    assert passa(_rascunho([edicao]), tr.ESQUEMA) is vale
    b = agru.briefing([edicao])
    assert passa(b, mb.ESQUEMA) is vale


# ------------------------------------------------------------------ a derivacao da familia confirmada


@pytest.mark.parametrize('fator, fx, fy', [(0.8, 0.5, 1.0), (1.25, 0.0, 1.0), (0.9, 0.5, 0.5)])
def test_derivacao_escala_o_packshot_junto_em_todos_os_membros(fator, fx, fy):
    antes = agru.derivar([])
    grupo = [{'elemento': agru.GRUPO[0], 'elementos': agru.GRUPO, 'acao': 'escalar', 'fator': fator, 'fx': fx,
              'fy': fy}]
    depois = agru.derivar(grupo)
    for fid, _w, _h in agru.HORIZONTAIS:
        a, d = antes[fid], depois[fid]
        assert a['situacao'] == 'derivado' and d['situacao'] == 'derivado', (fid, d.get('devolucao'))
        # decisao 199: o ponto fixo vale no arquivo de edicao (o h3, o maior); os outros copiam o layout aprovado
        # nele, presos a ancora do bloco: o grupo continua junto, com os tamanhos e as distancias na razao do fator
        agru.confere_grupo(alei.caixas(a), alei.caixas(d), fator, fx, fy, agru.GRUPO, ponto=fid == agru.REF)
        origem = {e['id']: e['origem_geometria'] for e in d['elementos']}
        assert all(origem[i] == ('da' if fid == agru.REF else 'familia') for i in agru.GRUPO), origem


def test_encaixe_refeito_nao_desfaz_o_tamanho_que_o_da_deu():
    # o solver refaz o encaixe depois da edicao: a regra de escala da funcao nao puxa de volta o tamanho que o DA deu
    # ao elemento que ele mexeu (a garrafa, de conteudo, encolhida sozinha)
    antes = agru.derivar([])
    depois = agru.derivar([{'elemento': agru.GRUPO[0], 'acao': 'escalar', 'fator': 0.8, 'fx': 0.5, 'fy': 1.0}])
    for fid, _w, _h in agru.HORIZONTAIS:
        agru.confere_grupo(alei.caixas(antes[fid]), alei.caixas(depois[fid]), 0.8, 0.5, 1.0, [agru.GRUPO[0]])


def test_derivacao_move_e_escala_o_grupo_e_continua_junto():
    antes = agru.derivar([])
    edicoes = [{'elemento': agru.GRUPO[0], 'elementos': agru.GRUPO, 'acao': 'mover', 'dx': -0.05, 'dy': 0.02},
               {'elemento': agru.GRUPO[0], 'elementos': agru.GRUPO, 'acao': 'escalar', 'fator': 0.85, 'fx': 0.5,
                'fy': 1.0}]
    depois = agru.derivar(edicoes)
    for fid, w, h in agru.HORIZONTAIS:
        a = alei.caixas(antes[fid])
        movido = {i: [a[i][0] - 0.05 * w, a[i][1] + 0.02 * h, a[i][2] - 0.05 * w,
                      a[i][3] + 0.02 * h] for i in agru.GRUPO}
        # decisao 199: o lugar exato vale no arquivo de edicao; nos outros, o grupo copiado continua junto
        agru.confere_grupo(movido, alei.caixas(depois[fid]), 0.85, 0.5, 1.0, agru.GRUPO, ponto=fid == agru.REF)


def test_derivacao_com_o_grupo_e_deterministica():
    grupo = [{'elemento': agru.GRUPO[0], 'elementos': agru.GRUPO, 'acao': 'escalar', 'fator': 0.8, 'fx': 0.5,
              'fy': 1.0}]
    um, dois = agru.derivar(grupo), agru.derivar(copy.deepcopy(grupo))
    sem = lambda x: json.dumps({k: v for k, v in x.items() if k != 'gerado_em'}, sort_keys=True)  # noqa: E731
    assert all(sem(um[f]) == sem(dois[f]) for f, _w, _h in agru.HORIZONTAIS)


# ------------------------------------------------------------------ o job sintetico com o packshot


def test_previa_da_tela_escala_o_grupo_junto_em_cada_arquivo(job_grupo, conteudo_grupo):
    gid = agru.familia(conteudo_grupo)
    assert sorted(conteudo_grupo['familias'][gid]['formatos']) == [i for i, _w, _h in agru.HORIZONTAIS]
    grupo = job_grupo['grupo']
    antes = alei.caixas_da_previa(conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []}))
    edicao = {'elemento': grupo[0], 'elementos': grupo, 'acao': 'escalar', 'fator': 0.8, 'fx': 0.5, 'fy': 1.0}
    r = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': [edicao]})
    assert r is not None and len(r['membros']) == len(agru.HORIZONTAIS)
    # nenhum elemento do grupo encostou na linha de outro: o ponto fixo fica onde o DA o pos
    assert not [a for a in r['alinhados'] if set(a['elementos']) & set(grupo)], r['alinhados']
    depois = alei.caixas_da_previa(r)
    for fid, _w, _h in agru.HORIZONTAIS:
        agru.confere_grupo(antes[fid], depois[fid], 0.8, 0.5, 1.0, grupo)


@pytest.mark.parametrize('mexe', [
    lambda g: [{'elemento': g[1], 'elementos': g, 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}],  # o primeiro nao e o elemento
    lambda g: [{'elemento': g[0], 'elementos': g[:1] + ['el999'], 'acao': 'mover', 'dx': 0.1, 'dy': 0.0}],
    lambda g: [{'elemento': g[0], 'elementos': g, 'acao': 'apagar'}],
])
def test_previa_recusa_grupo_fora_do_formato(job_grupo, conteudo_grupo, mexe):
    gid = agru.familia(conteudo_grupo)
    assert conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': mexe(job_grupo['grupo'])}) is None


# ------------------------------------------------------------------ a tela no Chromium sem janela (modo de teste)


def test_grupo_na_tela_do_chromium(job_grupo, conteudo_grupo):
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    job, grupo = job_grupo['job'], job_grupo['grupo']
    ajob.limpar_rascunho(job)
    estado = conteudo_grupo['estado']
    gid = agru.familia(conteudo_grupo)
    base = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    antes = alei.caixas_da_previa(base)
    fundo = next(e['id'] for e in base['membros'][0]['palco']['elementos'] if e['funcao'] == 'fundo')
    salvo = '() => (document.documentElement.dataset.rascunho === "salvo" && ' \
            'document.documentElement.dataset.previa === "pronta") ? "1" : ""'
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo_grupo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo_grupo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 2048, 720)  # numero-neutro: a tela do Duda (decisao 157)
        try:
            apag.abrir(pg, estado, 'h1')
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            # revisao 2 da fase D: os gestos ficam na lista de "Como editar"; a linha do nome manda para ela
            assert 'Como editar' in pg.evaluate('() => document.getElementById("elemento-escolhido").textContent')
            ajuda = pg.evaluate('() => document.getElementById("ed-ajuda-painel").textContent')
            assert 'Shift' in ajuda and 'Escolher vários' in ajuda and 'retângulo' in ajuda
            # Shift+clique na garrafa, no copo e no circulo: os tres escolhidos, uma caixa so em volta deles
            for eid in grupo:
                apag.shift_clique(pg, eid)
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo)
            assert pg.evaluate('() => document.querySelectorAll("#palco .caixa-grupo").length') == 1
            assert pg.evaluate('() => document.querySelectorAll("#palco .caixa-grupo .alca").length') == 4  # numero-neutro: os cantos
            assert 'Escolhidos juntos: 3 elementos' in pg.evaluate(
                '() => document.getElementById("elemento-escolhido").textContent')
            # texto e apagar sao de um elemento so; Diminuir e Aumentar valem para o grupo
            assert pg.evaluate('() => document.getElementById("ed-apagar").disabled') is True
            assert pg.evaluate('() => document.getElementById("ed-diminuir").disabled') is False
            assert alei.edicoes(job, gid) == []  # escolher nao grava nada
            # Diminuir: uma edicao so, com a lista do grupo, em volta do meio da caixa do grupo
            pg.evaluate('() => document.getElementById("ed-diminuir").click()')
            apag.esperar(pg, salvo)
            eds = alei.edicoes(job, gid)
            assert len(eds) == 1 and eds[0]['acao'] == 'escalar' and eds[0]['elementos'] == grupo
            assert eds[0]['elemento'] == grupo[0] and 'fx' not in eds[0]
            k = eds[0]['fator']
            assert k == pytest.approx(1 / 1.05, abs=1e-5)
            depois = alei.caixas_da_previa(conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': eds}))
            for fid, _w, _h in agru.HORIZONTAIS:
                agru.confere_grupo(antes[fid], depois[fid], k, 0.5, 0.5, grupo)
            # o grupo continua escolhido depois da previa; arrastar um deles leva todos (uma edicao de mover)
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo)
            x, y = apag.ponto(pg, grupo[0])
            pg.mouse.move(x, y)
            pg.mouse.down()
            pg.mouse.move(x - 40, y, steps=4)  # numero-neutro: 40 px de tela para a esquerda
            pg.mouse.up()
            apag.esperar(pg, salvo)
            eds = alei.edicoes(job, gid)
            assert [e['acao'] for e in eds] == ['escalar', 'mover'] and eds[1]['elementos'] == grupo
            assert eds[1]['dx'] < 0
            # o canto de baixo a direita da caixa do grupo: o ponto fixo e o canto de cima a esquerda do grupo
            alca = pg.evaluate('''() => { const r = document.querySelector('#palco .caixa-grupo .alca[data-canto="se"]')
                .getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }''')
            pg.mouse.move(alca[0], alca[1])
            pg.mouse.down()
            pg.mouse.move(alca[0] - 30, alca[1] - 30, steps=4)  # numero-neutro: px de tela, para dentro
            pg.mouse.up()
            apag.esperar(pg, salvo)
            eds = alei.edicoes(job, gid)
            assert eds[-1]['acao'] == 'escalar' and eds[-1]['elementos'] == grupo
            assert (eds[-1]['fx'], eds[-1]['fy']) == (0, 0) and eds[-1]['fator'] < 1
            # a seta com o foco num elemento do grupo move o grupo
            pg.keyboard.press('ArrowUp')
            apag.esperar(pg, salvo)
            eds = alei.edicoes(job, gid)
            assert eds[-1]['acao'] == 'mover' and eds[-1]['elementos'] == grupo and eds[-1]['dy'] < 0
            n = len(eds)
            # Shift+clique num escolhido tira ele do grupo; Esc solta a escolha
            apag.shift_clique(pg, grupo[2])
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo[:2])
            pg.keyboard.press('Escape')
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == []
            assert pg.evaluate('() => document.querySelectorAll("#palco .caixa-grupo").length') == 0
            # o retangulo: arrastar a partir do fundo, em volta do packshot, escolhe so os elementos inteiros nele
            caixa = pg.evaluate('''ids => { const rs = ids.map(i => document.querySelector(
                '#palco .rotulo[data-elemento="' + i + '"]').getBoundingClientRect());
                return [Math.min(...rs.map(r => r.left)), Math.min(...rs.map(r => r.top)),
                        Math.max(...rs.map(r => r.right)), Math.max(...rs.map(r => r.bottom))]; }''', grupo)
            # (de baixo para cima: a etiqueta de cada elemento fica em cima, a esquerda da caixa dele)
            pg.mouse.move(caixa[2] + 6, caixa[3] + 6)
            pg.mouse.down()
            pg.mouse.move(caixa[0] - 6, caixa[1] - 6, steps=6)
            assert pg.evaluate('() => document.querySelectorAll("#palco .retangulo-selecao").length') == 1
            pg.mouse.up()
            assert pg.evaluate('() => document.querySelectorAll("#palco .retangulo-selecao").length') == 0
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo)
            # escolher nao grava nada
            assert len(alei.edicoes(job, gid)) == n
            # o clique no fundo sem arrastar escolhe o fundo
            pg.mouse.click(caixa[2] + 6, caixa[3] + 6)
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == [fundo]
            # "Escolher vários": sem teclado, cada clique poe ou tira um elemento do grupo
            pg.keyboard.press('Escape')
            pg.evaluate('() => document.getElementById("ed-varios").click()')
            assert pg.evaluate('() => document.getElementById("ed-varios").getAttribute("aria-pressed")') == 'true'
            for eid in grupo[:2]:
                x, y = apag.ponto(pg, eid)
                pg.mouse.click(x, y)
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo[:2])
            pg.evaluate('() => document.getElementById("ed-varios").click()')
            assert pg.evaluate('() => document.getElementById("ed-varios").getAttribute("aria-pressed")') == 'false'
            # sem o modo, o clique num elemento escolhe so ele
            x, y = apag.ponto(pg, grupo[1])
            pg.mouse.click(x, y)
            assert pg.evaluate(apag.JS_ESCOLHIDOS) == [grupo[1]]
            texto = pg.evaluate(apag.JS_TEXTO_DA_MOLDURA)
            assert not apag.IDENTIFICADOR.findall(texto), apag.IDENTIFICADOR.findall(texto)
            assert '—' not in texto and '–' not in texto
        finally:
            nav.close()
        contagem = dict(srv.contagem)
    assert contagem['proibido'] == 0 and contagem['csrf_recusado'] == 0 and contagem['dado_recusado'] == 0
    ajob.limpar_rascunho(job)


FOCO = '() => { const a = document.activeElement; return a && a.closest(".rotulo") ? a.closest(".rotulo")' \
       '.dataset.elemento : (a ? a.id : null); }'


def _arrastar(pg, x, y, dx, dy):
    pg.mouse.move(x, y)
    pg.mouse.down()
    pg.mouse.move(x + dx, y + dy, steps=6)  # numero-neutro: passos do arrasto
    pg.mouse.up()


JS_NA_ETIQUETA = """i => {
  const rot = document.querySelector('#palco .rotulo[data-elemento="' + i + '"]');
  const caixa = rot.getBoundingClientRect();
  const e = rot.querySelector('.etiqueta').getBoundingClientRect();
  for (let fy = 0.5; fy < 1; fy += 0.2) {
    for (let fx = 0.1; fx < 1; fx += 0.1) {
      const x = e.left + fx * e.width, y = e.top + fy * e.height;
      const dentro = x >= caixa.left && x <= caixa.right && y >= caixa.top && y <= caixa.bottom;
      const no = document.elementFromPoint(x, y);
      if (!dentro && no && no.closest('.etiqueta') && no.closest('.rotulo') === rot) return [x, y];
    }
  }
  return null;
}"""
JS_INTEIROS_NO_RETANGULO = """r => Array.from(document.querySelectorAll('#palco .rotulo.editavel')).filter(n => {
  const b = n.getBoundingClientRect();
  return b.left >= r[0] && b.top >= r[1] && b.right <= r[2] && b.bottom <= r[3];
}).map(n => n.dataset.elemento).sort()"""


def test_escolher_varios_ligado_deixa_arrastar_o_grupo(job_escala, conteudo_escala):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        pg.click('#ed-varios')
        for eid in grupo:
            x, y = apag.ponto(pg, eid)
            pg.mouse.click(x, y)
        assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo)
        # o DA arrasta a garrafa para mover o packshot: o grupo anda inteiro e continua escolhido
        x, y = apag.ponto(pg, grupo[0])
        _arrastar(pg, x, y, 0, 20)  # numero-neutro: px de tela
        eds = apag.esperar_edicoes(pg, job, gid, 1, ao_menos=True)
        assert len(eds) == 1 and eds[0]['acao'] == 'mover' and eds[0]['elementos'] == grupo, eds
        assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted(grupo)
        # o clique sem arrastar, com o modo ligado, tira o copo do grupo
        x, y = apag.ponto(pg, grupo[1])
        pg.mouse.click(x, y)
        assert pg.evaluate(apag.JS_ESCOLHIDOS) == sorted([grupo[0], grupo[2]])
        assert len(alei.edicoes(job, gid)) == 1


def test_retangulo_comeca_na_etiqueta_do_elemento_nao_escolhido(job_escala, conteudo_escala):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, 2048, 720) as (_srv, pg, gid):  # numero-neutro: a tela do Duda (decisao 157)
        # F1 (4.7, 10/12): os nomes abrem desligados; o arraste pela etiqueta vale com o "Nomes" ligado
        pg.evaluate('() => document.getElementById("ver-nomes").click()')
        apag.quadros(pg)
        p = pg.evaluate(JS_NA_ETIQUETA, grupo[0])
        assert p, 'a etiqueta da garrafa fica coberta'
        fim = pg.evaluate('() => { const r = document.getElementById("palco").getBoundingClientRect();'
                          ' return [r.right - 4, r.bottom - 4]; }')
        _arrastar(pg, p[0], p[1], fim[0] - p[0], fim[1] - p[1])
        # nada andou: o arraste a partir da etiqueta e o retangulo de selecao
        apag.parado(pg)
        assert alei.edicoes(job, gid) == []
        esperado = pg.evaluate(JS_INTEIROS_NO_RETANGULO, [min(p[0], fim[0]), min(p[1], fim[1]),
                                                          max(p[0], fim[0]), max(p[1], fim[1])])
        assert esperado and pg.evaluate(apag.JS_ESCOLHIDOS) == esperado
        # o clique sem arrastar na etiqueta escolhe o elemento dela (a linha fina so se pega pela etiqueta)
        pg.keyboard.press('Escape')
        p = pg.evaluate(JS_NA_ETIQUETA, grupo[1])
        pg.mouse.click(p[0], p[1])
        assert pg.evaluate(apag.JS_ESCOLHIDOS) == [grupo[1]]
        # o escolhido anda tambem pela etiqueta
        _arrastar(pg, p[0], p[1], 0, 12)  # numero-neutro: px de tela
        eds = apag.esperar_edicoes(pg, job, gid, 1, ao_menos=True)
        assert eds[0]['elemento'] == grupo[1] and eds[0]['acao'] == 'mover', eds


def test_tamanho_do_grupo_misto_e_o_numero_que_vale(job_escala, conteudo_escala):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    copo, garrafa = grupo[1], grupo[0]
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, copo)
        pg.mouse.click(x, y)
        pg.fill('#ed-tamanho', '120')
        pg.press('#ed-tamanho', 'Enter')
        apag.esperar_edicoes(pg, job, gid, 1, ao_menos=True)
        apag.shift_clique(pg, garrafa)
        # tamanhos diferentes: o campo mostra 100, o tamanho do grupo desde que ele foi escolhido, e a tela diz isso
        assert pg.evaluate('() => document.getElementById("ed-tamanho").value') == '100'
        assert 'tamanhos diferentes' in pg.evaluate(apag.MSG)
        pg.fill('#ed-tamanho', '80')
        pg.press('#ed-tamanho', 'Enter')
        eds = apag.esperar_edicoes(pg, job, gid, 2, ao_menos=True)
        assert eds[1]['acao'] == 'escalar' and eds[1]['fator'] == 0.8 and sorted(eds[1]['elementos']) == \
            sorted([copo, garrafa]), eds
        assert pg.evaluate('() => document.getElementById("ed-tamanho").value') == '80'
        # o mesmo numero de novo nao grava nada: o numero e o tamanho do grupo, nunca mais uma reducao
        pg.fill('#ed-tamanho', '80')
        pg.press('#ed-tamanho', 'Enter')
        apag.parado(pg)
        assert len(alei.edicoes(job, gid)) == 2
        assert pg.evaluate(apag.MSG) == 'O tamanho já é este.'


def test_foco_volta_ao_grupo_depois_dos_botoes_e_delete_diz_por_que(job_escala, conteudo_escala):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        apag.shift_clique(pg, grupo[1])
        pg.keyboard.press('Delete')
        assert pg.evaluate(apag.MSG) == 'Para apagar, escolha um elemento só. Com vários escolhidos, nenhum é apagado.'
        assert alei.edicoes(job, gid) == []
        pg.click('#ed-diminuir')
        apag.esperar_edicoes(pg, job, gid, 1, ao_menos=True)
        assert pg.evaluate(FOCO) in grupo[:2]
        pg.keyboard.press('ArrowLeft')
        eds = apag.esperar_edicoes(pg, job, gid, 2, ao_menos=True)
        assert eds[1]['acao'] == 'mover' and sorted(eds[1]['elementos']) == sorted(grupo[:2]), eds
        pg.click('#ed-al-esquerda')
        apag.esperar_edicoes(pg, job, gid, 3, ao_menos=True)
        assert pg.evaluate(FOCO) in grupo[:2]
        pg.keyboard.press('Escape')
        assert pg.evaluate(apag.JS_ESCOLHIDOS) == []


@pytest.mark.parametrize('fator', [1.32, 1.34, 1.36])
def test_derivacao_do_grupo_nao_depende_da_ordem_dos_cliques(fator):
    ctx, antes = akvb.contexto_b()
    resultados = set()
    for ordem in itertools.permutations(akvb.PACK_B):
        eds = [{'elemento': ordem[0], 'elementos': list(ordem), 'acao': 'escalar', 'fator': fator, 'fx': 0.5,
                'fy': 1.0}]
        lay = akvb.layout(ctx, antes, 'h1', eds)
        resultados.add(tuple(tuple(round(v, 2) for v in lay['caixas'][k]) for k in sorted(lay['caixas'])))
    assert len(resultados) == 1


def test_foco_volta_ao_grupo_depois_de_desfazer(job_escala, conteudo_escala):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        apag.shift_clique(pg, grupo[1])
        pg.keyboard.press('ArrowLeft')
        apag.esperar_edicoes(pg, job, gid, 1)
        pg.click('#ed-desfazer')
        apag.esperar_edicoes(pg, job, gid, 0)
        pg.keyboard.press('ArrowLeft')
        eds = apag.esperar_edicoes(pg, job, gid, 1)
        assert eds[0]['acao'] == 'mover' and sorted(eds[0]['elementos']) == sorted(grupo[:2]), eds
        pg.keyboard.press('Escape')
        assert pg.evaluate(apag.JS_ESCOLHIDOS) == []


def test_grupo_misto_confere_o_tamanho_de_cada_um(job_escala, conteudo_escala):  # noqa: F811
    job, a, copo = job_escala['job'], job_escala['assinatura'], job_escala['grupo'][1]
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, a)
        pg.mouse.click(x, y)
        apag.tamanho(pg, '300')
        apag.esperar_edicoes(pg, job, gid, 1)
        pg.keyboard.press('Escape')
        x, y = apag.ponto(pg, copo)
        pg.mouse.click(x, y)
        apag.tamanho(pg, '150')
        apag.esperar_edicoes(pg, job, gid, 2)
        apag.shift_clique(pg, a)
        assert pg.evaluate(apag.CAMPO) == '100'
        # 20 do tamanho de agora: a assinatura fica com 60% e o copo com 30%, os dois dentro dos limites
        apag.tamanho(pg, '20')
        eds = apag.esperar_edicoes(pg, job, gid, 3)
        assert eds[2]['fator'] == 0.2 and sorted(eds[2]['elementos']) == sorted([a, copo]), eds
        # 10 levaria o copo a 15%, abaixo do limite: recusado
        apag.tamanho(pg, '10')
        apag.parado(pg)
        assert len(alei.edicoes(job, gid)) == 3
        assert 'passaria do limite' in pg.evaluate(apag.MSG)


# ------------------------------------------------------------------ a linha guia do arraste e a do motor
def _par_do_encaixe(ent, grupo):
    """(o que anda, o que fica): a garrafa e o copo, dois sujeitos. Sao conteudo do motor e ficam fora do encaixe leve
    da pagina, que so olha texto e marca."""
    a, o = grupo[:2]
    assert a in ent['conteudo'] and o in ent['conteudo'], (grupo, ent['conteudo'])
    return a, o


def _ate_a_linha(ent, a, o, eixo='x', linha='esquerda'):
    """O deslocamento em px do formato que leva a linha de a ate 0,4 tolerancia antes da linha de o, no sentido dela."""
    from vapt.layout import edicao as le
    tol = ent['tolerancia'] * max(ent['largura'], ent['altura'])
    d = le._linha(ent['caixas'][o], eixo, linha) - le._linha(ent['caixas'][a], eixo, linha)
    return d - (1 if d >= 0 else -1) * 0.4 * tol  # numero-neutro: dentro da tolerancia, sem chegar na linha


def test_as_entradas_do_encaixe_da_previa_dao_o_encaixe_do_mover(job_grupo, conteudo_grupo):
    """A previa leva as entradas do encaixe do arquivo de edicao, fora do palco; elas mais um mover dao os alinhados
    da previa com esse mover."""
    from vapt.layout import edicao as le
    ajob.limpar_rascunho(job_grupo['job'])
    gid = agru.familia(conteudo_grupo)
    base = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    ent, ref = base['encaixe'], base['arquivo_de_edicao']
    assert tuple(ent) == le.CHAVES_DO_ENCAIXE
    assert all('encaixe' not in m['palco'] for m in base['membros'])
    a, o = _par_do_encaixe(ent, job_grupo['grupo'])
    W, H = ent['largura'], ent['altura']
    fx = round(_ate_a_linha(ent, a, o) / W, 6)  # numero-neutro: as 6 casas da fracao da pagina
    r = conteudo_grupo['editar']({'familia': gid, 'versao': None,
                                  'edicoes': [{'elemento': a, 'acao': 'mover', 'dx': fx, 'dy': 0}]})
    b = ent['caixas'][a]
    mov = dict(ent, caixas=dict(ent['caixas'], **{a: [b[0] + fx * W, b[1], b[2] + fx * W, b[3]]}))
    _caixas, py = le.normalizar(**le.argumentos_do_encaixe(mov, [a], [], (), {a: b}))
    assert py, 'o arraste ate perto da linha encaixa'
    assert [x for x in r['alinhados'] if x['formato'] == ref] == [dict(x, formato=ref) for x in py]


def test_a_guia_do_arraste_no_chromium_e_a_linha_do_motor(job_grupo, conteudo_grupo):
    """O DA arrasta a garrafa ate perto da linha esquerda do copo: a guia vertical aparece antes de soltar (o encaixe
    leve, so de texto e marca, nao a mostrava) e e a linha em que o motor alinha a garrafa depois de soltar."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    job = job_grupo['job']
    ajob.limpar_rascunho(job)
    estado = conteudo_grupo['estado']
    gid = agru.familia(conteudo_grupo)
    base = conteudo_grupo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    ent, ref = base['encaixe'], base['arquivo_de_edicao']
    a, o = _par_do_encaixe(ent, job_grupo['grupo'])
    d = _ate_a_linha(ent, a, o)
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo_grupo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo_grupo)) as srv, sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 2048, 720)  # numero-neutro: a tela do Duda (decisao 157)
        try:
            assert apag.abrir(pg, estado, agru.REF) == ref
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            k = apag.escala_do_palco(pg)
            x, y = apag.ponto(pg, a)
            pg.mouse.move(x, y)
            pg.mouse.down()
            pg.mouse.move(x + d * k, y, steps=8)  # numero-neutro: passos do ponteiro
            # antes de soltar: cada guia no mundo do palco, e o x0 do mundo pelo rotulo do que fica (left = caixa - x0)
            vista = pg.evaluate('''o => {
                const fica = document.querySelector('#palco .rotulo[data-elemento="' + o + '"]');
                return { guias: Array.from(document.querySelectorAll('#palco .guia')).map(g => [
                    parseFloat(g.style.left), parseFloat(g.style.top), parseFloat(g.style.width),
                    parseFloat(g.style.height)]), fica: parseFloat(fica.style.left) };
            }''', o)
            gravado = alei.rascunho_gravado(job)
            assert not ((gravado or {}).get('familias') or {}).get(gid, {}).get('edicoes')  # nada gravado antes
            pg.mouse.up()
            apag.esperar_salvo(pg)
            f = alei.rascunho_gravado(job)['familias'][gid]
            r = conteudo_grupo['editar']({'familia': gid, 'versao': f['versao'], 'edicoes': f['edicoes']})
        finally:
            nav.close()
    palco = next(m for m in base['membros'] if m['formato'] == ref)['palco']
    x0 = next(e for e in palco['elementos'] if e['id'] == o)['caixa'][0] - vista['fica']
    # a guia vertical desenha [valor - meio, 0, valor + meio, altura]: o valor e o meio da largura dela
    verticais = sorted(g[0] + g[2] / 2 + x0 for g in vista['guias'] if g[3] > g[2])
    do_motor = sorted(x['valor'] for x in r['alinhados'] if x['formato'] == ref and x['eixo'] == 'x')
    assert do_motor, 'o arraste ate perto da linha encaixa no motor'
    folga = 1e-3  # numero-neutro: px do formato, as 4 casas do valor e do palco
    assert len(verticais) == len(do_motor) and all(abs(v - m) <= folga for v, m in zip(verticais, do_motor)), \
        (verticais, do_motor)
    ajob.limpar_rascunho(job)
