# -*- coding: utf-8 -*-
"""A foto da familia depois do Desfazer da copia do layout, e o corpo do autosave com copias encadeadas.

O Desfazer da copia e conta do servidor (rascunho._com_a_copia). A pagina mostra a copia e os avisos que voltam na
resposta do autosave: o cabecalho e os avisos da familia nao podem mudar sem aviso. Tudo no KV A deitado
(apoio.copia_familias.job_deitado), com a hora do Vapt parada."""
import contextlib
import json

import pytest

from apoio import copia_familias as acop
from apoio import pagina as apag
from apoio import servidor as asrv
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts


# a hora parada do Vapt: a copia guarda a hora dela (copiado_de.em)
HORA = '2026-12-09T10:00:00-03:00'


@contextlib.contextmanager
def hora_parada():
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(mb, 'agora', lambda: HORA)
        yield


# o que o DA le da familia aberta: o cabecalho, os avisos dela, o selo do palco, a mensagem da edicao, a nota da
# galeria e o aviso do rodape
JS_FOTO_DA_FAMILIA = '''() => {
  const t = id => (document.getElementById(id) || {}).textContent || '';
  const vis = id => { const n = document.getElementById(id); return !!n && !n.hidden; };
  return {cabecalho: document.getElementById('cabecalho-familia').innerText,
          aviso: vis('aviso-familia') ? t('aviso-familia') : '',
          selo_do_palco: t('selo-palco'), mensagem: t('ed-mensagem'), nota: t('nota-galeria'),
          rodape: vis('aviso-acoes') ? t('aviso-acoes') : ''};
}'''


def foto_da_familia(pg):
    apag.rede_ociosa(pg)
    return pg.evaluate(JS_FOTO_DA_FAMILIA)


def mover(pg, eid):
    apag.focar(pg, eid)
    pg.keyboard.press('ArrowRight')
    apag.esperar_salvo(pg)


def copiar(pg):
    acop.abrir_copiar(pg)
    acop.responder(pg, 'sim')
    apag.esperar(pg, acop.JS_COM_A_COPIA)


def desfazer_e_gravar(pg, job, gid, condicao):
    """Um clique no Desfazer, e a espera ate o rascunho gravado cumprir a condicao (sobre a familia gid) e a pagina
    ficar salva."""
    pg.evaluate('() => document.getElementById("ed-desfazer").click()')
    apag.esperar_ate(lambda: condicao(acop.familia(job, gid)))
    apag.esperar_salvo(pg)


def copia_de_copia(pg, j, vezes=2):
    """Na pagina: a copia no destino, uma edicao na origem e a copia de novo, vezes no total. Devolve os copiado_de
    gravados, na ordem."""
    job, conteudo, g, el = j['job'], j['conteudo'], j['gid'], j['el']
    destino, origem = g['v1080x1350'], g['v1080x1920']
    apag.abrir_familia(pg, conteudo['estado'], destino)
    mover(pg, el['assinatura'])
    copias = []
    for i in range(vezes):
        if i:
            apag.abrir_familia(pg, conteudo['estado'], origem)
            mover(pg, el['assinatura'])
            apag.abrir_familia(pg, conteudo['estado'], destino)
        copiar(pg)
        copias.append(acop.familia(job, destino)['copiado_de'])
    return copias


# o pedido do ato preso na rota: a conferencia da copia dura o que o teste quiser
PEDIR = '**/api/ato/pedir'


def desfazer_com_a_janela_aberta(pg, conteudo, origem, destino):
    """Na origem, o DA pede a copia do destino; enquanto o Vapt confere, ele volta ao destino e desfaz a copia; depois
    confirma a copia na janela."""
    apag.abrir_familia(pg, conteudo['estado'], origem)
    presos = apag.prender(pg, PEDIR)
    pg.evaluate('() => document.querySelector("#cabecalho-familia .copiar-layout").open = true')
    pg.evaluate('() => document.querySelector(\'#cabecalho-familia .copiar-layout '
                '[data-ato="familia_copiar"]\').click()')
    apag.abrir_familia(pg, conteudo['estado'], destino)
    pg.evaluate('() => document.getElementById("ed-desfazer").click()')
    assert not pg.evaluate('() => document.getElementById("confirmacao").open')
    apag.soltar(pg, presos, PEDIR)
    apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    acop.responder(pg, 'sim')


