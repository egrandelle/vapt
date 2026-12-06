# -*- coding: utf-8 -*-
"""Decisao 219 (caminho C): os apagados de uma familia confirmada viram oferta nas outras, na pagina, no Chromium sem
janela (modo de teste).

  - o bloco "Do que voce ja confirmou" abaixo dos cartoes da familia que recebe, uma oferta por familia de origem, com
    a miniatura sem os elementos, a frase com os nomes do palco e o botao "Apagar aqui tambem"; ele aparece depois do
    ato "Confirmar familia" da origem, sem abrir a tela de novo;
  - quem recebe (familia com galeria, sem edicao, sem quebra, sem confirmacao, sem copia e fora de fora_do_c) e quem
    da (familia confirmada pelo servidor, com apagar, fora de fora_do_c); o filtro das funcoes que viajam e do palco
    da versao (o grafismo que a galeria ja tira nao entra);
  - a ordem (mesma orientacao, proporcao mais perto, confirmada por ultimo) e as origens com o mesmo conjunto juntas;
  - o clique: os apagados numa gravacao so, a versao do palco gravada, o bloco some; trocar de cartao, o Desfazer um a
    um, a origem desconfirmada e o Salvar (a previa e a do Salvar).
Tudo sintetico: o KV A de sinteticos.kv_a_b com o circulo solto (um grafismo que a galeria tira, decisao 204), em
seis formatos de cinco familias, numa pasta temporaria; os apagados sao escolhidos aqui. Nenhum job real.
"""
import re
import time
from pathlib import Path

import pytest

import test_copia_entre_familias_pagina as tcp
import test_familia_diagonal as tfd
import test_tela_edicao as tted
import test_tela_escrita as tte
import test_tela_familia_0100 as tf
import test_tela_palco as tp
import test_tela_servidor as tts
from vapt import contratos, plataforma
from vapt.derivacao import nucleo as nd
from vapt.tela import atos as ta
from vapt.tela import edicao
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts
from vapt.tela import vocabulario_da_pagina as vp
from vapt.vocabulario import funcoes_de_camada as vf
from sinteticos import kv_a_b as KA

PLAT = plataforma.obter()
# cinco familias: o 1080x1350 (vertical), o 1080x1920 com o 1080x2160 (vertical, o 2160 e o arquivo de edicao), o
# 300x600 (vertical, separado pelo tamanho, na proporcao do 2160), o quadrado (galeria) e o 2048x720 (sem galeria: o
# arquivo sai direto do KV)
FORMATOS_C = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920), ('v1080x2160', 1080, 2160),
              ('v300x600', 300, 600), ('q1080x1080', 1080, 1080), ('h2048x720', 2048, 720)]
CIRCULO_SOLTO = [6, 6, 18, 18]  # numero-neutro: px do PSD 400 x 200, fora da caixa do conteudo (o grafismo solto, 204)
TELA_JS = Path(__file__).resolve().parent.parent / 'tela' / 'tela.js'
# decisao 219 (5): as funcoes que viajam; as outras nunca
VIAJAM = {'titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'destaque_numerico', 'informacao_de_evento',
          'url_ou_contato', 'grafismo'}
NAO_VIAJAM = {'texto_legal', 'logo_principal', 'assinatura_institucional', 'selo', 'logo_de_parceiro', 'imagem',
              'sujeito', 'fundo', 'veu_de_legibilidade', 'ajuste_global', 'estrutura', 'fora_da_peca', 'indeterminado'}

# o bloco das ofertas como a pagina o mostra (null quando escondido ou vazio)
JS_OFERTAS = '''() => { const b = document.getElementById("ofertas");
  if (!b || b.hidden) return null;
  return {titulo: b.querySelector("h3").textContent, ofertas: Array.from(b.querySelectorAll(".oferta")).map(o => ({
    origens: o.dataset.origens.split(" "), elementos: o.dataset.elementos.split(" "),
    frase: o.querySelector(".oferta-frase").textContent, nota: o.querySelector(".oferta-nota").textContent,
    botao: o.querySelector("button").textContent,
    mini: Array.from(new Set(Array.from(o.querySelectorAll(".mini-palco [data-elemento]")).map(r => r.dataset.elemento)))
  }))}; }'''
