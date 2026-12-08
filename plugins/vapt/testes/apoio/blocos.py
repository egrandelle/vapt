# -*- coding: utf-8 -*-
"""Camadas de bloco (mesclagem, mascara e ajuste)."""
from apoio import derivacao as ap
from vapt.briefing import modelo as mb
from vapt.derivacao import elementos as mel
from vapt.derivacao import nucleo as nd


def camada(lid, tipo, caixa, blend='NORMAL', mascara=None, ajuste=None, pais=(), corpo=None):
    c = ap.camada(lid, tipo, caixa if caixa else [0, 0, 0, 0], pais=pais, corpo=corpo)
    if not caixa:
        c['geometria']['caixa_tinta'] = None
    c['aparencia'].update(blend=blend, mascara=mascara or {'raster': False}, ajuste=ajuste, clipping=False)
    return c


def mascara(caixa, fundo=0):
    return {'raster': True, 'desativada': False, 'caixa': caixa, 'cor_fundo': fundo}


def cena():
    """KV 400x200 de baixo para cima: fundo, duas imagens que se sobrepoem (garrafa e liquido), uma luz em tela sobre
    elas, um ajuste com mascara sobre a garrafa, titulo, texto de apoio e logo."""
    camadas = [camada(1, 'pixel', [0, 0, 400, 200]),
               camada(2, 'smart_embutido', [250, 40, 330, 190]),
               camada(3, 'pixel', [260, 100, 320, 180]),
               camada(4, 'smart_embutido', [200, 0, 400, 120], blend='SCREEN'),
               camada(5, 'ajuste', None, mascara=mascara([255, 60, 325, 170]), ajuste={'tipo': 'curves'}),
               camada(10, 'texto', [20, 20, 220, 60], corpo=40),
               camada(20, 'texto', [20, 100, 200, 120], corpo=16),
               camada(30, 'smart_embutido', [340, 150, 390, 190])]
    funcoes = {1: 'fundo', 2: 'imagem', 3: 'imagem', 4: 'imagem', 5: 'imagem', 10: 'titulo', 20: 'texto_de_apoio',
               30: 'logo_principal'}
    return ap.laudo(400, 200, camadas), funcoes


def icones():
    """Titulo grande em cima de dois icones (grafismo, sem sangrar), fundo e logo."""
    return [camada(1, 'pixel', [0, 0, 400, 200]), camada(10, 'texto', [20, 40, 260, 110], corpo=60),
            camada(5, 'smart_embutido', [20, 118, 140, 146]), camada(30, 'smart_embutido', [330, 150, 380, 185])]


FUNCOES_ICONES = {1: 'fundo', 10: 'titulo', 5: 'grafismo', 30: 'logo_principal'}


ANCORAS_ICONES = {**ap.ANCORAS, 'titulo': ('esquerda', 'base'), 'grafismo': ('esquerda', 'base')}


def briefing(funcoes, formatos=None, regras_bloco=None, **k):
    b = ap.briefing(funcoes=funcoes, formatos=formatos or [ap.formato('f', 480, 300)],
                    ancoras={**ap.ANCORAS, 'imagem': ('direita', 'meio')}, **k)
    if regras_bloco:
        b['regras_bloco'] = [{'layer_id': lid, 'regra': ap.decisao(r)} for lid, r in sorted(regras_bloco.items())]
    return b


def derivar(laudo, b, ident='f'):
    return nd.derivar_em_memoria(nd.contexto(laudo, b), specs={})['formatos'][ident]


def mestre(laudo, b):
    res, _e, info = mb.resolver(laudo, b)
    return mel.montar(laudo, res, info['quadro'])


def codigos(laudo, b):
    return sorted({e['codigo'] for e in mb.conferir(laudo, b)})