def ouvir_rascunhos(pg):
    """Os corpos de cada POST do autosave, na ordem: a lista cresce enquanto a pagina grava."""
    corpos = []
    pg.on('request', lambda r: corpos.append(r.post_data) if r.method == 'POST' and
          r.url.endswith('/api/rascunho') else None)
    return corpos


def profundidade_da_copia(f):
    """Quantas copias encadeadas a familia guarda (copiado_de, e o copiado_de do antes dele, e assim por diante)."""
    n, c = 0, f.get('copiado_de')
    while c:
        n += 1
        c = (c.get('antes') or {}).get('copiado_de')
    return n


def tamanho(corpo):
    """O tamanho que a pagina mede antes do pedido que sobrevive ao fechamento (tela.js, gravarAoFechar):
    JSON.stringify(corpo).length, em unidades de 16 bits. O corpo do POST e o mesmo texto."""
    return len(corpo.encode('utf-16-le')) // 2, json.loads(corpo)


def servidor(j):
    """O servidor da tela em modo de teste sobre o job de copia_familias.job_deitado."""
    return ts.ServidorTela(j['conteudo'], pasta=j['job'], modo_teste=True,
                           atos=ta.atos_do_job(j['job'], conteudo=j['conteudo']))


def com_avisos(pw, j, gid, **avisos):
    """A familia gid com uma edicao do DA e os avisos que so o servidor grava (layout_mudou, arquivo_trocado), como
    derrubar_por_layout e a troca do arquivo de edicao os deixam. A tela e montada de novo em j['conteudo']."""
    with servidor(j) as srv:
        nav, pg = apag.pagina(pw, srv)
        try:
            apag.abrir_familia(pg, j['conteudo']['estado'], gid)
            mover(pg, j['el']['assinatura'])
        finally:
            nav.close()
    dados = acop.rascunho(j['job'])
    dados['familias'][gid].update(avisos, confirmada=False)
    contratos.gravar(j['job'] / tr.ARQUIVO, dados, tr.ESQUEMA)
    j['conteudo'] = te.montar(j['job'])


# ------------------------------------------------------------------ a hipotese 6b: devolverPendentes
# o botao da familia aberta e o rodape: o que a pagina diz da confirmacao dela
JS_CONFIRMACAO_NA_PAGINA = '''() => {
  const b = document.getElementById('confirmar-familia');
  return {botao: b.textContent, desligado: b.disabled, selo_do_palco: document.getElementById('selo-palco').textContent,
          salvar_desligado: document.getElementById('salvar-seguir').disabled,
          dica: document.getElementById('dica-acoes').textContent};
}'''


# a gravacao do rascunho parada (salvo ou erro) e a previa pronta: a situacao, ou vazio enquanto anda
JS_GRAVACAO_PARADA = ('() => { const d = document.documentElement.dataset; return (d.rascunho === "salvo" || '
                      'd.rascunho === "pronto" || d.rascunho === "erro") && d.previa === "pronta" ? d.rascunho : ""; }')


def confirmar_familia(pg, estado, gid, eid):
    """O DA abre a familia, mexe no elemento eid (a versao fica escolhida) e confirma na janela."""
    apag.abrir_familia(pg, estado, gid)
    mover(pg, eid)
    apag.esperar(pg, '() => document.getElementById("confirmar-familia").disabled ? "" : "1"')
    apag.clicar(pg, '#confirmar-familia')
    apag.confirmar_dialogo(pg)
    apag.esperar(pg, '() => document.documentElement.dataset.estadoAto === "feito" ? "1" : ""')