# as gravacoes do rascunho e os pedidos de previa desde agora
JS_CONTAR = '''() => { window.__contas = {rascunho: 0, previa: 0}; const f = window.__fetchC || window.fetch;
  window.__fetchC = f;
  window.fetch = function (u, o) { const s = String(u);
    if (o && o.method === "POST" && s.indexOf("/api/rascunho") >= 0) window.__contas.rascunho += 1;
    if (s.indexOf("/api/familia/previa") >= 0) window.__contas.previa += 1;
    return f(u, o); }; }'''
JS_CARTAO = '() => (document.querySelector(\'#variantes [role=tab][aria-selected="true"]\') || {dataset: {}})' \
            '.dataset.variante || null'
# a posicao de cada elemento numa miniatura (a i-esima do seletor), relativa a ela: {id: [x, y, largura]}
JS_POSICOES = '''([sel, i]) => { const m = document.querySelectorAll(sel)[i]; if (!m) return null;
  const r0 = m.getBoundingClientRect(); const out = {};
  m.querySelectorAll("[data-elemento]").forEach(x => { const r = x.getBoundingClientRect(); const k = x.dataset.elemento;
    if (!(k in out)) out[k] = [Math.round(r.left - r0.left), Math.round(r.top - r0.top), Math.round(r.width)]; });
  return out; }'''
MINI_CARTAO = '#variantes [role=tab] .mini-palco'
MINI_ULTIMA_OFERTA = '#ofertas .oferta:last-child .mini-palco'


def _job(base):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    antes, caixas = KA.FORMATOS, KA.CAIXAS['a']
    KA.FORMATOS = FORMATOS_C
    KA.CAIXAS['a'] = dict(caixas, circulo=CIRCULO_SOLTO)
    try:
        j = KA.criar_job(base, 'a')
    finally:
        KA.FORMATOS, KA.CAIXAS['a'] = antes, caixas
    j['conteudo'] = te.montar(j['job'])
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    j['gid'] = {fid: tfd._familia_de(j['conteudo'], fid) for fid, _w, _h in FORMATOS_C}
    j['nome'] = {papel: nome for papel, nome in KA.NOMES.items()}
    return j


def _servidor(job, conteudo):
    return ts.ServidorTela(conteudo, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=conteudo))


def _apagar(pg, eid):
    tted._focar(pg, eid)
    pg.keyboard.press('Delete')
    tted._esperar_salvo(pg)


def _confirmar(pg, job, gid):
    tp._esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"')
    pg.evaluate('() => document.getElementById("confirmar-familia").click()')
    tp._esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    tcp._responder(pg, 'sim')
    assert tcp._familia(job, gid)['confirmada'] is True
    # a pagina leu o rascunho de novo (depoisDoAto.familia): o botao vira o selo
    tp._esperar(pg, '() => document.getElementById("confirmar-familia").textContent === "Família confirmada" ? "1" : ""')


def _mover(pg, eid):
    tted._focar(pg, eid)
    pg.keyboard.press('ArrowRight')
    tted._esperar_salvo(pg)


def _ofertas(pg):
    pg.wait_for_timeout(300)  # numero-neutro: ms, o bloco segue a previa da familia aberta
    return pg.evaluate(JS_OFERTAS)


def _aceitar(pg, i):
    pg.evaluate('i => document.querySelectorAll("#ofertas .oferta")[i].querySelector("button").click()', i)
    tted._esperar_salvo(pg)


def _apagar_eds(*ids):
    return [{'elemento': x, 'acao': 'apagar'} for x in ids]


def _ids_no_palco(m):
    return {e['id'] for e in m['palco']['elementos']}


def _sem(pos, fora):
    return {k: v for k, v in pos.items() if k not in fora}


# ------------------------------------------------------------------ as funcoes que viajam
def test_funcoes_que_viajam_sao_as_da_resposta_do_duda():
    # 0.25.0: o dono e vapt.vocabulario.funcoes_de_camada; a tela le a lista da tabela da meta vapt-vocabulario
    assert set(vf.QUE_VIAJAM) == VIAJAM and len(vf.QUE_VIAJAM) == len(VIAJAM)
    assert set(vf.QUE_VIAJAM) == {f.id for f in vf.FUNCOES if f.viaja}
    assert vp.da_pagina()['funcoes_que_viajam'] == list(vf.QUE_VIAJAM)
    texto = TELA_JS.read_text(encoding='utf-8')
    assert re.search(r'const FUNCOES_QUE_VIAJAM = V\.funcoes_que_viajam;', texto), 'FUNCOES_QUE_VIAJAM fora da tabela'
    assert not re.search(r"const FUNCOES_QUE_VIAJAM = \[", texto)
    # toda funcao tem lugar: ou viaja, ou nunca viaja
    assert set(vf.IDS) == VIAJAM | NAO_VIAJAM and not VIAJAM & NAO_VIAJAM


