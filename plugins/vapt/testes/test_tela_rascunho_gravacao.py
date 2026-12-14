# -*- coding: utf-8 -*-
"""A gravacao do rascunho na tela: o erro em frase no rodape, a recusa com motivo, a nova tentativa e o selo do
rascunho em todas as janelas. Desde a 0.36.0 (decisao 246, 4) a falha mora so no selo do rodape; o aviso acima dos
botoes fica para a recusa que traz o motivo do servidor."""
import json
import re
import sys

import pytest

from apoio import jobs_da_tela as ajt
from apoio import leitura as alei
from apoio import moldura as amol
from apoio import pagina as apag
from vapt.tela import rascunho as tr
from sinteticos import kv_relato as kr


# tela.js: as frases do selo e da dica na falha de gravacao (0.36.0, decisao 246, 4)
ERRO_PARADO = 'Não foi possível salvar a última escolha. Ela continua na tela. Faça uma mudança para tentar de novo.'
SELO_COM_MOTIVO = 'A última escolha não foi salva. O motivo está no aviso, acima dos botões.'
DICA_ESPERA_SALVAR = 'As famílias esperam a sua última escolha ser salva.'


@pytest.fixture(scope='module')
def base(base_da_tela):
    return base_da_tela


def test_erro_do_rascunho_aparece_em_frase_abaixo_de_1280(base, pw, tmp_path):
    """D3: a 1024 px, o rascunho que nao grava aparece em frase legivel, e o selo e uma regiao viva. 0.36.0: a letra
    tem 13 px ou mais (decisao 246, 5)."""
    job, _f = ajt.copia(base, 'kva-specs-pendentes', tmp_path)
    with apag.Tela(pw, job, 1024, 768) as pg:
        assert pg.evaluate('() => document.getElementById("selo").getAttribute("role")') == 'status'
        pg.route(re.compile(r'.*/api/rascunho.*'), lambda r: r.fulfill(status=500, body='{}')
                 if r.request.method != 'GET' else r.continue_())
        apag.passo(pg, 'funcoes')
        pg.evaluate('() => document.querySelector("#arvore button").click()')
        pg.evaluate('() => document.querySelector("#detalhe button[data-funcao=imagem]").click()')
        apag.esperar(pg, '() => document.getElementById("selo").dataset.estado === "erro" ? "1" : ""', teto_s=15)
        visto = pg.evaluate('''() => { const n = document.getElementById("selo"), s = getComputedStyle(n),
            r = n.getBoundingClientRect();
            return n.textContent.includes("Não foi possível salvar") && parseFloat(s.fontSize) >= 13 && r.width > 80 &&
                   r.height > 10 && s.visibility !== "hidden"; }''')
    assert visto