def ceder_no_disco(job, gid):
    """Grava no rascunho os cedidos da familia gid (o campo que so o servidor grava) com os formatos da confirmacao
    dela: na leitura, a confirmacao deixa de valer (rascunho.confirmada_para). O resto do rascunho fica como estava."""
    dados = acop.rascunho(job)
    f = dados['familias'][gid]
    f['cedidos'] = list(f['confirmacao']['formatos'])
    contratos.gravar(job / tr.ARQUIVO, dados, tr.ESQUEMA)


def biscoito(pg):
    """O biscoito da sessao da pagina (a entrada da tela vale uma vez so)."""
    return '; '.join('%s=%s' % (c['name'], c['value']) for c in pg.context.cookies())


def no_servidor(srv, pg, gid):
    """O que o servidor diz da familia: confirmada no GET /api/rascunho e na lista confirmadas do estado."""
    b = biscoito(pg)
    codigo, _cab, corpo = asrv.pedir(srv, '/api/rascunho', cookie=b)[:3]
    assert codigo == 200
    lido = ((json.loads(corpo)['rascunho'] or {}).get('familias') or {}).get(gid) or {}
    codigo, _cab, corpo = asrv.pedir(srv, '/api/estado', cookie=b)[:3]
    assert codigo == 200
    return {'rascunho_lido': bool(lido.get('confirmada')), 'estado': gid in json.loads(corpo).get('confirmadas', [])}


def ceder_na_segunda_leitura(pg, job, gid):
    """Arma a rota da leitura do rascunho: na segunda leitura depois de armada, os cedidos de gid (None: nenhum) vao
    ao disco antes dela. Depois do Confirmar de um ato da estrutura, a pagina le o rascunho duas vezes: a do
    recarregarEstado (sincronizarConfirmacoes) e a do depoisDaEstrutura (lerRascunho). Devolve as leituras vistas."""
    lidas = []

    def rota(r):
        if r.request.method == 'GET':
            lidas.append(r.request.url)
            if len(lidas) == 2 and gid:
                ceder_no_disco(job, gid)
        r.continue_()
    pg.route('**/api/rascunho', rota)
    return lidas


def seis_b(pg, srv, j, na_segunda_leitura=True):
    """A origem X confirmada; no destino D, o DA pede a copia de X e, enquanto o Vapt confere, mexe no palco de D (a
    mudanca espera a janela). X perde a confirmacao na leitura (os cedidos gravados no disco): entre as duas leituras
    do rascunho que seguem o Confirmar da copia (na_segunda_leitura), ou com a janela aberta, antes do Confirmar.
    Devolve o que a pagina e o servidor dizem de X, antes e depois."""
    job, conteudo, g, el = j['job'], j['conteudo'], j['gid'], j['el']
    destino, origem = g['v1080x1350'], g['v1080x1920']
    confirmar_familia(pg, conteudo['estado'], origem, el['assinatura'])
    r = {'antes': {'disco': bool(acop.familia(job, origem).get('confirmada')), **no_servidor(srv, pg, origem)}}
    apag.abrir_familia(pg, conteudo['estado'], destino)
    presos = apag.prender(pg, PEDIR)
    pg.evaluate('() => document.querySelector("#cabecalho-familia .copiar-layout").open = true')
    pg.evaluate('() => document.querySelector(\'#cabecalho-familia .copiar-layout '
                '[data-ato="familia_copiar"]\').click()')
    apag.esperar_preso(pg, presos)
    # a mudanca no destino, com a janela do ato aberta: ela so fica marcada (tela.js, mudouRascunho)
    apag.focar(pg, el['assinatura'])
    pg.keyboard.press('ArrowRight')
    apag.soltar(pg, presos, PEDIR)
    apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    posts = srv.contagem['rascunho']
    if na_segunda_leitura:
        lidas = ceder_na_segunda_leitura(pg, job, origem)
    else:
        ceder_no_disco(job, origem)
        lidas = ceder_na_segunda_leitura(pg, job, None)
    acop.responder(pg, 'sim')
    r['situacao'] = apag.esperar_ate(lambda: pg.evaluate(JS_GRAVACAO_PARADA))
    pg.unroute('**/api/rascunho')
    r['leituras'] = len(lidas)
    r['gravou_depois_do_ato'] = srv.contagem['rascunho'] > posts
    disco = acop.familia(job, origem)
    r['depois'] = {'disco': bool(disco.get('confirmada')), 'cedidos': disco.get('cedidos') == ['v1080x1920'],
                   **no_servidor(srv, pg, origem)}
    apag.abrir_familia(pg, conteudo['estado'], origem)
    apag.esperar_ate(lambda: pg.evaluate(JS_GRAVACAO_PARADA))
    r['pagina_em_x'] = pg.evaluate(JS_CONFIRMACAO_NA_PAGINA)
    return r