# ------------------------------------------------------------------ a oferta, a ordem, o clique e o Desfazer
def test_oferta_filtrada_em_ordem_e_o_clique_apaga_numa_gravacao(tmp_path):
    """Itens 1, 3 (origem sem confirmar), 4 (com nada sobra, nenhum bloco), 5 (juntas e proporcao contra a hora), 6, 7
    e 9 da spec, o destino confirmado (2) e o foco do teclado depois do clique."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    j = _job(tmp_path)
    job, conteudo, g, el, nome = j['job'], j['conteudo'], j['gid'], j['el'], j['nome']
    H, V1, V2, V3, Q = g['h2048x720'], g['v1080x1350'], g['v1080x2160'], g['v300x600'], g['q1080x1080']
    assert len({H, V1, V2, V3, Q}) == 5 and g['v1080x1920'] == V2
    grupos = {x['id']: x for o in conteudo['estado']['orientacoes'] for x in o['grupos']}
    assert not any(grupos[x]['fora_do_c'] for x in (H, V1, V2, V3, Q))
    assert conteudo['familias'][H]['versoes'] == []  # o 2048x720 sai direto do KV: sem galeria, mas pode dar
    # o passo 2 no rascunho, as familias sem nada
    _gravar_rascunho(j, conteudo, {})
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    with _servidor(job, conteudo) as srv, sync_playwright() as pw:
        nav, pg = tf._pagina(pw, srv)
        try:
            # a origem sem galeria: o circulo (a galeria o tira), a assinatura (marca) e a garrafa (sujeito) nao viajam
            tf._abrir_familia(pg, conteudo['estado'], H)
            assert _ofertas(pg) is None
            for papel in ('circulo', 'assinatura', 'garrafa'):
                _apagar(pg, el[papel])
            _confirmar(pg, job, H)
            # item 4: a origem confirmada so com o que nao viaja (ou que a versao ja tira): nada sobra, nenhum bloco
            tf._abrir_familia(pg, conteudo['estado'], V2)
            assert _ofertas(pg) is None
            # o titulo e a linha viajam; apagar tira a confirmacao do 2048x720
            tf._abrir_familia(pg, conteudo['estado'], H)
            for papel in ('titulo', 'linha'):
                _apagar(pg, el[papel])
            assert not tcp._familia(job, H).get('confirmada')
            # item 3: a origem ainda sem confirmar nao da oferta
            tf._abrir_familia(pg, conteudo['estado'], V2)
            assert _ofertas(pg) is None
            # item 5: a hora contradiz a proporcao. O quadrado e confirmado antes do 2048x720, e o 300x600 antes do
            # 1080x1350; so a proporcao mais perto do 2160 poe o quadrado e o 300x600 na frente
            tf._abrir_familia(pg, conteudo['estado'], Q)
            _apagar(pg, el['icone1'])
            _confirmar(pg, job, Q)
            pg.wait_for_timeout(1100)  # numero-neutro: ms, a hora da confirmacao tem segundos
            tf._abrir_familia(pg, conteudo['estado'], H)
            _confirmar(pg, job, H)
            # o 300x600 e o 1080x1350 apagam o apoio (o mesmo conjunto)
            for gid in (V3, V1):
                pg.wait_for_timeout(1100)  # numero-neutro: ms, a hora da confirmacao tem segundos
                tf._abrir_familia(pg, conteudo['estado'], gid)
                _apagar(pg, el['apoio'])
                _confirmar(pg, job, gid)
            em = {gid: tcp._familia(job, gid)['confirmacao']['em'] for gid in (Q, H, V3, V1)}
            assert em[Q] < em[H] and em[V3] < em[V1]
            # item 1, sem abrir a tela de novo: o 1080x2160 recebe tres ofertas, em ordem
            tf._abrir_familia(pg, conteudo['estado'], V2)
            b = _ofertas(pg)
            assert b['titulo'] == 'Do que você já confirmou'
            o = b['ofertas']
            assert [x['origens'] for x in o] == [[V3, V1], [Q], [H]]
            assert [x['elementos'] for x in o] == [[el['apoio']], [el['icone1']], [el['titulo'], el['linha']]]
            assert [x['frase'] for x in o] == [
                'No 300x600 e no 1080x1350, você apagou %s.' % nome['apoio'],
                'No 1080x1080, você apagou %s.' % nome['icone1'],
                'No 2048x720, você apagou %s e %s.' % (nome['titulo'], nome['linha'])]
            assert all(x['nota'] == 'Saem de todos os arquivos desta família.' and x['botao'] == 'Apagar aqui também'
                       for x in o)
            # a miniatura e a do cartao do palco, sem os elementos que sairiam
            assert el['titulo'] not in o[2]['mini'] and el['linha'] not in o[2]['mini'] and el['apoio'] in o[2]['mini']
            assert el['apoio'] not in o[0]['mini'] and el['titulo'] in o[0]['mini']
            # o DA escolhe o segundo cartao e aceita a oferta do 2048x720
            pg.evaluate('() => document.querySelectorAll("#variantes [role=tab]")[1].click()')
            tted._esperar_salvo(pg)
            escolhida = pg.evaluate(JS_CARTAO)
            assert tcp._familia(job, V2)['versao'] == escolhida
            # a miniatura da oferta segue o cartao do palco (o escolhido), nao o primeiro: as posicoes dos elementos
            # que ficam sao as do segundo cartao, e os dois cartoes diferem
            assert _ofertas(pg)['ofertas'][-1]['origens'] == [H]
            fora = {el['titulo'], el['linha']}
            mini = pg.evaluate(JS_POSICOES, [MINI_ULTIMA_OFERTA, 0])
            c0, c1 = (_sem(pg.evaluate(JS_POSICOES, [MINI_CARTAO, i]), fora) for i in (0, 1))
            assert mini and c0 != c1
            assert not fora & set(mini) and mini == c1
            pg.evaluate(JS_CONTAR)
            # pelo teclado: Enter no botao da oferta
            pg.evaluate('() => document.querySelectorAll("#ofertas .oferta")[2].querySelector("button").focus()')
            pg.keyboard.press('Enter')
            tted._esperar_salvo(pg)
            pg.wait_for_timeout(1500)  # numero-neutro: ms, mais que a espera do rascunho
            # o bloco refeito nao joga o foco no inicio da pagina: ele volta ao cartao escolhido
            assert pg.evaluate('() => document.activeElement.dataset.variante || document.activeElement.tagName') \
                == escolhida
            # item 6: os dois apagar numa gravacao so e numa previa so; a versao escolhida fica; o bloco some
            assert pg.evaluate('() => window.__contas') == {'rascunho': 1, 'previa': 1}
            f = tcp._familia(job, V2)
            assert f['edicoes'] == _apagar_eds(el['titulo'], el['linha']) and f['versao'] == escolhida
            assert not f.get('confirmada')
            assert _ofertas(pg) is None
            vista = pg.evaluate(tcp.JS_VISTA)
            assert vista['mensagem'] == ('Saíram %s e %s, como no 2048x720. Desfazer traz de volta.'
                                         % (nome['titulo'], nome['linha']))
            assert 'Tirado desta família: %s, %s.' % (nome['titulo'], nome['linha']) in vista['resumo']
            # os elementos saem de todos os arquivos da familia (a previa gravada, a do Salvar)
            p = edicao.previa_gravada(conteudo['editar'], V2, f)
            assert sorted(m['formato'] for m in p['membros']) == ['v1080x1920', 'v1080x2160']
            assert all(not {el['titulo'], el['linha']} & _ids_no_palco(m) for m in p['membros'])
            assert {x['elemento'] for x in p['apagados'] if x.get('origem') != 'vapt'} == {el['titulo'], el['linha']}
            for eid in (el['titulo'], el['linha']):
                assert tted._quantos_no_palco(pg, eid) == 0
            # item 7: outro cartao, e os elementos continuam fora
            pg.evaluate('() => document.querySelectorAll("#variantes [role=tab]")[2].click()')
            tted._esperar_salvo(pg)
            outro = pg.evaluate(JS_CARTAO)
            f = tcp._familia(job, V2)
            assert outro != escolhida and f['versao'] == outro
            assert f['edicoes'] == _apagar_eds(el['titulo'], el['linha'])
            for eid in (el['titulo'], el['linha']):
                assert tted._quantos_no_palco(pg, eid) == 0
            p = edicao.previa_gravada(conteudo['editar'], V2, f)
            assert all(not {el['titulo'], el['linha']} & _ids_no_palco(m) for m in p['membros'])
            # item 9: o Desfazer devolve um elemento por clique; sem edicao, a oferta volta
            tcp._desfazer(pg)
            assert tcp._familia(job, V2)['edicoes'] == _apagar_eds(el['titulo'])
            assert _ofertas(pg) is None and tted._quantos_no_palco(pg, el['linha']) == 1
            tcp._desfazer(pg)
            assert tcp._familia(job, V2)['edicoes'] == []
            assert [x['origens'] for x in _ofertas(pg)['ofertas']] == [[V3, V1], [Q], [H]]
            # o destino confirmado (so com o cartao) nao recebe
            _confirmar(pg, job, V2)
            assert _ofertas(pg) is None
        finally:
            nav.close()


# ------------------------------------------------------------------ a troca de familia antes da previa chegar
def test_oferta_da_familia_de_antes_nao_grava_na_troca(tmp_path):
    """O DA sai do 1080x2160 (com a oferta do 2048x720 na tela) para o 300x600, cuja previa demora (presa aqui, como a
    primeira abertura de uma familia num job real). Na espera, o bloco do 2160 some; o clique no botao dele (guardado
    antes da troca) nao grava nada em familia nenhuma. Com a previa do 300x600, o bloco volta com a galeria dele."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    j = _job(tmp_path)
    job, conteudo, g, el, nome = j['job'], j['conteudo'], j['gid'], j['el'], j['nome']
    H, V2, V3 = g['h2048x720'], g['v1080x2160'], g['v300x600']
    _gravar_rascunho(j, conteudo, {H: _f(None, _apagar_eds(el['titulo']))}, confirmar=(H,))
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    with _servidor(job, conteudo) as srv, sync_playwright() as pw:
        presas = []

        def prender(rota):
            presas.append(rota)
        nav = pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))
        pg = nav.new_context(viewport={'width': tf.TELA[0], 'height': tf.TELA[1]}, device_scale_factor=1).new_page()
        pg.route('**/api/previa/v300x600', prender)
        try:
            try:
                pg.goto(srv.url_entrada, wait_until='commit')
            except Exception:  # noqa: BLE001 - o 204 nao completa a navegacao
                pass
            pg.goto(srv.url_pagina, wait_until='load')
            tp._esperar(pg, tp.JS_PRONTO)
            pg.evaluate('() => document.querySelector("#passos [data-passo=pecas]").click()')
            tp._esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""')
            tf._abrir_familia(pg, conteudo['estado'], V2)
            cartoes_v2 = pg.evaluate('() => Array.from(document.querySelectorAll("#variantes [role=tab]"))'
                                     '.map(b => b.dataset.variante)')
            assert [x['origens'] for x in _ofertas(pg)['ofertas']] == [[H]]
            pg.evaluate('() => { window.__botaoDoV2 = document.querySelector("#ofertas .oferta button"); }')
            # o DA abre o 300x600 (a mesma orientacao do 2160); a previa dele fica presa
            pg.evaluate('g => document.querySelector(\'#composicoes [data-grupo="\' + g + \'"]\').click()', V3)
            tp._esperar(pg, '() => document.getElementById("palco").dataset.formato === "v300x600" ? "1" : ""')
            assert presas and pg.evaluate('() => document.getElementById("palco").dataset.pronto') == ''
            # os cartoes ainda sao os do 2160, mas o bloco dele saiu da tela
            assert pg.evaluate('() => Array.from(document.querySelectorAll("#variantes [role=tab]"))'
                               '.map(b => b.dataset.variante)') == cartoes_v2
            assert _ofertas(pg) is None
            # o clique no botao do bloco de antes nao grava nada, nem no 300x600 nem no 2160
            pg.evaluate('() => window.__botaoDoV2.click()')
            pg.wait_for_timeout(1500)  # numero-neutro: ms, mais que a espera do rascunho
            for gid in (V2, V3):
                f = tcp._familia(job, gid)
                assert not f.get('edicoes') and not f.get('versao'), gid
            assert 'como no 2048x720' not in pg.evaluate('() => document.getElementById("ed-mensagem").textContent')
            # a previa do 300x600 chega: o bloco volta, sobre a galeria dele
            for r in presas:
                r.continue_()
            pg.unroute('**/api/previa/v300x600', prender)
            tp._esperar(pg, '() => document.getElementById("palco").dataset.pronto === "1" ? "1" : ""')
            b = _ofertas(pg)['ofertas']
            assert [(x['origens'], x['elementos']) for x in b] == [([H], [el['titulo']])]
            assert b[0]['frase'] == 'No 2048x720, você apagou %s.' % nome['titulo']
            assert pg.evaluate('() => Array.from(document.querySelectorAll("#variantes [role=tab]"))'
                               '.map(b => b.dataset.variante)') != cartoes_v2
            # e o clique nele vale no 300x600, so nele
            _aceitar(pg, 0)
            assert tcp._familia(job, V3)['edicoes'] == _apagar_eds(el['titulo'])
            assert not tcp._familia(job, V2).get('edicoes')
        finally:
            nav.close()