@pytest.mark.parametrize('largura,altura', [(1600, 900), (1024, 768)])
def test_falha_de_gravar_aparece_no_rodape(base, pw, tmp_path, largura, altura):
    """O rascunho que nao grava: o selo do rodape diz que a escolha nao foi salva. O erro do Vapt (500) fica so no
    selo (0.36.0, decisao 246, 4); o motivo do servidor abre o aviso acima dos botoes, e o selo aponta para ele. O
    aviso sai quando a gravacao volta."""
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    estado = {'falhar': True, 'motivo': None}

    def rota(r):
        if r.request.method == 'GET' or not estado['falhar']:
            return r.continue_()
        if estado['motivo']:
            return r.fulfill(status=403, content_type='application/json; charset=utf-8',
                             body=json.dumps({'motivo': estado['motivo']}, ensure_ascii=False))
        return r.fulfill(status=500, body='')
    with apag.Tela(pw, job, largura, altura, rascunho_kv=funcoes) as pg:
        pg.route(re.compile(r'.*/api/rascunho$'), rota)
        apag.passo(pg, 'funcoes')
        apag.clicar(pg, '#arvore button[data-camada]')
        apag.clicar(pg, '#detalhe button[data-funcao=imagem]')
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""', teto_s=15)
        sem_motivo = pg.evaluate(apag.PAGINA)
        legivel = apag.legivel_perto_do_salvar(pg)
        estado['motivo'] = 'O PSD foi lido de novo com a tela aberta.'
        apag.clicar(pg, '#detalhe button[data-funcao=grafismo]')
        apag.esperar(pg, '() => document.getElementById("aviso-acoes").textContent.includes(%s) ? "1" : ""'
                     % json.dumps(estado['motivo']), teto_s=10)
        com_motivo = pg.evaluate(apag.PAGINA)
        legivel_com_motivo = apag.legivel_perto_do_salvar(pg)
        estado['falhar'] = False
        apag.clicar(pg, '#detalhe button[data-funcao=imagem]')
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""', teto_s=15)
        depois = pg.evaluate(apag.PAGINA)['aviso']
    assert 'Não foi possível salvar a última escolha.' in sem_motivo['selo'], sem_motivo
    assert sem_motivo['aviso'] == '' and legivel == 'escondido', (sem_motivo, legivel)
    assert estado['motivo'] in com_motivo['aviso'] and 'não foi salva' in com_motivo['aviso'], com_motivo
    assert legivel_com_motivo == 'ok', legivel_com_motivo
    assert com_motivo['selo'] == SELO_COM_MOTIVO, com_motivo
    assert depois == '', depois


def test_rascunho_recusado_com_motivo_mostra_a_falha_e_nao_salvando(base, pw, tmp_path):
    """Revisao adversarial (corretude D1, regressao 1): a gravacao recusada com motivo para de tentar sozinha. O
    selo e a espera das Familias dizem que a ultima escolha nao foi salva, nunca "Salvando" nem "Tudo pronto". 0.36.0
    (decisao 246, 4): a dica do rodape diz so o que a falha segura, sem repetir a falha."""
    job, ids = ajt.copia(base, 'relato', tmp_path)
    estado = {'falhar': False}

    def rota(r):
        if r.request.method == 'GET' or not estado['falhar']:
            return r.continue_()
        return apag.recusar_rascunho(r)
    with apag.Tela(pw, job, 1600, 900) as pg:
        pg.route(re.compile(r'.*/api/rascunho$'), rota)
        ajt.escolhas_do_relato(pg, ids, kr.DESIGN)
        ajt.esperar_gravado(pg)
        estado['falhar'] = True
        # o relogio da pagina sob o teste: as tentativas sozinhas so andam com o run_for abaixo
        pg.clock.install()
        apag.passo(pg, 'design')
        art = "article[data-chave='fgrafismo']"
        apag.clicar(pg, art + ' .funcao-ds-topo')
        apag.clicar(pg, art + " button[data-regra='raiz_area']")
        apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "1" : ""', teto_s=20)
        # a recusa com motivo para de tentar: passa a soma das esperas das tentativas (tela.js, REPETIR_RASCUNHO_MS)
        pg.clock.run_for(1000 + 2000 + 4000 + 8000 + 8000)  # numero-neutro: ms do tela.js
        p = pg.evaluate(apag.PAGINA)
        apag.passo(pg, 'pecas')
        q = pg.evaluate(apag.PAGINA)
    assert apag.MOTIVO_DE_TESTE in p['aviso'], p
    assert p['selo'] == SELO_COM_MOTIVO, p
    assert 'Salvando' not in p['salvar']['dica'] and p['salvar']['dica'] == DICA_ESPERA_SALVAR, p
    assert p['salvar']['desligado'], p
    assert 'Tudo pronto' not in q['espera']['texto'] and 'não foi salva' in q['espera']['texto'], q
    assert apag.MOTIVO_DE_TESTE in q['espera']['texto'], q
    # o aviso do rascunho continua depois de trocar de passo: a escolha continua sem gravar
    assert apag.MOTIVO_DE_TESTE in q['aviso'], q