# ------------------------------------------------------------------ a resposta do autosave na pagina
def tirada_no_autosave(pg, srv, j):
    """A origem X confirmada. Os cedidos dela vao ao disco por fora do servidor: na leitura, a confirmacao de X deixa de
    valer. O DA mexe no destino, e so a resposta desse autosave diz a pagina que X perdeu a confirmacao (nenhuma
    leitura do rascunho no meio). Devolve o que a pagina e o servidor dizem de X."""
    job, conteudo, g, el = j['job'], j['conteudo'], j['gid'], j['el']
    destino, origem = g['v1080x1350'], g['v1080x1920']
    confirmar_familia(pg, conteudo['estado'], origem, el['assinatura'])
    apag.rede_ociosa(pg)
    r = {'antes': pg.evaluate(JS_CONFIRMACAO_NA_PAGINA)['botao']}
    ceder_no_disco(job, origem)
    leituras = []

    def contar(q):
        if q.method == 'GET' and q.url.endswith('/api/rascunho'):
            leituras.append(q.url)
    pg.on('request', contar)
    apag.abrir_familia(pg, conteudo['estado'], destino)
    mover(pg, el['assinatura'])
    apag.abrir_familia(pg, conteudo['estado'], origem)
    apag.rede_ociosa(pg)
    pg.remove_listener('request', contar)
    r['leituras'] = len(leituras)
    r['pagina_em_x'] = pg.evaluate(JS_CONFIRMACAO_NA_PAGINA)
    r['servidor'] = no_servidor(srv, pg, origem)['rascunho_lido']
    return r


# o aviso acima do palco da familia aberta
JS_AVISO_DA_FAMILIA = '() => document.getElementById("aviso-familia").textContent'


def sem_layout_mudou_no_disco(job, gid):
    """Tira do rascunho gravado o aviso de layout mudado da familia gid (um campo que so o servidor grava)."""
    dados = acop.rascunho(job)
    dados['familias'][gid].pop('layout_mudou', None)
    contratos.gravar(job / tr.ARQUIVO, dados, tr.ESQUEMA)