# ------------------------------------------------------------------ quem nao recebe, quem nao da e a origem que muda
def _gravar_rascunho(j, conteudo, familias=None, confirmar=()):
    """Pelas rotas da tela: com familias, o rascunho com elas (as outras sem nada) e o passo 2; depois o ato
    "Confirmar familia" em cada uma de confirmar, na ordem, com a versao, as edicoes e as quebras gravadas, um segundo
    entre elas (a hora da confirmacao)."""
    job = j['job']
    s = _servidor(job, conteudo).iniciar()
    try:
        biscoito = tts._entrar(s)
        if familias is not None:
            todas = {gid: _f(None) for gid in conteudo['familias']}
            todas.update(familias)
            corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': todas},
                         **KA.passo_2(j['funcoes']))
            assert tte._escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        for n, gid in enumerate(confirmar):
            if n:
                time.sleep(1.1)  # numero-neutro: s, a hora da confirmacao tem segundos
            f = tcp._familia(job, gid)
            tfd._ato(s, biscoito, 'familia', {'familia': gid, 'versao': f.get('versao'),
                                              'edicoes': f.get('edicoes') or [], 'quebras': f.get('quebras') or []})
    finally:
        s.parar()


def _f(versao, edicoes=(), quebras=()):
    return {'versao': versao, 'confirmada': False, 'edicoes': list(edicoes), 'quebras': list(quebras)}


