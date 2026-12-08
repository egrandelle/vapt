# -*- coding: utf-8 -*-
"""O job do KV do relato (sinteticos.kv_relato) e o texto editado nele."""
import json
import shutil


from apoio import confirmacao as aconf
from apoio import derivacao as ap
from apoio import fontes as fap
from apoio import job as ajob
from apoio import material as amat
from apoio import pagina as apag
from apoio import render as rap
from apoio import servidor as asrv
from apoio.derivacao import ROT0
from apoio.leitura import titulo
from apoio.texto_editado import deriv  # noqa: F401 - os testes leem arel.deriv
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te


CONF = aconf.confirmacao_do_da(em='2026-11-17T10:00:00')


FORMATOS = [('f1080x1920', 1080, 1920), ('f1080x1080', 1080, 1080), ('f300x600', 300, 600), ('f970x250', 970, 250)]


LINHAS_KV = ('HAX O', 'HOAXAV', 'H HOXAV', 'OX VA')


CORPO = 60.0


# o texto editado em sete linhas do DA: no 970x250 a tinta passa da base do formato
ALTO = 'HAX O\nHOAXAV\nH HOXAV\nOX VA\nHOX\nVA\nOX'


def psd(destino, ps):
    from PIL import Image
    from psd_tools import PSDImage
    p = PSDImage.new('RGB', (540, 960), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (540, 960), (0, 140, 70, 255)), name='fundo-sintetico')
    larga = max(fap.largura(t, CORPO, avancos=amat.AVANCOS) for t in LINHAS_KV)
    alto = int(1.2 * CORPO * len(LINHAS_KV))
    topo, esq = 89, 30
    t = p.create_pixel_layer(Image.new('RGBA', (int(larga) + 2, alto), (20, 20, 20, 255)), name='titulo-sintetico',
                             top=topo, left=esq)
    fap.virar_texto(t, [('\r'.join(LINHAS_KV), 0, CORPO, 0)], [ps], larga, x=float(esq), y=float(topo + CORPO * 0.7))
    p.create_pixel_layer(Image.new('RGBA', (140, 80), (255, 255, 255, 255)), name='logo-sintetico', top=850, left=380)
    return rap.salvar_psd(p, destino)


def relato(tmp_path_factory):
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('relato-094')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, psd(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids['titulo-sintetico']: 'titulo',
               ids['logo-sintetico']: 'logo_principal'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao=ROT0) for i, w, h in FORMATOS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'layer_id': ids['titulo-sintetico']}


def copia(m, tmp_path):
    destino = tmp_path / 'job'
    shutil.copytree(m['job'], destino)
    return destino


def gravar(job, texto, dy=0.0):
    """O briefing do DA com o texto editado em toda familia, confirmado, e a derivacao. dy: o titulo movido na
    vertical, em fracao do formato."""
    conteudo = te.montar(job)
    comps = []
    for g, f in conteudo['familias'].items():
        el = titulo(conteudo, g)
        ed = [{'elemento': el, 'acao': 'texto', 'texto': texto}] if texto is not None else []
        if dy:
            ed.append({'elemento': el, 'acao': 'mover', 'dx': 0.0, 'dy': dy})
        comps.append({'familia': g, 'formatos': f['formatos'], 'versao': None, 'edicoes': ed,
                      'confirmada': True, 'confirmacao': dict(CONF)})
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho'].update(origem='da', meio='terminal')
    b['composicoes'] = comps
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)
    return conteudo


def editado(d, layer_id):
    return next(e for e in d['elementos'] if layer_id in e['layer_ids'])


def na_tela_do_relato(relato, tmp_path, corpo, formato='f1080x1080', janela=(1600, 900)):  # numero-neutro: px
    """Abre a familia do formato (o 1080x1080) do job do relato no Chromium e chama corpo(pg, job, gid, titulo, logo)."""
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import servidor as ts
    job = copia(relato, tmp_path)
    conteudo = te.montar(job)
    gid = next(g for g, f in conteudo['familias'].items() if formato in f['formatos'])
    base = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    elementos = base['membros'][0]['palco']['elementos']
    titulo = next(e['id'] for e in elementos if e['funcao'] == 'titulo')
    logo = next(e['id'] for e in elementos if e['funcao'] == 'logo_principal')
    navegador.apontar_playwright()
    with ts.ServidorTela(conteudo, pasta=job, modo_teste=True,
                         atos=ta.atos_do_job(job, conteudo=conteudo)) as srv, sync_playwright() as pw:
        # 0.10.0 (decisao 199): o DA edita so o arquivo de edicao; o formato do relato passa a ser o da familia
        asrv.trocar_para(srv, job, conteudo, gid, formato)
        nav, pg = apag.pagina_da_tela(pw, srv, *janela)
        try:
            apag.abrir(pg, conteudo['estado'], formato)
            apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
            corpo(pg, job, gid, titulo, logo)
        finally:
            nav.close()
        contagem = dict(srv.contagem)
    assert contagem['proibido'] == 0 and contagem['csrf_recusado'] == 0 and contagem['dado_recusado'] == 0


JS_CAIXA_EDITADA = '() => document.querySelector("#palco .texto.editado").dataset.caixaTinta'


def aplicar_no_editor(pg, ted, titulo, texto):
    ted.focar(pg, titulo)
    pg.keyboard.press('Enter')
    pg.evaluate('() => document.getElementById("ed-texto").click()')
    pg.fill('#ed-campo-texto', texto)
    pg.evaluate('() => document.getElementById("ed-texto-aplicar").click()')
    apag.esperar(pg, '() => document.getElementById("editor-texto").hidden ? "1" : ""')
    ted.esperar_salvo(pg)
    apag.esperar(pg, '() => document.documentElement.dataset.previa === "pronta" ? "1" : ""')
    apag.esperar(pg, '() => { const t = document.querySelector("#palco .texto.editado"); '
                    'return t && t.dataset.caixaTinta ? "1" : ""; }')
