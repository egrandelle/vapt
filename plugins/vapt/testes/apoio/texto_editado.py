# -*- coding: utf-8 -*-
"""O job de duas linhas com o texto editado pelo DA."""
import json


from apoio import confirmacao as aconf
from apoio import derivacao as ap
from apoio import job as ajob
from apoio import leitura as alei
from apoio import material as amat
from apoio.derivacao import ROT0
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.tela import estado as te


CONF = aconf.confirmacao_do_da()


def modelo(tmp_path_factory):
    """O job de duas linhas (a camada de pixels do tamanho da tinta do texto, a previa e o render no mesmo lugar)."""
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('texto-editado')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_duas_linhas(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids['duas-linhas']: 'titulo', ids['quadrado-sintetico']: 'logo_principal'}
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao=ROT0) for i, w, h in amat.FORMATOS_DUAS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'layer_id': ids['duas-linhas']}


def job(modelo, tmp_path):
    return ajob.copiar_job(modelo, tmp_path)


def editar(job, texto, fid='mesma', versao=None, edicoes=None):
    """Grava o briefing do DA com o texto editado na familia de fid (as outras confirmadas sem edicao) e deriva."""
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, fid)
    el = alei.titulo(conteudo, gid)
    comps = []
    for g, f in conteudo['familias'].items():
        ed = (edicoes if edicoes is not None else [{'elemento': el, 'acao': 'texto', 'texto': texto}]) if g == gid else []
        comps.append({'familia': g, 'formatos': f['formatos'], 'versao': versao if g == gid else None, 'edicoes': ed,
                      'confirmada': True, 'confirmacao': dict(CONF)})
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho'].update(origem='da', meio='terminal')
    b['composicoes'] = comps
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)
    return el


def deriv(job, fid):
    return contratos.ler(job / nd.PASTA / ('%s.json' % fid), nd.ESQUEMA)


def entrada_editada(contrato, layer_id):
    return next(e for e in contrato['entradas'] if e['tipo'] == 'texto' and e['layer_id'] == layer_id)


def com_quebra(job, modelo, texto, manter=(), inseridas=(), fid='mesma'):
    """Grava o briefing do DA com a quebra de linha da familia de fid (feita pelo DA) e, com texto, o texto editado
    nela; as outras familias confirmadas sem edicao. Deriva. Devolve (elemento, formatos da familia)."""
    conteudo = te.montar(job)
    gid = alei.familia_de(conteudo, fid)
    el = alei.titulo(conteudo, gid)
    comps = []
    for g, f in conteudo['familias'].items():
        ed = [{'elemento': el, 'acao': 'texto', 'texto': texto}] if g == gid and texto is not None else []
        comps.append({'familia': g, 'formatos': f['formatos'], 'versao': None, 'edicoes': ed, 'confirmada': True,
                      'confirmacao': dict(CONF)})
    membros = list(conteudo['familias'][gid]['formatos'])
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho'].update(origem='da', meio='terminal')
    b['composicoes'] = comps
    b['quebras_por_familia'] = [{'layer_id': modelo['layer_id'], 'familia': gid, 'formatos': membros,
                                 'quebras': ap.decisao(list(manter)), 'inseridas': list(inseridas), 'origem': 'da',
                                 'aprovada': True}]
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    nd.derivar(job)
    return el, membros


# o texto editado em duas linhas longas (o "ampliou e modernizou / 3 hospitais em MG" do relato)
LONGO = 'HAX O HOAXAV\nH HOXAV OX VA'


def camada(just='LEFT', paragrafo=False, matriz=(2.0, 0.0, 0.0, 2.0, 100.0, 50.0)):
    t = {'conteudo': 'AB\rCD', 'matriz': list(matriz), 'tipo_caixa': 'paragrafo' if paragrafo else 'ponto',
         'box_bounds': [10.0, 0.0, 110.0, 50.0] if paragrafo else None,
         'runs': [{'inicio': 0, 'fim': 5, 'texto': 'AB\rCD', 'tem_tinta': True, 'fonte_ps': 'X',
                   'corpo_espaco_texto': 10.0, 'autoleading': True, 'kerning': 3}],
         'paragrafos': [{'inicio': 0, 'fim': 6, 'justificacao': just, 'auto_leading_fator': 1.2}]}
    return {'identidade': {'layer_id': 7}, 'tipo': 'texto', 'texto': t}