def _sessao(job, conteudo, passos):
    """Uma pagina aberta com este conteudo; passos(pg) roda nela."""
    from playwright.sync_api import sync_playwright
    with _servidor(job, conteudo) as _srv, sync_playwright() as pw:
        nav, pg = tf._pagina(pw, _srv)
        try:
            return passos(pg)
        finally:
            nav.close()


def test_quem_nao_recebe_quem_nao_da_e_a_origem_desconfirmada(tmp_path):
    """Itens 2, 3, 5 (orientacao antes da proporcao, confirmada por ultimo), 10 e 12 da spec."""
    from vapt.chromium import navegador
    j = _job(tmp_path)
    job, conteudo, g, el, nome = j['job'], j['conteudo'], j['gid'], j['el'], j['nome']
    H, V1, V2, V3, Q = g['h2048x720'], g['v1080x1350'], g['v1080x2160'], g['v300x600'], g['q1080x1080']
    limpa = {gid: tfd._versao_limpa(conteudo, gid) for gid in (V1, V2, V3, Q)}
    # o apoio quebrado no espaco depois da primeira palavra (KA.APOIO)
    quebra = {'elemento': el['apoio'], 'layer_id': j['ids']['apoio'], 'manter': [],
              'inseridas': [KA.APOIO.index(' ')], 'origem': 'da', 'aprovada': True}
    # o quadrado apaga o primeiro icone; o 2160 e o 300x600 (confirmado depois), o apoio; o 1350 so com uma quebra
    _gravar_rascunho(j, conteudo, {Q: _f(limpa[Q], _apagar_eds(el['icone1'])),
                                     V2: _f(limpa[V2], _apagar_eds(el['apoio'])),
                                     V3: _f(limpa[V3], _apagar_eds(el['apoio'])),
                                     V1: _f(limpa[V1], quebras=[quebra])}, confirmar=(Q, V2, V3))
    conteudo = te.montar(job)
    assert conteudo['estado']['confirmadas'] == sorted([Q, V2, V3])
    navegador.apontar_playwright()

    def sem_bloco_no(*gids):
        def passos(pg):
            for gid in gids:
                tf._abrir_familia(pg, conteudo['estado'], gid)
                assert _ofertas(pg) is None, gid
        return passos
    # item 2: com quebra, e sem galeria
    _sessao(job, conteudo, sem_bloco_no(V1, H))
    _gravar_rascunho(j, conteudo, {Q: tcp._familia(job, Q), V2: tcp._familia(job, V2), V3: tcp._familia(job, V3),
                                   V1: _f(None)})
    conteudo = te.montar(job)
    assert conteudo['estado']['confirmadas'] == sorted([Q, V2, V3])
    grupos = {x['id']: x for o in conteudo['estado']['orientacoes'] for x in o['grupos']}

    def ofertas_do_1350(pg):
        tf._abrir_familia(pg, conteudo['estado'], V1)
        b = _ofertas(pg)
        return None if b is None else [(x['origens'], x['elementos']) for x in b['ofertas']]
    # item 2: o destino fora_do_c; item 3: a origem fora_do_c
    grupos[V1]['fora_do_c'] = True
    assert _sessao(job, conteudo, ofertas_do_1350) is None
    grupos[V1]['fora_do_c'], grupos[Q]['fora_do_c'] = False, True
    assert _sessao(job, conteudo, ofertas_do_1350) == [([V3, V2], [el['apoio']])]
    grupos[Q]['fora_do_c'] = False
    # item 3: a confirmacao de outra versao da galeria (o servidor nao conta) e a origem fora de estado.confirmadas
    dados = tcp._rascunho(job)
    dados['familias'][V3]['confirmacao']['galeria'] = '0.19.3'
    contratos.gravar(job / tr.ARQUIVO, dados, tr.ESQUEMA)
    velho = te.montar(job)
    assert velho['estado']['confirmadas'] == sorted([Q, V2])
    velho['estado']['confirmadas'] = [Q]
    assert _sessao(job, velho, ofertas_do_1350) == [([Q], [el['icone1']])]
    dados['familias'][V3]['confirmacao']['galeria'] = tcp._rascunho(job)['familias'][Q]['confirmacao']['galeria']
    contratos.gravar(job / tr.ARQUIVO, dados, tr.ESQUEMA)
    conteudo = te.montar(job)
    assert conteudo['estado']['confirmadas'] == sorted([Q, V2, V3])

    def principal(pg):
        # item 5: a mesma orientacao vem antes da proporcao mais perto (o quadrado); o 2160 e o 300x600 tem a mesma
        # proporcao, e o confirmado por ultimo (o 300x600) vem antes
        tf._abrir_familia(pg, conteudo['estado'], V1)
        b = _ofertas(pg)['ofertas']
        assert [(x['origens'], x['elementos']) for x in b] == [([V3, V2], [el['apoio']]), ([Q], [el['icone1']])]
        assert b[0]['frase'] == 'No 300x600 e no 1080x2160, você apagou %s.' % nome['apoio']
        # item 10: a origem que deixa de estar confirmada sai da oferta (o DA mexe nela)
        tf._abrir_familia(pg, conteudo['estado'], V3)
        _mover(pg, el['titulo'])
        tf._abrir_familia(pg, conteudo['estado'], V1)
        assert [x['origens'] for x in _ofertas(pg)['ofertas']] == [[V2], [Q]]
        tf._abrir_familia(pg, conteudo['estado'], V2)
        _mover(pg, el['titulo'])
        tf._abrir_familia(pg, conteudo['estado'], V1)
        b = _ofertas(pg)['ofertas']
        assert [x['origens'] for x in b] == [[Q]] and b[0]['frase'] == 'No 1080x1080, você apagou %s.' % nome['icone1']
        # item 12: a familia que so olhou o primeiro cartao grava a versao do palco, nao null
        assert tcp._familia(job, V1)['versao'] is None
        cartao = pg.evaluate(JS_CARTAO)
        assert cartao
        _aceitar(pg, 0)
        f = tcp._familia(job, V1)
        assert f['versao'] == cartao and f['edicoes'] == _apagar_eds(el['icone1'])
        assert pg.evaluate(tcp.JS_VISTA)['mensagem'] == ('Saiu %s, como no 1080x1080. Desfazer traz de volta.'
                                                         % nome['icone1'])
        _confirmar(pg, job, V1)
        # item 10: a origem desconfirmada nao mexe na familia que clicou (uma foto)
        tf._abrir_familia(pg, conteudo['estado'], Q)
        _mover(pg, el['titulo'])
        assert not tcp._familia(job, Q).get('confirmada')
        tf._abrir_familia(pg, conteudo['estado'], V1)
        assert _ofertas(pg) is None and tted._quantos_no_palco(pg, el['icone1']) == 0
        return f
    f = _sessao(job, conteudo, principal)
    depois = tcp._familia(job, V1)
    assert depois['confirmada'] is True and depois['edicoes'] == f['edicoes'] and depois['versao'] == f['versao']
    assert V1 in te.montar(job)['estado']['confirmadas']