def respostas_fora_de_ordem(pg, j, gid):
    """A familia gid aberta, com o aviso de layout mudado gravado. O DA mexe no palco e a rota segura a resposta desse
    primeiro autosave, ja feito no servidor. O aviso sai do disco, o DA mexe de novo, e o segundo autosave volta
    antes. Depois a resposta do primeiro volta. Devolve o aviso da familia depois de cada resposta."""
    job, el = j['job'], j['el']
    apag.abrir_familia(pg, j['conteudo']['estado'], gid)
    r = {'aberta': pg.evaluate(JS_AVISO_DA_FAMILIA)}
    presos = []

    def rota(q):
        if q.request.method == 'POST' and not presos:
            # o pedido vai ao servidor com os cabecalhos da pagina. O Chromium so poe o Sec-Fetch-Site depois da rota,
            # e o servidor o exige na escrita: ele vai aqui com o valor que o Chromium poria
            cab = dict(q.request.all_headers(), **{'sec-fetch-site': 'same-origin'})
            presos.append((q, q.fetch(headers=cab)))
        else:
            q.continue_()
    pg.route('**/api/rascunho', rota)
    try:
        apag.focar(pg, el['assinatura'])
        pg.keyboard.press('ArrowRight')
        apag.esperar_com_pagina(pg, lambda: presos)
        sem_layout_mudou_no_disco(job, gid)
        apag.focar(pg, el['assinatura'])
        pg.keyboard.press('ArrowRight')
        apag.esperar_salvo(pg)
        r['segunda'] = pg.evaluate(JS_AVISO_DA_FAMILIA)
        primeira, resposta = presos[0]
        primeira.fulfill(response=resposta)
        apag.rede_ociosa(pg)
        apag.esperar_salvo(pg)
        apag.quadros(pg)
        r['primeira'] = pg.evaluate(JS_AVISO_DA_FAMILIA)
    finally:
        pg.unroute('**/api/rascunho')
    r['disco'] = acop.familia(job, gid).get('layout_mudou')
    return r


# a gravacao do rascunho em erro, e a familia aberta sem aviso
JS_RASCUNHO_EM_ERRO = '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""'
JS_SEM_AVISO_DA_FAMILIA = '() => document.getElementById("aviso-familia").textContent ? "" : "1"'


def mais_novo_falha(pg, j, gid):
    """A familia gid aberta, com o aviso de layout mudado na pagina e fora do disco. O DA mexe no palco e a rota segura
    a resposta desse primeiro autosave, ja feito no servidor. O DA mexe de novo, e a rota responde 500 ao segundo, sem
    passar pelo servidor. A nova tentativa da pagina fica presa. Depois a resposta do primeiro volta, e por fim a nova
    tentativa passa. Devolve o aviso da familia em cada etapa."""
    job, el = j['job'], j['el']
    apag.abrir_familia(pg, j['conteudo']['estado'], gid)
    r = {'aberta': pg.evaluate(JS_AVISO_DA_FAMILIA)}
    sem_layout_mudou_no_disco(job, gid)
    posts, presos, depois, soltos = [], [], [], []

    def rota(q):
        if q.request.method != 'POST':
            q.continue_()
            return
        posts.append(q.request.url)
        if len(posts) == 1:
            # o Sec-Fetch-Site vai com o valor que o Chromium poria (respostas_fora_de_ordem)
            cab = dict(q.request.all_headers(), **{'sec-fetch-site': 'same-origin'})
            presos.append((q, q.fetch(headers=cab)))
        elif len(posts) == 2:
            q.fulfill(status=500, body='')  # numero-neutro: HTTP
        elif soltos:
            q.continue_()
        else:
            depois.append(q)
    pg.route('**/api/rascunho', rota)
    try:
        apag.focar(pg, el['assinatura'])
        pg.keyboard.press('ArrowRight')
        apag.esperar_com_pagina(pg, lambda: presos)
        apag.focar(pg, el['assinatura'])
        pg.keyboard.press('ArrowRight')
        apag.esperar(pg, JS_RASCUNHO_EM_ERRO)
        r['falhou'] = pg.evaluate(JS_AVISO_DA_FAMILIA)
        primeira, resposta = presos[0]
        primeira.fulfill(response=resposta)
        apag.esperar(pg, JS_SEM_AVISO_DA_FAMILIA)
        r['primeira'] = pg.evaluate(JS_AVISO_DA_FAMILIA)
        soltos.append(True)
        for q in depois:
            q.continue_()
        apag.esperar_salvo(pg)
        r['salvo'] = pg.evaluate(JS_AVISO_DA_FAMILIA)
    finally:
        pg.unroute('**/api/rascunho')
    r['disco'] = acop.familia(job, gid).get('layout_mudou')
    return r