def test_rascunho_que_falhou_todas_as_vezes_nao_fica_dizendo_que_salva(base, pw, tmp_path):
    """As tentativas sozinhas acabam (500): o selo diz que a escolha nao foi salva e pede uma mudanca, sem "Salvando".
    0.36.0 (decisao 246, 4): a falha fica so no selo; o aviso acima dos botoes nao abre."""
    job, ids = ajt.copia(base, 'relato', tmp_path)
    with apag.Tela(pw, job, 1600, 900) as pg:
        pg.route(re.compile(r'.*/api/rascunho$'),
                 lambda r: r.continue_() if r.request.method == 'GET' else r.fulfill(status=500, body=''))
        ajt.escolhas_do_relato(pg, ids, kr.DESIGN_MESMA_REGRA)
        apag.esperar(pg, '() => document.getElementById("selo").textContent.includes("Faça uma mudança") ? "1" : ""',
                     teto_s=60)
        p = pg.evaluate(apag.PAGINA)
    assert p['selo'] == ERRO_PARADO and p['aviso'] == '', p
    assert 'Salvando' not in p['salvar']['dica'] and p['salvar']['dica'] == DICA_ESPERA_SALVAR, p


@pytest.mark.skipif(sys.platform != 'win32', reason='so o Windows recusa trocar o arquivo aberto')
def test_rascunho_que_nao_gravou_tenta_de_novo_e_segura_a_familia(job_escala, conteudo_escala):  # noqa: F811
    job, a = job_escala['job'], job_escala['assinatura']
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, a)
        pg.mouse.click(x, y)
        pg.click('#ed-diminuir')
        apag.esperar_edicoes(pg, job, gid, 1, ao_menos=True)
        leitor = open(job / tr.ARQUIVO, 'rb')  # um leitor que segura o arquivo (um antivirus, um indexador)
        try:
            pg.click('#ed-aumentar')
            apag.esperar(pg, '() => document.documentElement.dataset.rascunho === "erro" ? "ok" : ""', 'ok')
            # a ultima escolha nao esta gravada: o botao da familia fica desligado e diz por que
            assert pg.evaluate('() => document.getElementById("confirmar-familia").disabled') is True
            # 0.38.0 (nº248 (1)): a frase leva ao selo do rodapé, onde está o que fazer
            assert pg.evaluate('() => document.getElementById("confirmar-familia").title') == (
                'A sua última mudança não foi salva. A frase embaixo, à esquerda, diz o que fazer.')
        finally:
            leitor.close()
        # o leitor soltou: a pagina tenta de novo sozinha, grava, e o botao volta
        apag.esperar(pg, apag.SALVO, teto_s=20)  # numero-neutro: segundos, mais que as tres primeiras tentativas
        assert len(alei.edicoes(job, gid)) == 2
        assert pg.evaluate('() => document.getElementById("confirmar-familia").disabled') is False


def test_fechar_logo_depois_da_edicao_grava_o_rascunho(job_escala, conteudo_escala):  # noqa: F811
    job, grupo = job_escala['job'], job_escala['grupo']
    with apag.tela(conteudo_escala, job, 1600, 900) as (_srv, pg, gid):  # numero-neutro: janela do teste
        x, y = apag.ponto(pg, grupo[0])
        pg.mouse.click(x, y)
        for eid in grupo[1:]:
            apag.shift_clique(pg, eid)
        dialogos = []
        pg.on('dialog', lambda d: (dialogos.append(d.type), d.dismiss()))
        # o "pendente" e marcado na hora da mudanca (tela.js, mudouRascunho), antes da espera do rascunho
        apag.tamanho(pg, '85')
        assert pg.evaluate('() => document.documentElement.dataset.rascunho') == 'pendente'
        # enquanto espera, o selo diz que ainda esta salvando
        assert pg.evaluate('() => document.getElementById("selo").textContent') == 'Salvando no rascunho'
        pg.close(run_before_unload=True)
        # a pagina fechou: o pedido que sobrevive ao fechamento grava no disco
        apag.esperar_ate(lambda: alei.edicoes(job, gid), teto_s=5)  # numero-neutro: segundos de teto do teste
        eds = alei.edicoes(job, gid)
        assert len(eds) == 1 and eds[0]['fator'] == 0.85 and dialogos == [], (eds, dialogos)