# ------------------------------------------------------------------ a origem com copia e o Salvar
def test_origem_com_copia_e_o_salvar_igual_a_previa(tmp_path):
    """Itens 13 e 8 da spec, e o destino com copia (2)."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    j = _job(tmp_path)
    job, conteudo, g, el, nome = j['job'], j['conteudo'], j['gid'], j['el'], j['nome']
    H, V1, V2, V3, Q = g['h2048x720'], g['v1080x1350'], g['v1080x2160'], g['v300x600'], g['q1080x1080']
    # o passo 2 no rascunho (o Salvar pede), cada familia com galeria na primeira versao limpa
    _gravar_rascunho(j, conteudo, {gid: _f(tfd._versao_limpa(conteudo, gid)) for gid in (V1, V2, V3, Q)})
    conteudo = te.montar(job)
    navegador.apontar_playwright()
    with _servidor(job, conteudo) as srv, sync_playwright() as pw:
        nav, pg = tf._pagina(pw, srv)
        try:
            # o 2160 apaga a linha (o circulo a galeria dele ja tira); o 1350 copia o layout dele (decisao 215)
            tf._abrir_familia(pg, conteudo['estado'], V2)
            _apagar(pg, el['linha'])
            tf._abrir_familia(pg, conteudo['estado'], V1)
            pg.evaluate('() => document.querySelector("#cabecalho-familia .copiar-layout").open = true')
            pg.evaluate('() => document.querySelector(\'#cabecalho-familia .copiar-layout '
                        '[data-ato="familia_copiar"][data-formato="v1080x2160"]\').click()')
            tp._esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
            tcp._responder(pg, 'sim')
            tp._esperar(pg, tcp.JS_COM_A_COPIA)
            f = tcp._familia(job, V1)
            apagados = [e['elemento'] for e in f['edicoes'] if e['acao'] == 'apagar']
            # o circulo que a versao do 2160 tirou chega como apagado (decisao 215, 6), e a linha do DA tambem
            assert set(apagados) == {el['circulo'], el['linha']} and f['copiado_de']['familia'] == V2
            # item 2: o destino com a copia nao recebe; o quadrado ainda nao tem origem confirmada
            assert _ofertas(pg) is None
            _confirmar(pg, job, V1)
            tf._abrir_familia(pg, conteudo['estado'], Q)
            # item 13: so a linha viaja; o circulo, que chegou como apagado, a versao do quadrado ja tira
            b = _ofertas(pg)['ofertas']
            assert [(x['origens'], x['elementos']) for x in b] == [([V1], [el['linha']])]
            assert b[0]['frase'] == 'No 1080x1350, você apagou %s.' % nome['linha']
            _aceitar(pg, 0)
            assert tcp._familia(job, Q)['edicoes'] == _apagar_eds(el['linha'])
            _confirmar(pg, job, Q)
        finally:
            nav.close()
    # item 8: o resto confirmado e "Salvar e seguir" pelas rotas; o hash da previa e o do Salvar, sem pendencia
    conteudo = te.montar(job)
    _gravar_rascunho(j, conteudo, confirmar=(H, V2, V3))
    conteudo = te.montar(job)
    s = _servidor(job, conteudo).iniciar()
    try:
        biscoito = tts._entrar(s)
        dados = tcp._rascunho(job)
        assert all(f.get('confirmada') for f in dados['familias'].values())
        vista = {k: dados[k] for k in ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design',
                                       'design_camadas') if k in dados}
        tfd._ato(s, biscoito, 'salvar', {'rascunho': vista})
    finally:
        s.parar()
    conteudo = te.montar(job)
    assert conteudo['estado']['briefing']['salvo'] is True
    fq = tcp._familia(job, Q)
    p = edicao.previa_gravada(conteudo['editar'], Q, fq)
    assert edicao.hash_dos_layouts(p) == fq['confirmacao']['layouts']
    m = next(x for x in p['membros'] if x['formato'] == 'q1080x1080')
    d = contratos.ler(job / nd.PASTA / 'q1080x1080.json', nd.ESQUEMA)
    tfd._confere_igual(m, d)
    assert el['linha'] not in _ids_no_palco(m) and el['linha'] not in tfd._caixas_gravadas(d)
