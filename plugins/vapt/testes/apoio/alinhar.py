# -*- coding: utf-8 -*-
"""O KV do alinhamento (bloco de icones, linha e assinatura)."""
from apoio import confirmacao as aconf
from apoio import derivacao as ap
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta


CONF = aconf.confirmacao(em='2026-11-11T10:00:00-03:00')


# KV A sintetico 400 x 200: fundo, bloco de texto a esquerda (titulo, linha, apoio), dois icones embaixo do bloco,
# packshot a direita (circulo de fundo, garrafa, copo e lata) e a assinatura no canto
FUNDO, TITULO, LINHA, APOIO, ICONE1, ICONE2, ASSINATURA = 1, 11, 12, 20, 21, 22, 30


CIRCULO, GARRAFA, COPO, LATA = 40, 41, 42, 43


CAIXAS_KV = {FUNDO: [0, 0, 400, 200], TITULO: [24, 40, 200, 72], LINHA: [24, 80, 120, 84], APOIO: [24, 92, 190, 112],
             ICONE1: [24, 124, 44, 144], ICONE2: [52, 124, 72, 144], ASSINATURA: [330, 166, 380, 186],
             CIRCULO: [250, 40, 370, 160], GARRAFA: [270, 50, 300, 160], COPO: [306, 100, 330, 160],
             LATA: [336, 96, 360, 160]}


TIPOS = {FUNDO: 'pixel', TITULO: 'texto', LINHA: 'forma', APOIO: 'texto', ICONE1: 'pixel', ICONE2: 'pixel',
         ASSINATURA: 'smart_embutido', CIRCULO: 'pixel', GARRAFA: 'pixel', COPO: 'pixel', LATA: 'pixel'}


CORPOS = {TITULO: 28, APOIO: 12}


FUN = {FUNDO: 'fundo', TITULO: 'titulo', LINHA: 'grafismo', APOIO: 'texto_de_apoio', ICONE1: 'icone_de_cta',
       ICONE2: 'icone_de_cta', ASSINATURA: 'logo_principal', CIRCULO: 'grafismo', GARRAFA: 'sujeito', COPO: 'sujeito',
       LATA: 'sujeito'}


# o bloco de texto: titulo, linha, apoio e os icones embaixo dele
BLOCO = ['el%d' % k for k in (TITULO, LINHA, APOIO, ICONE1, ICONE2)]


# as duas familias do criterio: o 2048x720 e o 1008x432, cada um com um irmao de proporcao parecida
FAMILIAS = {'horizontal-larga': [('a1', 2048, 720), ('a2', 1900, 700)],
            'horizontal-media': [('b1', 1008, 432), ('b2', 1100, 450)]}


def laudo():
    return ap.laudo(400, 200, [ap.camada(k, TIPOS[k], CAIXAS_KV[k], corpo=CORPOS.get(k)) for k in sorted(CAIXAS_KV)])


def briefing(edicoes, familias=None):
    familias = FAMILIAS if familias is None else familias
    formatos = [ap.formato(i, w, h) for fs in familias.values() for i, w, h in fs]
    b = ap.briefing(funcoes=FUN, formatos=formatos or [ap.formato('a1', 2048, 720)],
                    regras=dict(ap.REGRAS, icone_de_cta='raiz_area'),
                    ancoras=dict(ap.ANCORAS, icone_de_cta=('esquerda', 'meio')))
    b['composicoes'] = [{'familia': g, 'formatos': [i for i, _w, _h in fs], 'versao': None, 'edicoes': list(edicoes),
                         'confirmada': True, 'confirmacao': dict(CONF)} for g, fs in familias.items()]
    return b


def derivar(edicoes):
    b = briefing(edicoes)
    contratos.validar(b, mb.ESQUEMA)
    assert mb.conferir(laudo(), b) == []
    ctx = nd.contexto(laudo(), b)
    return ctx, nd.derivar_em_memoria(ctx, specs={})['formatos']


def quadro_do_membro(ctx, fid):
    f = next(x for x in ctx['briefing']['formatos'] if x['id'] == fid)
    kv = nd.mestre_do_kv(ctx)
    cf = mg.contexto_do_formato(ctx, proposta.mestre_do_membro(ctx, kv, f, {'situacao': 'derivado'}), f, specs={})
    return cf['quadro']
