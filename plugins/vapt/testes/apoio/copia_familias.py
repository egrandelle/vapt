# -*- coding: utf-8 -*-
"""A copia do layout entre familias: jobs, edicoes e a pagina."""
import json

import pytest

from apoio import derivacao as ap
from apoio import diagonal as adia
from apoio import galeria as agal
from apoio import leitura as alei
from apoio import pagina as apag
from apoio import servidor as asrv
from sinteticos import kv_a_b as KA
from sinteticos import kv_diagonal as KD
from vapt import plataforma
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts


FORMATOS_A = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920)]


# as caixas dos elementos no palco, em px do formato: o rotulo de cada elemento menos o canto do mundo (a sangria).
# O estilo guarda 6 algarismos da posicao no mundo: com a forma enorme que sangra (o azul da diagonal), o mundo comeca
# longe do formato e a posicao lida perde as casas; a conferencia leva isso em conta (_confere_palco)
JS_CAIXAS = '''() => {
  const f = document.querySelector("#palco .quadro-fundo");
  const x0 = -parseFloat(f.style.left), y0 = -parseFloat(f.style.top);
  return {mundo: [x0, y0], caixas: Object.fromEntries(Array.from(
    document.querySelectorAll("#palco .rotulo[data-elemento]")).map(r => {
      const x = parseFloat(r.style.left) + x0, y = parseFloat(r.style.top) + y0;
      return [r.dataset.elemento, [x, y, x + parseFloat(r.style.width), y + parseFloat(r.style.height)]]; }))}; }'''


JS_VISTA = '''() => ({
  cabecalho: document.getElementById("cabecalho-familia").innerText,
  selo: document.getElementById("selo-palco").textContent,
  resumo: document.getElementById("resumo-edicao").textContent,
  mensagem: document.getElementById("ed-mensagem").textContent,
  nota: document.getElementById("nota-galeria").textContent,
  salvar: [document.getElementById("salvar-seguir").textContent, document.getElementById("salvar-seguir").disabled]})'''


# a familia redesenhada com a previa nova: o resumo (so a previa da familia o monta) diz ou nao a copia
JS_COM_A_COPIA = '''() => document.documentElement.dataset.previa === "pronta" &&
  document.getElementById("palco").dataset.pronto === "1" &&
  document.getElementById("resumo-edicao").textContent.indexOf("Layout copiado do") >= 0 ? "1" : ""'''


def job_deitado(base):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    antes = KA.FORMATOS
    KA.FORMATOS = FORMATOS_A
    try:
        j = KA.criar_job(base, 'a')
    finally:
        KA.FORMATOS = antes
    j['conteudo'] = te.montar(j['job'])
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    j['gid'] = {fid: alei.familia_de(j['conteudo'], fid) for fid, _w, _h in FORMATOS_A}
    return j


def rascunho(job):
    arq = job / tr.ARQUIVO
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else {}


def familia(job, gid):
    return (rascunho(job).get('familias') or {}).get(gid) or {}


def abrir_copiar(pg):
    """Abre a lista "Copiar layout de outra familia" e clica na unica origem; espera a janela do servidor."""
    pg.evaluate('() => document.querySelector("#cabecalho-familia .copiar-layout").open = true')
    pg.evaluate('() => document.querySelector(\'#cabecalho-familia .copiar-layout [data-ato="familia_copiar"]\')'
                '.click()')
    apag.esperar(pg, '() => document.getElementById("confirmacao").open ? "1" : ""')
    return pg.evaluate('''() => ({titulo: document.getElementById("confirmacao-titulo").textContent,
        texto: document.getElementById("confirmacao-texto").textContent,
        sim: document.querySelector("#confirmacao [data-resposta=sim]").textContent})''')


def responder(pg, resposta):
    pg.evaluate('r => document.querySelector("#confirmacao [data-resposta=" + r + "]").click()', resposta)
    apag.esperar(pg, '() => ["feito", "cancelado", "erro"].indexOf(document.documentElement.dataset.estadoAto) >= 0 '
                    '? "1" : ""')
    assert pg.evaluate('() => document.documentElement.dataset.estadoAto') != 'erro'


def desfazer(pg):
    pg.evaluate('() => document.getElementById("ed-desfazer").click()')
    apag.esperar_salvo(pg)


def caixas_paradas(p):
    """As caixas do palco depois que a familia foi redesenhada de vez: depois do ato, o passo 3 e montado de novo e a
    familia abre mais de uma vez; vale o palco que fica igual em duas leituras seguidas, com a previa pronta e nenhum
    pedido da pagina sem resposta entre elas. p e a apoio.pagina.Pagina, que conta os pedidos."""
    antes = None
    for _ in range(40):  # numero-neutro: tentativas, teto do teste
        apag.esperar(p.pg, JS_COM_A_COPIA)
        p.rede_ociosa()
        agora = p.pg.evaluate(JS_CAIXAS)
        if agora == antes:
            return agora
        antes = agora
    raise AssertionError('o palco nao parou: %r' % antes)