def test_selo_do_rascunho_mora_no_rodape_em_todos_os_estados(base, pw, tmp_path):
    """O selo fica no rodape, logo depois do passo, nas janelas de 1024 a 2048: na frase de sempre, na escolha que nao
    gravou (em frase legivel ate a 1024) e na escolha que gravou. Nada no rodape se cobre e nada rola de lado."""
    job, funcoes = ajt.copia(base, 'kva', tmp_path)
    with apag.Tela(pw, job, 1600, 900, rascunho_kv=funcoes) as pg:
        apag.passo(pg, 'pecas')
        apag.esperar(pg, '() => document.getElementById("palco").dataset.pronto || ""', teto_s=20)
        for largura, altura in amol.JANELAS:
            apag.redimensionar(pg, largura, altura)
            r = pg.evaluate(amol.JS_RODAPE)
            assert r['estado'] == 'pronto' and r['texto'] == 'Suas escolhas ficam salvas no rascunho', r
            amol.conferir_rodape(r, largura, altura)
            # revisao da 0.13.0: no rodape a frase cabe a 1280; o ponto (B6) fica so abaixo de 1100
            if largura >= 1280:  # numero-neutro: a janela do Duda
                assert not r['cortado_lado'] and r['letra'] >= 13, (largura, r)  # numero-neutro: o tom do passo
            else:
                assert r['selo'][2] - r['selo'][0] <= 10, (largura, r)  # numero-neutro: o ponto de 8 px
        # a escolha que nao grava
        apag.redimensionar(pg, 1600, 900)
        # recusada com motivo: a tela para de tentar sozinha, e o selo fica no erro enquanto o teste mede
        pg.route(re.compile(r'.*/api/rascunho.*'), lambda q: apag.recusar_rascunho(q)
                 if q.request.method != 'GET' else q.continue_())
        apag.passo(pg, 'funcoes')
        pg.evaluate('() => document.querySelector("#arvore button").click()')
        pg.evaluate('() => document.querySelector("#detalhe button[data-funcao=imagem]").click()')
        apag.esperar(pg, '() => document.getElementById("selo").dataset.estado === "erro" ? "1" : ""', teto_s=15)
        apag.passo(pg, 'pecas')
        for largura, altura in amol.JANELAS:
            apag.redimensionar(pg, largura, altura)
            r = pg.evaluate(amol.JS_RODAPE)
            # 0.36.0 (decisao 246, 4): na recusa com motivo, o selo aponta para o aviso acima dos botoes
            assert r['estado'] == 'erro' and r['texto'] == SELO_COM_MOTIVO, r
            amol.conferir_rodape(r, largura, altura)
            s = r['selo']
            # D3; 0.36.0: a letra tem 13 px ou mais (decisao 246, 5)
            assert r['letra'] >= 13 and s[2] - s[0] > 80 and s[3] - s[1] > 10, (largura, r)  # numero-neutro: D3
            # revisao da 0.13.0: a frase inteira aparece, sem corte em altura nem de lado, tambem a 1024
            assert not r['cortado_alto'] and not r['cortado_lado'], (largura, r)
        pg.unroute(re.compile(r'.*/api/rascunho.*'))
        # a escolha que grava
        apag.redimensionar(pg, 1600, 900)
        apag.passo(pg, 'funcoes')
        pg.evaluate('() => document.querySelector("#arvore button").click()')
        pg.evaluate('() => document.querySelector("#detalhe button[data-funcao=fundo]").click()')
        apag.esperar(pg, '() => document.getElementById("selo").dataset.estado === "salvo" ? "1" : ""', teto_s=30)
        for largura, altura in amol.JANELAS:
            apag.redimensionar(pg, largura, altura)
            r = pg.evaluate(amol.JS_RODAPE)
            assert r['texto'] == 'Salvo no rascunho', r
            amol.conferir_rodape(r, largura, altura)
