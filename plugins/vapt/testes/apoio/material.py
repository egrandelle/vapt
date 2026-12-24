# -*- coding: utf-8 -*-
"""Material sintetico escrito a mao, sem biblioteca de PSD."""
import struct
import json
from apoio import fontes as fap
from apoio import render as rap


def psd_minimo(largura=1, altura=1, rgb=(200, 0, 0)):
    """Bytes de um PSD RGB de 8 bits sem camadas, escrito a mao (cabecalho de 26 bytes, secoes vazias,
    imagem crua). Serve para os testes do job, que nunca parseiam o arquivo."""
    cabecalho = b'8BPS' + struct.pack('>H', 1) + b'\x00' * 6 + struct.pack('>HIIHH', 3, altura, largura, 8, 3)
    secoes = struct.pack('>I', 0) * 3
    pixels = b''.join(bytes([c]) * (largura * altura) for c in rgb)
    return cabecalho + secoes + struct.pack('>H', 0) + pixels


NOME_FORM = '<form action=/api/aprovar>'


NOME_IMG = '<img src=x onerror="document.title=1">'


NOME_APOIO = 'texto <b>apoio</b>'


def psd_hostil(destino, ps):
    """PSD 320 x 160: fundo, grupo de titulo com nome de formulario (texto com nome de imagem e uma linha), logo,
    texto de apoio com nome de HTML e um quadrado solto. Os textos usam so os glifos da fonte de autoteste."""
    from PIL import Image
    from psd_tools import PSDImage
    p = PSDImage.new('RGB', (320, 160), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (320, 160), (240, 236, 220, 255)), name='fundo-sintetico')
    g = p.create_group(name=NOME_FORM)
    t1 = g.create_pixel_layer(Image.new('RGBA', (200, 30), (20, 20, 20, 255)), name=NOME_IMG, top=20, left=10)
    fap.virar_texto(t1, [('HOAX', 0, 28.0, 0)], [ps], fap.largura('HOAX', 28.0, avancos=AVANCOS), x=12.0, y=44.0)
    g.create_pixel_layer(Image.new('RGBA', (100, 4), (30, 30, 120, 255)), name='linha-sintetica', top=56, left=12)
    p.create_pixel_layer(Image.new('RGBA', (40, 40), (0, 120, 60, 255)), name='quadrado-sintetico', top=100, left=260)
    t2 = p.create_pixel_layer(Image.new('RGBA', (200, 30), (20, 20, 20, 255)), name=NOME_APOIO, top=110, left=10)
    fap.virar_texto(t2, [('VOX AH', 0, 20.0, 0)], [ps], fap.largura('VOX AH', 20.0, avancos=AVANCOS), x=20.0, y=130.0)
    p.create_pixel_layer(Image.new('RGBA', (20, 20), (220, 0, 0, 255)), name='solto-sintetico', top=70, left=200)
    return rap.salvar_psd(p, destino)


# avancos dos glifos da fonte de autoteste (vapt.render.autoteste.FILHO_FONTE): a caixa TySh confere com o Chromium
AVANCOS = {'H': 680, 'O': 760, 'A': 700, 'V': 700, 'X': 680, ' ': 500}


# Texto de duas linhas com entrelinha fixa diferente da automatica e matriz com escala 2: no 2048x720 do corpus a
# caixa de linha do CSS (o strut na fonte da pagina mais a meia entrelinha do trecho) passava da entrelinha do PSD e
# a segunda linha saia cortada na base do recorte do elemento.
CORPO_DUAS, ENTRELINHA_DUAS, ESCALA_DUAS, ORIGEM_DUAS = 25.0, 32.0, 2.0, (20.0, 60.0)  # numero-neutro: texto do teste


LINHAS_DUAS = ('HH', 'HHH')


# o H da fonte de autoteste: tinta de 60 a 620 no avanco de 680, de 0 a 700 na altura (unidades por em: 1000)
H_ESQ, H_DIR, H_AVANCO, H_ALTURA = 0.06, 0.62, 0.68, 0.7  # numero-neutro: glifo H da fonte de autoteste em em


FORMATOS_DUAS = [('mesma', 640, 320), ('perto', 400, 240), ('largo', 2048, 720)]


def tinta_duas_no_doc():
    """A tinta do texto pelas regras do render (texto/desenho.py): primeira linha de base na origem da matriz, a
    segunda uma entrelinha abaixo, tudo na escala da matriz."""
    c = CORPO_DUAS * ESCALA_DUAS
    x, y = ORIGEM_DUAS
    larga = max(len(t) for t in LINHAS_DUAS)
    return [x + H_ESQ * c, y - H_ALTURA * c, x + ((larga - 1) * H_AVANCO + H_DIR) * c,
            y + ENTRELINHA_DUAS * ESCALA_DUAS * (len(LINHAS_DUAS) - 1)]


