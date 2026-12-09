# -*- coding: utf-8 -*-
"""C3, passo 1 (a rede antes de mexer): o que o passo 1 mostra quando o servidor recusa os formatos escritos na tela.

Hoje a pagina guarda as regras dos formatos escritos quando abre (digitadosRegras), e a medida da folha confirmada
depois disso so aparece na recusa do servidor. Dois casos, no job sintetico com as folhas de teste (globo, 640x320 e
300x600), com a medida 640x320 confirmada por outra tela do mesmo job:
  - ja na folha: a medida e confirmada com a pagina aberta, e o DA escreve 640x320 e clica Acrescentar;
  - recusa no Confirmar: o DA escreve 640x320 e clica Acrescentar; com a janela aberta, a medida e confirmada; o DA
    clica Sim.
Nos dois o formato nao entra no job.
"""
from apoio import foto_dos_digitados as afd
from apoio import pagina as apag
from apoio import partida as apar
from vapt.chromium import navegador
from vapt.specs import digitados as dg


# HOJE_DIGITADOS: o texto que a pagina mostra nos dois casos. A recusa do servidor leva o codigo dos digitados e o
# motivo (servidor.Recusa): no Acrescentar, a caixa do campo mostra a mensagem do erro com a medida; no Confirmar, o
# rodape mostra a mesma mensagem.
MOTIVO_JA_NA_FOLHA = 'O formato 640 x 320 já vem da folha de spec. Ele já está em Formatos do job.'
HOJE_DIGITADOS = {
    'ja na folha, depois do Acrescentar': {
        'erro': MOTIVO_JA_NA_FOLHA,
        'previa': 'Vai entrar: 640 x 320.',
        'campo': '640x320',
        'lista': [],
        'janela': False,
        'rodape': '',
        'selo': 'Suas escolhas ficam salvas no rascunho',
        'ato': 'erro'},
    'recusa no Confirmar, janela aberta': {
        'erro': '',
        'previa': 'Vai entrar: 640 x 320.',
        'campo': '640x320',
        'lista': [],
        'janela': True,
        'rodape': '',
        'selo': 'Suas escolhas ficam salvas no rascunho',
        'ato': ''},
    'recusa no Confirmar, depois do Sim': {
        'erro': '',
        'previa': 'Vai entrar: 640 x 320.',
        'campo': '640x320',
        'lista': [],
        'janela': False,
        'rodape': MOTIVO_JA_NA_FOLHA,
        'selo': 'O clique não foi registrado. O motivo está no rodapé.',
        'ato': 'erro'},
}
JANELA_DO_640X320 = ('O formato 640 x 320 entra no job como você digitou, sem folha de spec. Ele aparece em Formatos '
                     'e giro, e as famílias passam a contar com ele. Você pode remover o formato aqui mesmo, depois.')
MEDIDA = (640, 320)  # numero-neutro: a medida da folha sintetica mesma (apoio.partida)


def test_formato_ja_na_folha_depois_que_a_pagina_abriu(pw, tmp_path):
    job, _funcoes = apar.criar(tmp_path)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        afd.confirmar_a_medida_da_folha(job, MEDIDA)
        afd.escrever(pg, '640x320')
        # o servidor recusa no pedido: a janela nem abre
        assert apag.esperar_ate(lambda: pg.evaluate(afd.JANELA_OU_FIM)) == 'erro'
        foto = afd.foto(pg)
    assert foto == HOJE_DIGITADOS['ja na folha, depois do Acrescentar']
    assert dg.conferir(job, {'acao': 'acrescentar', 'texto': '640x320'}) == 'ja_na_folha'
    assert dg.mensagem(dg.erro_do_pedido(job, {'acao': 'acrescentar', 'texto': '640x320'})) == MOTIVO_JA_NA_FOLHA
    assert dg.lista(job) == []


def test_formato_recusado_no_confirmar(pw, tmp_path):
    job, _funcoes = apar.criar(tmp_path)
    navegador.apontar_playwright()
    with apag.Tela(pw, job) as pg:
        afd.escrever(pg, '640x320')
        pg.wait_for_selector('#confirmacao[open]')
        aberta = afd.foto(pg)
        texto = pg.evaluate('() => document.getElementById("confirmacao-texto").innerText')
        afd.confirmar_a_medida_da_folha(job, MEDIDA)
        afd.responder_sim(pg)
        assert apag.esperar_ate(lambda: pg.evaluate(afd.FEITO_OU_ERRO)) == 'erro'
        depois = afd.foto(pg)
    assert texto == JANELA_DO_640X320
    assert aberta == HOJE_DIGITADOS['recusa no Confirmar, janela aberta']
    assert depois == HOJE_DIGITADOS['recusa no Confirmar, depois do Sim']
    assert dg.lista(job) == []
