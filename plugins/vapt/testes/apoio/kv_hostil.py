# -*- coding: utf-8 -*-
"""O job do KV hostil com o briefing de teste e as escolhas que o DA deixa no rascunho."""
import json


from apoio import derivacao as ap
from apoio import job as ajob
from apoio import leitura as alei
from apoio import material as amat
from apoio import servidor as asrv
from vapt import arquivos
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd


VERTICAIS = [('v1', 160, 320), ('v2', 166, 320), ('v3', 172, 320)]


# decisao 199 (etapa E4): o arquivo de edicao da familia vertical, o de maior area; o v1 e o v2 copiam o layout dele
REF_VERTICAL = 'v3'


FORMATOS = [('mesma', 640, 320)] + VERTICAIS + [('quadrado', 320, 320)]


USADAS = {'fundo': ('cover', 'centro', 'meio'), 'titulo': ('raiz_area', 'esquerda', 'topo'),
          'logo_principal': ('raiz_area', 'direita', 'base'), 'texto_de_apoio': ('raiz_area', 'esquerda', 'meio')}


def modelo(tmp_path_factory):
    """O job sintetico com o briefing de teste importado e os ids das camadas."""
    from vapt.job import nucleo
    from vapt.render import autoteste
    base = tmp_path_factory.mktemp('salvar')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'autoteste.ttf', autoteste.gerar_fonte())
    job = base / 'job'
    nucleo.criar(job, amat.psd_hostil(base / 'origem' / 'kv.psd', autoteste.NOME_PS), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids[amat.NOME_FORM]: 'titulo',
               ids['quadrado-sintetico']: 'logo_principal',
               ids[amat.NOME_APOIO]: 'texto_de_apoio', ids['solto-sintetico']: 'fora_da_peca'}
    # o giro de cada formato ja decidido no briefing de teste (decisoes-v1.md, 139; sem ele, nada e salvo)
    b = ap.briefing(funcoes=funcoes, formatos=[ap.formato(i, w, h, rotacao={'graus': 0, 'sentido': None})
                                               for i, w, h in FORMATOS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    return {'job': job, 'funcoes': funcoes}


def job(modelo, tmp_path):
    return ajob.copiar_job(modelo, tmp_path)


def passo_2_do_da(funcoes):
    """O passo 2 e o Design system como o DA os deixa no rascunho: a funcao de cada camada e a regra e a ancora de cada
    funcao usada."""
    return {'funcoes': {str(k): {'funcao': v, 'observacao': None} for k, v in funcoes.items()},
            'design': {f: {'regra': r, 'x': x, 'y': y} for f, (r, x, y) in USADAS.items()}}


def logo(conteudo, gid):
    base = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    return next(e['id'] for e in base['membros'][0]['palco']['elementos'] if e['funcao'] == 'logo_principal')


def escolhas_do_da(conteudo):
    """A versao e as edicoes de cada familia: na vertical, a segunda versao, o titulo descido e o logo apagado."""
    gv = alei.familia_de(conteudo, 'v1')
    versoes = conteudo['familias'][gv]['versoes']
    escolhas = {}
    for gid, f in conteudo['familias'].items():
        escolhas[gid] = {'versao': f['versoes'][0] if f['versoes'] else None, 'confirmada': False, 'edicoes': []}
    escolhas[gv] = {'versao': versoes[-1], 'confirmada': False,
                    'edicoes': [{'elemento': alei.titulo(conteudo, gv), 'acao': 'mover', 'dx': 0.0, 'dy': 0.04},
                                {'elemento': logo(conteudo, gv), 'acao': 'apagar'}]}
    return escolhas


def preparar_rascunho(job, modelo, s, biscoito, conteudo, confirmar=True, passo_2=True):
    escolhas = escolhas_do_da(conteudo)
    assert asrv.gravar_rascunho(s, biscoito, escolhas, passo_2_do_da(modelo['funcoes']) if passo_2 else {}) == 200
    if confirmar:
        for gid, f in escolhas.items():
            assert asrv.ato(s, biscoito, 'familia',
                            {'familia': gid, 'versao': f['versao'], 'edicoes': f['edicoes']})[1] == 200, gid
    return escolhas


def deriv(job, fid):
    return contratos.ler(job / 'derivacao' / ('%s.json' % fid), 'derivacao/1')


def apoio(modelo):
    """(elemento, layer_id) do texto de apoio ('VOX AH': o espaco na posicao 3)."""
    lid = next(k for k, v in modelo['funcoes'].items() if v == 'texto_de_apoio')
    return 'el%d' % lid, lid


def shas_da_derivacao(job):
    return {fid: arquivos.sha256_arquivo(job / nd.PASTA / ('%s.json' % fid)) for fid, _w, _h in FORMATOS}
