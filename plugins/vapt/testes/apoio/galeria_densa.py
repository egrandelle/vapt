# -*- coding: utf-8 -*-
"""KV densos da revisao da galeria."""
from apoio import derivacao as ap
from apoio import galeria as agal
from vapt.derivacao import nucleo as nd


REGRAS = dict(agal.REGRAS, informacao_de_evento='altura', logo_de_parceiro='altura', url_ou_contato='altura')


def job(largura, altura, camadas, funcoes, ancoras, formatos, regras=None):
    cams = [ap.camada(lid, tipo, caixa, corpo=corpo) for lid, tipo, caixa, corpo in camadas]
    b = ap.briefing(funcoes=funcoes, regras=regras or REGRAS, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(ap.laudo(largura, altura, cams), b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in b['formatos']}


def kv_c():
    """KV horizontal 1600 x 900 denso: titulo, apoio, uma grade 2 x 4 de informacoes, quatro logos de parceiro, a
    marca e o contato."""
    cams = [(1, 'pixel', [0, 0, 1600, 900], None), (2, 'texto', [80, 60, 1100, 200], 110),
            (3, 'texto', [80, 230, 900, 280], 30)]
    fun = {1: 'fundo', 2: 'titulo', 3: 'texto_de_apoio'}
    lid = 10
    for linha in range(4):
        for col in range(2):
            cams.append((lid, 'texto', [80 + 560 * col, 320 + 80 * linha, 560 + 560 * col, 370 + 80 * linha], 34))
            fun[lid] = 'informacao_de_evento'
            lid += 1
    for k in range(4):
        cams.append((lid, 'pixel', [80 + 200 * k, 700, 240 + 200 * k, 780], None))
        fun[lid] = 'logo_de_parceiro'
        lid += 1
    cams += [(lid, 'pixel', [1300, 700, 1520, 820], None), (lid + 1, 'texto', [1250, 60, 1520, 100], 28)]
    fun[lid], fun[lid + 1] = 'logo_principal', 'url_ou_contato'
    anc = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'), 'texto_de_apoio': ('esquerda', 'meio'),
           'informacao_de_evento': ('esquerda', 'meio'), 'logo_de_parceiro': ('esquerda', 'base'),
           'logo_principal': ('direita', 'base'), 'url_ou_contato': ('direita', 'topo')}
    return 1600, 900, cams, fun, anc


def kv_denso():
    """KV vertical 1080 x 1920 com foto, titulo, 14 linhas de informacao, 6 icones iguais, a marca e o legal colado."""
    cams = [(1, 'pixel', [0, 0, 1080, 1920], None), (2, 'pixel', [600, 1100, 1080, 1920], None),
            (3, 'texto', [80, 80, 1000, 300], 120)]
    fun = {1: 'fundo', 2: 'sujeito', 3: 'titulo'}
    lid = 10
    for k in range(14):
        cams.append((lid, 'texto', [80, 340 + 70 * k, 560, 390 + 70 * k], 30))
        fun[lid] = 'informacao_de_evento'
        lid += 1
    for k in range(6):
        cams.append((lid, 'pixel', [80 + 80 * k, 1360, 140 + 80 * k, 1420], None))
        fun[lid] = 'grafismo'
        lid += 1
    cams += [(lid, 'pixel', [80, 1700, 400, 1800], None), (lid + 1, 'texto', [60, 1880, 1020, 1900], 12)]
    fun[lid], fun[lid + 1] = 'logo_principal', 'texto_legal'
    anc = {'fundo': ('centro', 'meio'), 'sujeito': ('direita', 'base'), 'titulo': ('esquerda', 'topo'),
           'informacao_de_evento': ('esquerda', 'meio'), 'grafismo': ('esquerda', 'meio'),
           'logo_principal': ('esquerda', 'base'), 'texto_legal': ('centro', 'base')}
    return 1080, 1920, cams, fun, anc
