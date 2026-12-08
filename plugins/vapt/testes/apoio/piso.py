# -*- coding: utf-8 -*-
"""O KV do piso do DA."""
from apoio import confirmacao as aconf
from apoio import derivacao as ap
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd


CONF = aconf.confirmacao(em='2026-11-11T10:00:00-03:00')


# KV sintetico 400 x 200: fundo, titulo e apoio a esquerda, a assinatura embaixo do apoio e um produto a direita. A
# distancia da assinatura ao apoio na mestre e 46 px (o vizinho de conteudo mais perto na altura)
FUNDO, TITULO, APOIO, ASSINATURA, PRODUTO = 1, 10, 20, 30, 41


CAIXAS_KV = {FUNDO: [0, 0, 400, 200], TITULO: [24, 30, 220, 62], APOIO: [24, 74, 200, 94],
             ASSINATURA: [24, 140, 84, 170], PRODUTO: [300, 40, 340, 170]}


TIPOS = {FUNDO: 'pixel', TITULO: 'texto', APOIO: 'texto', ASSINATURA: 'smart_embutido', PRODUTO: 'pixel'}


CORPOS = {TITULO: 28, APOIO: 12}


FUN = {FUNDO: 'fundo', TITULO: 'titulo', APOIO: 'texto_de_apoio', ASSINATURA: 'logo_principal', PRODUTO: 'sujeito'}


A, T, P = 'el%d' % ASSINATURA, 'el%d' % TITULO, 'el%d' % APOIO


FAMILIAS = {'horizontal': [('h1', 800, 400), ('h2', 840, 420)]}


# a assinatura encolhida pelo DA abaixo do piso de escala da 133
PEQUENA = [{'elemento': A, 'acao': 'escalar', 'fator': 0.3, 'fx': 0, 'fy': 1}]


def laudo():
    return ap.laudo(400, 200, [ap.camada(k, TIPOS[k], CAIXAS_KV[k], corpo=CORPOS.get(k)) for k in sorted(CAIXAS_KV)])


def briefing(edicoes):
    formatos = [ap.formato(i, w, h) for fs in FAMILIAS.values() for i, w, h in fs]
    b = ap.briefing(funcoes=FUN, formatos=formatos)
    b['composicoes'] = [{'familia': g, 'formatos': [i for i, _w, _h in fs], 'versao': None, 'edicoes': list(edicoes),
                         'confirmada': True, 'confirmacao': dict(CONF)} for g, fs in FAMILIAS.items()]
    return b


def derivar(edicoes):
    b = briefing(edicoes)
    contratos.validar(b, mb.ESQUEMA)
    assert mb.conferir(laudo(), b) == []
    ctx = nd.contexto(laudo(), b)
    return ctx, nd.derivar_em_memoria(ctx, specs={})['formatos']