def salvar_sem_copia(j, f_o):
    """O briefing salvo antes da copia, pelas rotas da tela (como test_copia_entre_familias_editor, sem a copia): o
    rascunho com a origem (1080x1920) editada, todas as familias confirmadas e "Salvar e seguir"."""
    conteudo = j['conteudo']
    s = ts.ServidorTela(conteudo, pasta=j['job'], modo_teste=True,
                        atos=ta.atos_do_job(j['job'], conteudo=conteudo)).iniciar()
    try:
        biscoito = asrv.entrar(s)
        familias = {gid: familia_dada(adia.versao_limpa(conteudo, gid)) for gid in conteudo['familias']}
        familias[j['gid']['f1080x1920']] = f_o
        corpo = dict({'job_id': s.job_id, 'laudo_sha256': s.laudo_sha256, 'familias': familias},
                     **adia.passo_2_diagonal(j['funcoes']))
        assert asrv.escrever(s, '/api/rascunho', corpo, cookie=biscoito)[0] == 200
        dados = rascunho(j['job'])
        for gid, f in dados['familias'].items():
            adia.ato(s, biscoito, 'familia', {'familia': gid, 'versao': f['versao'], 'edicoes': f['edicoes'],
                                              'quebras': f.get('quebras') or []})
        dados = rascunho(j['job'])
        vista = {k: dados[k] for k in ('job_id', 'laudo_sha256', 'familias', 'funcoes', 'cobertas', 'design',
                                       'design_camadas') if k in dados}
        adia.ato(s, biscoito, 'salvar', {'rascunho': vista})
    finally:
        s.parar()


PLAT = plataforma.obter()


FORMATOS = [('f1080x1920', 1080, 1920), ('f1080x1350', 1080, 1350), ('f300x600', 300, 600),
            ('f1920x1080', 1920, 1080)]


def criar(base):
    if PLAT.nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    j = KD.criar_job(base, FORMATOS)
    j['conteudo'] = te.montar(j['job'])
    j['el'] = {papel: 'el%d' % lid for papel, lid in j['ids'].items()}
    j['editor'] = j['conteudo']['editar'].__self__
    j['gid'] = {fid: alei.familia_de(j['conteudo'], fid) for fid, _w, _h in FORMATOS}
    return j


def edicoes_o(el):
    return [{'elemento': el['assinatura'], 'acao': 'mover', 'dx': -0.02, 'dy': -0.01},
            {'elemento': el['titulo'], 'acao': 'escalar', 'fator': 0.9, 'fx': 0, 'fy': 0},
            {'elemento': el['texto'], 'acao': 'texto', 'texto': 'VOX AH\nHOAX VA AH'},
            {'elemento': el['titulo'], 'acao': 'alinhar_texto', 'alinhamento': 'centro'},
            {'elemento': el['verde'], 'acao': 'apagar'}]


def quebras_o(j):
    # o titulo 'HOAX\rVA' numa linha so (a quebra de linha da familia do DA)
    return [{'elemento': j['el']['titulo'], 'layer_id': j['ids']['titulo'], 'manter': [], 'inseridas': [],
             'origem': 'da', 'aprovada': True}]


def familia_dada(versao=None, edicoes=(), quebras=()):
    return {'versao': versao, 'confirmada': False, 'edicoes': list(edicoes), 'quebras': list(quebras)}


KW = {'specs': {}, 'arquivo_specs': None, 'params': None}


def kv(laudo_funcoes, formatos):
    laudo, funcoes, ancoras, _fmts = laudo_funcoes
    b = ap.briefing(funcoes=funcoes, regras=agal.REGRAS, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return {'ctx': ctx, 'kv': r['kv'], 'derivados': r['formatos'], 'formatos': {f['id']: f for f in b['formatos']},
            'laudo': laudo}


def lays(j, gid, fids, edicoes, versao=None, fundo_da_versao=None):
    fs = [j['formatos'][f] for f in fids]
    gal, _m, _s = proposta.galeria_dos_devolvidos(j['ctx'], j['kv'], j['derivados'], fs, **KW)
    versoes = {fid: {v['id']: v for _n, v in pares} for fid, pares in gal.items()}
    ref = proposta.arquivo_de_edicao(fs)
    if fundo_da_versao is not None and versoes.get(ref):
        # a primeira versao com (ou sem) a figura de fundo (n 202)
        cf = mg.contexto_do_formato(j['ctx'], proposta.mestre_do_membro(j['ctx'], j['kv'], j['formatos'][ref],
                                                                        j['derivados'][ref]), j['formatos'][ref],
                                    **KW)
        versao = next(v for v in versoes[ref] if bool(mg.fundo_da_versao(cf, v)) == fundo_da_versao)
    return proposta.layout_da_familia(j['ctx'], j['kv'], {'familia': gid, 'formatos': fids, 'versao': versao,
                                                          'edicoes': edicoes},
                                      derivados=j['derivados'], versoes=versoes, **KW), versao


def copiar(j, de, para, edicoes, versao_o=None, versao_d=None, fundo_o=None, fundo_d=None):
    """(lay_o, lay_t, edicoes da copia, lay_d): a origem com as edicoes, a copia, e o destino com elas."""
    lays_o, _v = lays(j, 'o', [de], edicoes, versao_o, fundo_o)
    lay_o = lays_o[de]
    lay_t = proposta.copia_entre_familias(j['ctx'], j['kv'], lay_o, j['formatos'][para], **KW)
    eds = proposta.edicoes_da_copia(lay_t, lay_o, j['kv'])
    lays_d, vd = lays(j, 'd', [para], eds, versao_d, fundo_d)
    return lay_o, lay_t, eds, lays_d[para]


VERTICAIS = [('v1080x1350', 1080, 1350), ('v1080x1920', 1080, 1920), ('v2160x3840', 2160, 3840)]


EDICOES_O = [{'elemento': 'el2', 'acao': 'mover', 'dx': 0.03, 'dy': 0.01},
             {'elemento': 'el9', 'acao': 'escalar', 'fator': 0.9},
             {'elemento': 'el3', 'acao': 'texto', 'texto': 'HOAX\nVOX'},
             {'elemento': 'el8', 'acao': 'apagar'}]
