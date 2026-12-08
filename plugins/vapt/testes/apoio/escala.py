# -*- coding: utf-8 -*-
"""O KV com a assinatura e o job da escala."""
import json


from apoio import grupo as agru
from apoio import job as ajob
from apoio import material as amat
from vapt import contratos


NOMES = dict(amat.NOMES, assinatura='assinatura-sintetica')


CAIXA_ASSINATURA = [20, 150, 70, 180]


def psd_com_assinatura(destino, ps):
    """O PSD do packshot (test_tela_grupo) com a assinatura no canto de baixo a esquerda, uma camada de pixels."""
    from PIL import Image
    from psd_tools import PSDImage

    from apoio import render as rap
    amat.psd_packshot(destino, ps)
    p = PSDImage.open(destino)
    c = CAIXA_ASSINATURA
    p.create_pixel_layer(Image.new('RGBA', (c[2] - c[0], c[3] - c[1]), (40, 40, 120, 255)), name=NOMES['assinatura'],
                         top=c[1], left=c[0])
    return rap.salvar_psd(p, destino)


def job_escala(tmp_path_factory):
    from apoio import derivacao as ap
    from vapt.briefing import modelo as mb
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('escala')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, psd_com_assinatura(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids[NOMES['fundo']]: 'fundo', ids[NOMES['titulo']]: 'titulo', ids[NOMES['circulo']]: 'grafismo',
               ids[NOMES['garrafa']]: 'sujeito', ids[NOMES['copo']]: 'sujeito',
               ids[NOMES['assinatura']]: 'logo_principal'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h) for i, w, h in agru.HORIZONTAIS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'assinatura': 'el%d' % ids[NOMES['assinatura']],
            'grupo': ['el%d' % ids[NOMES[k]] for k in ('garrafa', 'copo', 'circulo')]}


def conteudo_escala(job_escala):
    from vapt.tela import estado as te
    return te.montar(job_escala['job'])


familia = agru.familia  # a mesma leitura do apoio do grupo


def digitar(pg, texto, enter=True):
    pg.fill('#ed-tamanho', texto)
    if enter:
        pg.press('#ed-tamanho', 'Enter')
    else:
        pg.evaluate('() => document.getElementById("ed-tamanho-aplicar").click()')