def psd_duas_linhas(destino, ps, paragrafos=None, origem=ORIGEM_DUAS, tinta=None, trechos=None):
    """PSD 320 x 160: fundo, o texto de duas linhas (camada de pixels do tamanho da tinta dele) e um quadrado.
    paragrafos, origem e tinta (0.12.0): os paragrafos do texto ((comprimento, justificacao do psd-tools), o texto
    misto), a origem da matriz e a tinta no documento; sem eles, um paragrafo a esquerda em ORIGEM_DUAS. trechos:
    os trechos do texto no formato de apoio.fontes.engine (o quinto campo e o kerning manual), que juntos dao
    o texto de duas linhas; sem eles, um trecho so."""
    from PIL import Image
    from psd_tools import PSDImage
    p = PSDImage.new('RGB', (320, 160), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (320, 160), (240, 236, 220, 255)), name='fundo-sintetico')
    x0, y0, x1, y1 = (int(round(v)) for v in (tinta or tinta_duas_no_doc()))
    t = p.create_pixel_layer(Image.new('RGBA', (x1 - x0, y1 - y0), (20, 20, 20, 255)), name='duas-linhas',
                             top=y0, left=x0)
    texto = '\r'.join(LINHAS_DUAS)
    trechos = trechos or [(texto, 0, CORPO_DUAS, 0)]
    assert ''.join(tr[0] for tr in trechos) == texto
    ed = fap.EngineData.frombytes(fap.engine(trechos, [ps], paragrafos).replace(
        b'/AutoLeading true', b'/AutoLeading false\n/Leading ' + str(ENTRELINHA_DUAS).encode()))
    bounds = fap.Descriptor(name='', classID=b'bounds', items=[
        (b'Left', fap.Double(0.0)), (b'Top ', fap.Double(-20.0)), (b'Rght', fap.Double(60.0)),
        (b'Btom', fap.Double(40.0))])
    td = fap.DescriptorBlock(name='', classID=b'TxLr', items=[
        (b'Txt ', fap.String(value=texto + '\r')), (b'AntA', fap.Enumerated(typeID=b'Annt', enum=b'antiAliasSharp')),
        (b'bounds', bounds), (b'EngineData', fap.RawData(value=ed))])
    warp = fap.DescriptorBlock(name='', classID=b'warp', items=[
        (b'warpStyle', fap.Enumerated(typeID=b'warpStyle', enum=b'warpNone')), (b'warpValue', fap.Double(0.0)),
        (b'warpPerspective', fap.Double(0.0)), (b'warpPerspectiveOther', fap.Double(0.0)),
        (b'warpRotate', fap.Enumerated(typeID=b'Ornt', enum=b'Hrzn'))])
    tysh = fap.TypeToolObjectSetting(version=1, transform=(ESCALA_DUAS, 0.0, 0.0, ESCALA_DUAS) + tuple(origem),
                                     text_version=50, text_data=td, warp_version=1, warp=warp, left=0, top=0,
                                     right=t.width, bottom=t.height)
    t._record.tagged_blocks[fap.Tag.TYPE_TOOL_OBJECT_SETTING] = fap.TaggedBlock(
        key=fap.Tag.TYPE_TOOL_OBJECT_SETTING, data=tysh)
    p.create_pixel_layer(Image.new('RGBA', (40, 40), (0, 120, 60, 255)), name='quadrado-sintetico', top=100, left=260)
    return rap.salvar_psd(p, destino)


# o packshot sintetico: o circulo de fundo (grafismo), a garrafa e o copo (sujeito), no canto direito do KV 400 x 200
CIRCULO, GARRAFA, COPO = 40, 41, 42


CAIXAS_KV = {CIRCULO: [250, 50, 370, 170], GARRAFA: [275, 60, 305, 165], COPO: [315, 110, 345, 165]}


NOMES = {'fundo': 'fundo-sintetico', 'titulo': 'titulo-sintetico', 'circulo': 'circulo-sintetico',
         'garrafa': 'garrafa-sintetica', 'copo': 'copo-sintetico'}


def psd_packshot(destino, ps):
    """PSD 400 x 200: fundo, titulo de texto em cima a esquerda e o packshot no canto direito: o circulo de fundo e,
    na frente dele, a garrafa e o copo (cada um uma camada). O titulo usa so os glifos da fonte de autoteste."""
    from PIL import Image, ImageDraw
    from psd_tools import PSDImage

    from apoio import fontes as fap
    from apoio import render as rap
    p = PSDImage.new('RGB', (400, 200), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (400, 200), (236, 232, 222, 255)), name=NOMES['fundo'])
    t = p.create_pixel_layer(Image.new('RGBA', (200, 30), (20, 20, 20, 255)), name=NOMES['titulo'], top=20, left=10)
    fap.virar_texto(t, [('HOAX', 0, 28.0, 0)], [ps], fap.largura('HOAX', 28.0, avancos=AVANCOS), x=12.0, y=44.0)
    disco = Image.new('RGBA', (120, 120), (0, 0, 0, 0))
    ImageDraw.Draw(disco).ellipse([0, 0, 119, 119], fill=(200, 90, 40, 255))
    c = CAIXAS_KV
    p.create_pixel_layer(disco, name=NOMES['circulo'], top=c[CIRCULO][1], left=c[CIRCULO][0])
    p.create_pixel_layer(Image.new('RGBA', (30, 105), (30, 70, 40, 255)), name=NOMES['garrafa'],
                         top=c[GARRAFA][1], left=c[GARRAFA][0])
    p.create_pixel_layer(Image.new('RGBA', (30, 55), (60, 60, 90, 255)), name=NOMES['copo'],
                         top=c[COPO][1], left=c[COPO][0])
    return rap.salvar_psd(p, destino)


def browsers_falso(pasta, revisao='9001', versao='147.0.1.2'):
    arq = pasta / 'browsers.json'
    arq.write_text(json.dumps({'browsers': [{'name': 'chromium', 'revision': revisao, 'browserVersion': versao},
                                            {'name': 'chromium-headless-shell', 'revision': revisao,
                                             'browserVersion': versao}]}), encoding='utf-8')
    return arq
