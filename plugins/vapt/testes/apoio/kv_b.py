# -*- coding: utf-8 -*-
"""O KV B em memoria (o bloco de icones, a assinatura e o packshot) e o layout de um membro com as edicoes do DA."""
from apoio import derivacao as ap
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.derivacao import solver as mod_solver


TOL = 0.5  # numero-neutro: px de folga do arredondamento da derivacao


def layout(ctx, antes, fid, edicoes, elementos=None):
    kv = nd.mestre_do_kv(ctx)
    f = next(x for x in ctx['briefing']['formatos'] if x['id'] == fid)
    cf = mg.contexto_do_formato(ctx, proposta.mestre_do_membro(ctx, kv, f, antes.get(fid)), f, specs={})
    extra = {'kv_por_id': {e['id']: e for e in kv['elementos']},
             'conteudo': [e['id'] for e in kv['elementos'] if mod_solver.conteudo_da_derivacao(e)],
             'kv_caixas': {e['id']: [float(x) for x in e['caixa']] for e in kv['elementos']},
             'kv_tamanho': (float(kv['largura']), float(kv['altura']))}
    return proposta.layout_do_membro(cf, elementos if elementos is not None else antes[fid]['elementos'], edicoes,
                                     **extra)


# KV B sintetico 400 x 200 montado a mao: titulo, linha, apoio, dois icones e a assinatura a esquerda; o packshot a
# direita (circulo de fundo, garrafa, copo e lata com a base na mesma linha)
FUNDO, TIT, LIN, APO, IC1, IC2, ASS, CIR, GAR, COP, LAT = 1, 10, 12, 20, 50, 51, 30, 40, 41, 42, 43
CAIXAS_B = {TIT: [20, 30, 104, 62], LIN: [22, 70, 102, 74], APO: [20, 82, 114, 98], IC1: [22, 112, 42, 132],
            IC2: [50, 112, 70, 132], ASS: [22, 168, 72, 188], CIR: [250, 70, 380, 200], GAR: [268, 80, 298, 200],
            COP: [306, 136, 332, 200], LAT: [340, 124, 366, 200]}
TIPOS_B = {TIT: 'texto', APO: 'texto', ASS: 'smart_embutido'}
CORPOS_B = {TIT: 28, APO: 12}
FUN_B = {FUNDO: 'fundo', TIT: 'titulo', LIN: 'grafismo', APO: 'texto_de_apoio', IC1: 'icone_de_cta',
         IC2: 'icone_de_cta', ASS: 'logo_principal', CIR: 'grafismo', GAR: 'sujeito', COP: 'sujeito', LAT: 'sujeito'}
USADAS_B = {'fundo': ('cover', 'centro', 'meio'), 'titulo': ('raiz_area', 'esquerda', 'topo'),
            'texto_de_apoio': ('raiz_area', 'esquerda', 'meio'), 'logo_principal': ('raiz_area', 'direita', 'base'),
            'grafismo': ('contain', 'centro', 'meio'), 'icone_de_cta': ('raiz_area', 'esquerda', 'meio'),
            'sujeito': ('raiz_area', 'centro', 'meio')}
PRODUTOS_B = ['el%d' % k for k in (GAR, COP, LAT)]
PACK_B = PRODUTOS_B + ['el%d' % CIR]
FAMILIA_B = [('h1', 800, 400), ('h2', 840, 400), ('h3', 880, 400)]


def contexto_b():
    camadas = [ap.camada(FUNDO, 'pixel', [0, 0, 400, 200])]
    camadas += [ap.camada(k, TIPOS_B.get(k, 'pixel'), CAIXAS_B[k], corpo=CORPOS_B.get(k)) for k in sorted(CAIXAS_B)]
    b = ap.briefing(funcoes=FUN_B, regras=dict(ap.REGRAS, **{f: r for f, (r, _x, _y) in USADAS_B.items()}),
                    ancoras=dict(ap.ANCORAS, **{f: (x, y) for f, (_r, x, y) in USADAS_B.items()}),
                    formatos=[ap.formato(i, w, h) for i, w, h in FAMILIA_B])
    contratos.validar(b, mb.ESQUEMA)
    ctx = nd.contexto(ap.laudo(400, 200, camadas), b)
    return ctx, nd.derivar_em_memoria(ctx, specs={})['formatos']
