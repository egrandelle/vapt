# -*- coding: utf-8 -*-
"""O KV da sangria (o packshot com a lata e o logo)."""
import json

import pytest

from apoio import confirmacao as aconf
from apoio import derivacao as ap
from apoio import job as ajob
from apoio import leitura as alei
from apoio.derivacao import ROT0
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd


CONF = aconf.confirmacao(em='2026-11-11T10:00:00-03:00')


# o packshot sintetico do KV 400 x 200: o circulo de fundo (grafismo, sangra na base do KV) e, na frente dele, a
# garrafa, o copo e a lata (sujeito), inteiros no KV
LOGO, CIRCULO, GARRAFA, COPO, LATA = 30, 40, 41, 42, 43


CAIXAS_KV = {LOGO: [20, 20, 70, 55], CIRCULO: [250, 70, 380, 200], GARRAFA: [270, 75, 300, 190],
             COPO: [305, 125, 330, 190], LATA: [335, 115, 360, 190]}


FUN = {1: 'fundo', LOGO: 'logo_principal', CIRCULO: 'grafismo', GARRAFA: 'sujeito', COPO: 'sujeito', LATA: 'sujeito'}


PRODUTOS = ['el%d' % k for k in (GARRAFA, COPO, LATA)]


GRUPO = PRODUTOS + ['el%d' % CIRCULO]


HORIZONTAIS = [('h1', 800, 400), ('h2', 840, 400), ('h3', 880, 400)]


# decisao 199 (etapa E4): o arquivo de edicao da familia, o de maior area; o h1 e o h2 copiam o layout aprovado nele.
# Os criterios abaixo de "cada membro" valem no arquivo de edicao, e nos outros pela copia (o grupo junto, na escala s)
REF = 'h3'


TOL = 0.5  # numero-neutro: px de folga do arredondamento da derivacao


def laudo():
    camadas = [ap.camada(1, 'pixel', [0, 0, 400, 200]), ap.camada(LOGO, 'smart_embutido', CAIXAS_KV[LOGO])]
    camadas += [ap.camada(k, 'pixel', CAIXAS_KV[k]) for k in (CIRCULO, GARRAFA, COPO, LATA)]
    return ap.laudo(400, 200, camadas)


def briefing(edicoes):
    b = ap.briefing(funcoes=FUN, formatos=[ap.formato(i, w, h) for i, w, h in HORIZONTAIS])
    b['composicoes'] = [{'familia': 'horizontal-1', 'formatos': [i for i, _w, _h in HORIZONTAIS], 'versao': None,
                         'edicoes': list(edicoes), 'confirmada': True, 'confirmacao': dict(CONF)}]
    return b


def derivar(edicoes):
    b = briefing(edicoes)
    contratos.validar(b, mb.ESQUEMA)
    assert mb.conferir(laudo(), b) == []
    return nd.derivar_em_memoria(nd.contexto(laudo(), b), specs={})['formatos']


def junto_como_no_arquivo_de_edicao(d_ref, d, ids, tol=TOL):
    """Decisao 199: o arquivo que copia o arquivo de edicao leva o grupo inteiro na escala s do registro
    transferencia, com as mesmas posicoes relativas (o grupo nunca se separa nem muda de forma)."""
    s = next(r for r in d['registros'] if r['codigo'] == 'transferencia')['medidas']['s']
    r, c = alei.caixas(d_ref), alei.caixas(d)
    ur = [min(r[i][0] for i in ids), min(r[i][1] for i in ids)]
    uc = [min(c[i][0] for i in ids), min(c[i][1] for i in ids)]
    for i in ids:
        esperado = [uc[0] + (r[i][0] - ur[0]) * s, uc[1] + (r[i][1] - ur[1]) * s,
                    uc[0] + (r[i][2] - ur[0]) * s, uc[1] + (r[i][3] - ur[1]) * s]
        assert c[i] == pytest.approx(esperado, abs=tol), (d['formato']['id'], i, c[i], esperado)


# (revisao 1 da fase D): o circulo encosta na base do KV, entao o asset dele acaba ali (o compositor corta na borda do
# documento). O DA que o tira da base deixa esse corte a vista: o Vapt nunca o puxa de volta nem muda o tamanho
# dele (o grupo nao se separa, e o tamanho vale igual em todo membro), e pede ajuste com uma frase que diz o que houve
C = 'el%d' % CIRCULO


NOMES = {'fundo': 'fundo-sintetico', 'logo': 'logo-sintetico', 'circulo': 'circulo-sintetico',
         'garrafa': 'garrafa-sintetica', 'copo': 'copo-sintetico', 'lata': 'lata-sintetica'}


CORES = {'fundo': (236, 232, 222), 'logo': (20, 90, 160), 'circulo': (200, 90, 40), 'garrafa': (30, 150, 40),
         'copo': (240, 220, 30), 'lata': (150, 20, 160)}


def psd_packshot(destino):
    """PSD 400 x 200: fundo, marca no canto de cima a esquerda e o packshot a direita: o circulo de fundo, que sangra na
    base, e na frente dele a garrafa, o copo e a lata, cada um uma camada de cor lisa."""
    from PIL import Image, ImageDraw
    from psd_tools import PSDImage

    from apoio import render as rap
    p = PSDImage.new('RGB', (400, 200), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (400, 200), CORES['fundo'] + (255,)), name=NOMES['fundo'])
    c = CAIXAS_KV
    p.create_pixel_layer(Image.new('RGBA', (50, 35), CORES['logo'] + (255,)), name=NOMES['logo'],
                         top=c[LOGO][1], left=c[LOGO][0])
    disco = Image.new('RGBA', (130, 130), (0, 0, 0, 0))
    ImageDraw.Draw(disco).ellipse([0, 0, 129, 129], fill=CORES['circulo'] + (255,))
    p.create_pixel_layer(disco, name=NOMES['circulo'], top=c[CIRCULO][1], left=c[CIRCULO][0])
    for k, nome in ((GARRAFA, 'garrafa'), (COPO, 'copo'), (LATA, 'lata')):
        w, h = c[k][2] - c[k][0], c[k][3] - c[k][1]
        p.create_pixel_layer(Image.new('RGBA', (w, h), CORES[nome] + (255,)), name=NOMES[nome],
                             top=c[k][1], left=c[k][0])
    return rap.salvar_psd(p, destino)


def job_sangria(tmp_path_factory):
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('sangria')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, psd_packshot(base / 'origem' / 'kv.psd'), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids[NOMES['fundo']]: 'fundo', ids[NOMES['logo']]: 'logo_principal',
               ids[NOMES['circulo']]: 'grafismo', ids[NOMES['garrafa']]: 'sujeito', ids[NOMES['copo']]: 'sujeito',
               ids[NOMES['lata']]: 'sujeito'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao=ROT0) for i, w, h in HORIZONTAIS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    el = {k: 'el%d' % ids[NOMES[k]] for k in NOMES}
    grupo = [el['garrafa'], el['copo'], el['lata'], el['circulo']]
    return {'job': job, 'el': el, 'grupo': grupo}
