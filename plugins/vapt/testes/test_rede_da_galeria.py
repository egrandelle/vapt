# -*- coding: utf-8 -*-
"""Rede da galeria: a galeria de versoes gravada campo a campo, pela API publica, em KVs com e sem figura.

A guarda de GALERIA_VERSAO (test_confirmacao_da_galeria) tira um sha unico de KVs sem figura: ela nao diz o que mudou
e nao passa pela figura numa banda, pela versao de fundo, pela faixa de borda nem pelo grafismo tirado. Esta rede cobre
isso em quatro camadas, e a falha diz o KV, o formato (ou a familia, ou o caso), a versao, o campo, o gravado e o
medido:
  A. a galeria de cada KV em cada formato (galeria.variantes): os ids na ordem e um sha de cada campo de cada versao;
  B. cada versao da galeria do primeiro formato de uma familia refeita por variante_para_grupo nos membros, com o tipo
     do erro como valor, e a galeria da familia (proposta.galeria_da_familia);
  C. a galeria com limite 1, 2 e 3 (o padrao e a camada A), em todos os KVs;
  D. o que test_layout_caracterizacao nao cobre: o layout da familia na versao com a figura de fundo (com a figura
     esticada e sem ela esticada) e na versao sem a figura de fundo (proposta.layout_da_familia); a copia entre familias
     com a figura de fundo nos dois lados (copia_entre_familias e edicoes_da_copia); a derivacao da familia confirmada
     nessas versoes; e a galeria e a derivacao com a quebra de linha da familia, com e sem medida.
Ficam fora, com o teste que os cobre:
  - tres passos da pilha da galeria, que nenhum KV daqui muda, nem com os limites da galeria trocados; o teste de
    test_galeria_versao_a_mais que passa por cada um:
    - a de fundo gemea que sai para a com banda em _finais
      (test_versao_de_fundo_de_nota_melhor_sai_para_a_gemea_com_banda);
    - a volta da versao de fundo, _com_a_de_fundo_de_volta
      (test_versao_de_fundo_volta_quando_o_teto_tira_a_gemea_com_banda);
    - a regular com falha que sai em _galeria_com quando a versao a mais completa o minimo
      (test_versao_a_mais_tira_a_regular_com_falha_que_so_completava_o_minimo);
  - a escala da copia (proposta.escala_da_copia): so a tela a usa; test_copia_entre_familias e test_copia_escala;
  - a medida da quebra pelo Chromium: a rede injeta a medida no formato que medida_quebras devolve, com os numeros
    sinteticos de test_quebras_da_familia_derivacao, e nao ve a pagina de medicao. Se a chave ou a forma da medida
    mudar, MEDIDAS_QUEBRA muda junto, com a decisao que a muda.

O sha e o de apoio.foto (o repr com o tipo de cada numero), cortado em CASAS_DO_SHA. Tudo sintetico, em memoria. Os
KVs sao os de apoio.galeria e apoio.galeria_densa, os copiados aqui de test_galeria_versao_a_mais e o do grafismo
tirado, feito aqui: mudar um KV de apoio pede regravar a rede.

A rede fica em sinteticos/rede-da-galeria.json, com o numero da decisao do Duda que a gravou. So se regrava com o
numero de uma decisao nova, citado no commit que a troca:
  python test_rede_da_galeria.py --gravar <numero da decisao>
"""
import json
import os
import re
import sys
import time
from pathlib import Path

import pytest

from apoio import confirmacao as aconf
from apoio import copia_familias as acop
from apoio import derivacao as ap
from apoio import galeria as agal
from apoio import galeria_densa as agd
from apoio import quebras as aque
from apoio.foto import ou_erro, sha
from vapt import rastro
from vapt.derivacao import galeria as mg
from vapt.derivacao import impressao
from vapt.derivacao import nucleo as nd
from vapt.derivacao import proposta
from vapt.derivacao import quebras as mq

ARQUIVO = Path(__file__).resolve().parent / 'sinteticos' / 'rede-da-galeria.json'
CASAS_DO_SHA = 12  # numero-neutro: algarismos hexadecimais de cada sha da rede
TETO_S = 600.0  # segundos: a medida inteira da rede, que leva de 150 a 300 s
KW = {'specs': {}, 'arquivo_specs': None, 'params': None}
EM = '2026-12-22T10:00:00-03:00'

# os campos de cada versao, nesta ordem na rede; 'chaves' e o conjunto de campos, para um campo fora de CAMPOS aparecer
CAMPOS = ('chaves', 'ordem', 'descricao', 'elementos', 'avisos', 'falhas_obrigatorias', 'estrutura', 'a_mais',
          'situacao', 'escala_do_conteudo', 'nota', 'tirados')
CAMPOS_DO_GRUPO = ('variante', 'estrutura', 'membros_sem_falha', 'pior_escala_relativa', 'candidatas')
# da derivacao em memoria saem os campos que mudam com a versao do plugin e a hora
CARIMBO_DA_DERIVACAO = ('motor_versao', 'impressao_formato', 'gerado_em')

# em pe, quadrados e deitados; tres familias sao pares de proporcao proxima, e a mista junta o quadrado e a faixa,
# onde a versao da figura a direita nao tem estrutura que sirva aos dois (o ValueError)
FORMATOS = [('v1080x1920', 1080, 1920), ('m300x600', 300, 600), ('s160x600', 160, 600), ('q1080', 1080, 1080),
            ('r300x250', 300, 250), ('h1280x720', 1280, 720), ('d1200x628', 1200, 628), ('w970x250', 970, 250),
            ('b728x90', 728, 90)]
FAMILIAS = {'em_pe': ('v1080x1920', 'm300x600'), 'quadrada': ('q1080', 'r300x250'),
            'deitada': ('h1280x720', 'd1200x628'), 'mista': ('r300x250', 'w970x250')}
LIMITES = (1, 2, 3)

# copiados de test_galeria_versao_a_mais e fixos aqui: o KV deitado com a chamada colada a base e o destaque ao lado
# dela (CAMADAS_BASE, so como base dos seguintes), com a foto na banda da direita (figura_a_direita) e com o legal fino
# de ponta a ponta na base (legal_na_base); o KV deitado com a arte que sangra em tres lados a direita (a imagem livre)
# e o recuo do texto (recuo); e o KV deitado com a faixa de borda da base, fina e larga, logo abaixo da chamada
# (faixa_de_borda)
CAMADAS_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                (4, 'texto', [120, 700, 300, 800], 100), (5, 'texto', [320, 720, 600, 780], 40),
                (6, 'texto', [120, 900, 560, 1030], 60), (7, 'pixel', [1500, 80, 1800, 200], None)]
FUNCOES_BASE = {1: 'fundo', 3: 'titulo', 4: 'destaque_numerico', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal'}
SUJEITO_DIR = (2, 'pixel', [1250, 250, 1900, 1080], None)
LEGAL_NA_BASE = (8, 'texto', [120, 1046, 1800, 1066], 14)
CAMADAS_RECUO = [(1, 'pixel', [0, 0, 1920, 1080], None), (2, 'pixel', [1200, 0, 1920, 1080], None),
                 (7, 'pixel', [180, 60, 420, 150], None), (3, 'texto', [180, 200, 1050, 460], 120),
                 (5, 'texto', [180, 520, 800, 600], 40), (6, 'texto', [120, 860, 520, 960], 60)]
FUNCOES_RECUO = {1: 'fundo', 2: 'imagem', 3: 'titulo', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal'}
CAMADAS_FAIXA_NA_BASE = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                         (4, 'texto', [120, 760, 300, 860], 100), (5, 'texto', [320, 780, 600, 840], 40),
                         (6, 'texto', [120, 905, 560, 1016], 60), (7, 'pixel', [1500, 80, 1800, 200], None),
                         (9, 'texto', [120, 1032, 1800, 1062], 24)]
REGRAS = dict(agal.REGRAS, destaque_numerico='altura')
ANCORAS = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'), 'destaque_numerico': ('esquerda', 'meio'),
           'texto_de_apoio': ('esquerda', 'meio'), 'cta': ('esquerda', 'base'), 'logo_principal': ('direita', 'topo')}
# o grafismo que sangra a esquerda e na base e fica, em mais da metade da area, sob a caixa do conteudo: a galeria o
# tira de todas as versoes ('sob_o_conteudo')
GRAFISMO_SOB_O_CONTEUDO = (10, 'pixel', [0, 650, 400, 1080], None)

# camada D: as edicoes no KV de apoio.galeria.kv_a (el2 a foto, el5 e el7 grafismos, el3 o titulo, el9 o logo): a foto
# e um grafismo esticados, o titulo movido e com outro texto, o logo escalado e um grafismo apagado; e os formatos em pe
# onde a foto do KV deitado fica de fundo
EDICOES_D = [{'elemento': 'el2', 'acao': 'esticar', 'fator_x': 1.2, 'fator_y': 1.0, 'fx': 0.5, 'fy': 1.0},
             {'elemento': 'el5', 'acao': 'esticar', 'fator_x': 1.3, 'fator_y': 1.0, 'fx': 0, 'fy': 0.5},
             {'elemento': 'el3', 'acao': 'mover', 'dx': 0.02, 'dy': 0.01},
             {'elemento': 'el3', 'acao': 'texto', 'texto': 'HOAX\nVOX'},
             {'elemento': 'el9', 'acao': 'escalar', 'fator': 0.9},
             {'elemento': 'el7', 'acao': 'apagar'}]
EDICOES_D_SEM_ESTICAR = [e for e in EDICOES_D if e['acao'] != 'esticar']
# (caso, a versao com a figura de fundo?, edicoes)
CASOS_D = (('com_fundo', True, EDICOES_D), ('sem_fundo', False, EDICOES_D),
           ('com_fundo_sem_esticar', True, EDICOES_D_SEM_ESTICAR))
EM_PE_D = [('v1080x1920', 1080, 1920), ('m300x600', 300, 600), ('v1080x1350', 1080, 1350)]
# a quebra: o KV de apoio.quebras e a medida injetada de test_quebras_da_familia_derivacao, com a familia em pe num
# formato que volta a galeria (a troca forte de orientacao)
FORMATOS_QUEBRA = [('v1', 1080, 1920), ('v2', 1000, 1920), ('largo', 760, 240)]


def _medida(largura):
    return {'largura_texto_mestre': 240.0, 'largura_texto': largura, 'linhas': 1}


MEDIDAS_QUEBRA = {mq.chave(10, []): _medida(300.0), mq.chave(10, [0], [3]): _medida(120.0)}


# ------------------------------------------------------------------ os KVs
def _laudo(largura, altura, camadas):
    return ap.laudo(largura, altura, [ap.camada(lid, tipo, c, corpo=corpo) for lid, tipo, c, corpo in camadas])


def _kvs():
    """{nome: (laudo, funcoes, regras, ancoras)}."""
    saida = {}
    for nome, gerar in (('kv_a', agal.kv_a), ('kv_b', agal.kv_b)):
        laudo, funcoes, ancoras, _fmts = gerar()
        saida[nome] = (laudo, funcoes, agal.REGRAS, ancoras)
    laudo, funcoes = agal.kv_horizontal()
    saida['horizontal'] = (laudo, funcoes, None, None)
    saida['figura_a_direita'] = (_laudo(1920, 1080, CAMADAS_BASE[:1] + [SUJEITO_DIR] + CAMADAS_BASE[1:]),
                                 {**FUNCOES_BASE, 2: 'sujeito'}, REGRAS,
                                 dict(ANCORAS, sujeito=('direita', 'base')))
    saida['legal_na_base'] = (_laudo(1920, 1080, CAMADAS_BASE + [LEGAL_NA_BASE]),
                              {**FUNCOES_BASE, 8: 'texto_legal'}, dict(REGRAS, texto_legal='altura'),
                              dict(ANCORAS, texto_legal=('esquerda', 'base')))
    saida['recuo'] = (_laudo(1920, 1080, CAMADAS_RECUO), FUNCOES_RECUO, dict(REGRAS, imagem='contain'),
                      dict(ANCORAS, imagem=('direita', 'meio')))
    saida['faixa_de_borda'] = (_laudo(1920, 1080, CAMADAS_FAIXA_NA_BASE), {**FUNCOES_BASE, 9: 'texto_de_apoio'},
                               REGRAS, ANCORAS)
    saida['grafismo_tirado'] = (_laudo(1920, 1080, CAMADAS_BASE + [GRAFISMO_SOB_O_CONTEUDO]),
                                {**FUNCOES_BASE, 10: 'grafismo'}, dict(REGRAS, grafismo='contain'),
                                dict(ANCORAS, grafismo=('esquerda', 'base')))
    for nome, gerar in (('denso', agd.kv_denso), ('kv_c', agd.kv_c)):
        w, h, camadas, funcoes, ancoras = gerar()
        saida[nome] = (_laudo(w, h, camadas), funcoes, agd.REGRAS, ancoras)
    return saida


def _derivado(laudo, funcoes, regras, ancoras, formatos):
    b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in formatos])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in b['formatos']}


# ------------------------------------------------------------------ os resumos
def _sha(v):
    return sha(v)[:CASAS_DO_SHA]


def _campo(v, campo):
    return sorted(v) if campo == 'chaves' else v.get(campo)


def _versao(v):
    """[id, sha de cada campo de CAMPOS] de uma versao."""
    return [v.get('id')] + [_sha(_campo(v, c)) for c in CAMPOS]


def _erro(r):
    """O tipo do erro, sem o texto: o texto do max() vazio vem do interpretador, e trocar o max() por um raise com
    outra frase nao muda a galeria."""
    if isinstance(r, tuple) and len(r) == 3 and r[0] == 'erro':
        return ['erro', r[1]]
    return None


def _vazio(v):
    return v is None or (isinstance(v, (list, tuple, dict, set, str)) and not v)


def _resumo_do_lay(lay):
    """Os campos do lay sem o contexto do formato (cf: o ctx inteiro e os caches que as funcoes do motor enchem
    conforme a ordem das chamadas) e sem os campos vazios, que cada caminho de construcao do lay poe ou nao."""
    return {k: _sha(v) for k, v in lay.items() if k != 'cf' and not _vazio(v)}


def _resumo_da_derivacao(fmt):
    """O formato derivado sem o carimbo da derivacao e com a proposta como a impressao a grava (sem o carimbo da
    confirmacao: a hora e a GALERIA_VERSAO)."""
    d = {k: v for k, v in fmt.items() if k not in CARIMBO_DA_DERIVACAO}
    if isinstance(d.get('proposta'), dict):
        d['proposta'] = impressao.sem_carimbo(d['proposta'])
    return {k: _sha(v) for k, v in d.items()}


def _camadas_abc(nome, laudo, funcoes, regras, ancoras, rede, brutos):
    ctx, kv, fs = _derivado(laudo, funcoes, regras, ancoras, FORMATOS)
    galerias = {}
    for fid, _w, _h in FORMATOS:
        vs = mg.variantes(ctx, kv, fs[fid], **KW)
        galerias[fid] = vs
        rede['A|%s|%s' % (nome, fid)] = [_versao(v) for v in vs]
        brutos['A|%s|%s' % (nome, fid)] = vs
    for fam, fids in sorted(FAMILIAS.items()):
        formatos = [fs[f] for f in fids]
        for v in galerias[fids[0]]:
            chave = 'B|%s|%s|%s' % (nome, fam, v['id'])
            g = ou_erro(mg.variante_para_grupo, ctx, kv, formatos, v['id'], **KW)
            if _erro(g):
                rede[chave] = _erro(g)
                brutos[chave] = list(g)
                continue
            rede[chave] = dict({'grupo': [_sha(g.get(c)) for c in CAMPOS_DO_GRUPO]},
                               **{fid: _sha(m) for fid, m in sorted(g['membros'].items())})
            brutos[chave] = dict(g['membros'], grupo={c: g.get(c) for c in CAMPOS_DO_GRUPO})
        por = proposta.galeria_da_familia(ctx, kv, formatos, **KW)
        rede['B|%s|%s|galeria' % (nome, fam)] = {fid: [[n, x['id'], _sha(x)] for n, x in pares]
                                                 for fid, pares in sorted(por.items())}
        brutos['B|%s|%s|galeria' % (nome, fam)] = por
    for fid, _w, _h in FORMATOS:
        for limite in LIMITES:
            vs = mg.variantes(ctx, kv, fs[fid], limite, **KW)
            rede['C|%s|%s|%d' % (nome, fid, limite)] = [[v['id'], _sha(v)] for v in vs]
            brutos['C|%s|%s|%d' % (nome, fid, limite)] = vs


def _lay(rede, brutos, chave, lay):
    rede[chave] = _resumo_do_lay(lay) if isinstance(lay, dict) else _sha(lay)
    brutos[chave] = lay


def _camada_d(rede, brutos):
    j = acop.kv(agal.kv_a(), EM_PE_D)
    fids = ['v1080x1920', 'm300x600']
    for caso, fundo, edicoes in CASOS_D:
        r = ou_erro(acop.lays, j, 'em-pe', fids, edicoes, fundo_da_versao=fundo)
        if _erro(r):
            # a galeria sem versao com (ou sem) a figura de fundo: o erro e o valor desta parte da rede
            rede['D|familia_%s|versao' % caso] = _erro(r)
            brutos['D|familia_%s|versao' % caso] = list(r)
            continue
        lays, versao = r
        rede['D|familia_%s|versao' % caso] = versao
        for fid in fids:
            _lay(rede, brutos, 'D|familia_%s|%s' % (caso, fid), lays[fid])
        # a derivacao da familia confirmada na mesma versao, com as mesmas edicoes
        laudo, funcoes, ancoras, _fmts = agal.kv_a()
        b = ap.briefing(funcoes=funcoes, regras=agal.REGRAS, ancoras=ancoras,
                        formatos=[ap.formato(i, w, h) for i, w, h in EM_PE_D])
        b['composicoes'] = [{'familia': 'em-pe', 'formatos': list(fids), 'versao': versao,
                             'edicoes': list(edicoes), 'confirmada': True,
                             'confirmacao': aconf.confirmacao(em=EM)}]
        fs = nd.derivar_em_memoria(nd.contexto(laudo, b), specs={})['formatos']
        for fid in fids:
            chave = 'D|derivacao_%s|%s' % (caso, fid)
            rede[chave] = _resumo_da_derivacao(fs[fid])
            brutos[chave] = fs[fid]
    # a copia entre familias com a figura de fundo nos dois lados, nas duas direcoes
    for de, para in (('v1080x1920', 'm300x600'), ('m300x600', 'v1080x1350')):
        r = ou_erro(acop.copiar, j, de, para, EDICOES_D, fundo_o=True, fundo_d=True)
        caso = 'D|copia_%s_%s' % (de, para)
        if _erro(r):
            rede[caso] = _erro(r)
            brutos[caso] = list(r)
            continue
        for nome, valor in zip(('origem', 'copiado', 'edicoes', 'destino'), r):
            _lay(rede, brutos, '%s|%s' % (caso, nome), valor)
    # a quebra de linha da familia em pe do KV de apoio.quebras, com a medida e sem ela: a galeria da familia parte da
    # mestre com a caixa medida do texto quebrado
    b = aque.b([aque.quebra()], confirmada=False)
    b['formatos'] = [ap.formato(i, w, h) for i, w, h in FORMATOS_QUEBRA]
    for caso, medidas in (('com_medida', MEDIDAS_QUEBRA), ('sem_medida', {})):
        ctx = nd.contexto(aque.laudo(), b, medidas_quebras=medidas)
        r = nd.derivar_em_memoria(ctx, specs={})
        formatos = [f for f in b['formatos'] if f['id'] in ('v1', 'v2')]
        # a mestre e a lista das camadas que mestre_da_galeria nao mediu
        mestre, sem = proposta.mestre_da_galeria(ctx, r['kv'], formatos)
        gal = proposta.galeria_da_familia(ctx, r['kv'], formatos, **KW)
        rede['D|quebra_%s|galeria' % caso] = {fid: [[n, _versao(x)] for n, x in pares]
                                              for fid, pares in sorted(gal.items())}
        rede['D|quebra_%s|mestre' % caso] = _sha(mestre)
        rede['D|quebra_%s|camadas_sem_medida' % caso] = _sha(sem)
        brutos['D|quebra_%s|galeria' % caso] = gal
        brutos['D|quebra_%s|camadas_sem_medida' % caso] = sem
        for fid in ('v1', 'v2', 'largo'):
            chave = 'D|quebra_%s|derivacao|%s' % (caso, fid)
            rede[chave] = _resumo_da_derivacao(r['formatos'][fid])
            brutos[chave] = r['formatos'][fid]
        versoes = [x['id'] for pares in gal.values() for _n, x in pares]
        if versoes:
            # a familia confirmada na primeira versao da galeria
            b2 = json.loads(json.dumps(b))
            b2['composicoes'][0].update(versao=versoes[0], confirmada=True, confirmacao=aconf.confirmacao(em=EM))
            fs = nd.derivar_em_memoria(nd.contexto(aque.laudo(), b2, medidas_quebras=medidas), specs={})['formatos']
            for fid in ('v1', 'v2'):
                chave = 'D|quebra_%s|confirmada|%s' % (caso, fid)
                rede[chave] = _resumo_da_derivacao(fs[fid])
                brutos[chave] = fs[fid]


def medir():
    """(rede, brutos): rede e {chave: resumo} que passa por JSON sem perda; brutos e {chave: valor medido}, so para a
    mensagem da falha."""
    rede, brutos = {}, {}
    for nome, (laudo, funcoes, regras, ancoras) in sorted(_kvs().items()):
        _camadas_abc(nome, laudo, funcoes, regras, ancoras, rede, brutos)
    _camada_d(rede, brutos)
    return json.loads(json.dumps(rede)), brutos


def gravar(decisao):
    """Uma chave por linha, para o diff da regravacao mostrar o que mudou."""
    rede, _brutos = medir()
    linhas = ['  %s: %s' % (json.dumps(k), json.dumps(rede[k], sort_keys=True, ensure_ascii=True,
                                                    separators=(',', ':'))) for k in sorted(rede)]
    texto = '{\n "decisao": %d,\n "rede": {\n%s\n }\n}\n' % (int(decisao), ',\n'.join(linhas))
    ARQUIVO.write_text(texto, encoding='utf-8', newline='\n')


# ------------------------------------------------------------------ a comparacao
def _onde(chave):
    p = chave.split('|')
    if p[0] == 'B' and p[-1] == 'galeria':
        return 'KV %s, familia %s, a galeria da familia' % (p[1], p[2])
    if p[0] == 'D':
        return 'caso %s' % ' '.join(p[1:])
    nomes = {'A': ('KV', 'formato'), 'B': ('KV', 'familia', 'versao'), 'C': ('KV', 'formato', 'limite')}[p[0]]
    return ', '.join('%s %s' % (n, x) for n, x in zip(nomes, p[1:]))


def _curto(v, n=400):
    t = json.dumps(v, sort_keys=True, ensure_ascii=False, default=repr)
    return t if len(t) <= n else t[:n] + '...'


def _linhas_de_versoes(v):
    return isinstance(v, list) and bool(v) and all(isinstance(x, list) and x and isinstance(x[0], str) for x in v)


def _diferencas_das_versoes(onde, gravado, medido, brutas, campos):
    """As linhas de uma lista de [id, valores...] que mudou: os ids, ou o campo de cada versao. brutas sao as versoes
    medidas, para mostrar o valor medido do campo."""
    ids_g, ids_m = [x[0] for x in gravado], [x[0] for x in medido]
    if ids_g != ids_m:
        return ['%s: as versoes eram %s e ficaram %s' % (onde, ids_g, ids_m)]
    linhas = []
    for g, m in zip(gravado, medido):
        if len(g) != len(m):
            linhas.append('%s, versao %s: os campos eram %d e ficaram %d' % (onde, g[0], len(g) - 1, len(m) - 1))
            continue
        v = next((x for x in brutas or () if isinstance(x, dict) and x.get('id') == g[0]), None)
        for k, (sg, sm) in enumerate(zip(g[1:], m[1:])):
            if sg == sm:
                continue
            campo = campos[k] if len(campos) == len(g) - 1 else 'versao'
            if v is None:
                valor = ''
            elif campo in CAMPOS:
                valor = ' (valor medido %s)' % _curto(_campo(v, campo))
            else:
                valor = ' (versao medida %s)' % _curto(v)
            linhas.append('%s, versao %s, campo %s: gravado %s, medido %s%s' % (onde, g[0], campo, sg, sm, valor))
    return linhas


def _pares_como_versoes(pares):
    """Os pares da galeria da familia como linhas de versao: [n, id, sha] vira [id, n, sha], e [n, [id, shas...]]
    vira [id, n, shas...]."""
    saida = []
    for p in pares:
        if not (isinstance(p, list) and len(p) >= 2):
            return None
        if isinstance(p[1], list) and p[1] and isinstance(p[1][0], str):
            saida.append([p[1][0], p[0]] + p[1][1:])
        elif isinstance(p[1], str):
            saida.append([p[1], p[0]] + p[2:])
        else:
            return None
    return saida


def _diferencas_do_campo(onde, k, g, m, b):
    pg, pm = (_pares_como_versoes(g), _pares_como_versoes(m)) if isinstance(g, list) and isinstance(m, list) \
        else (None, None)
    if pg is not None and pm is not None:
        brutas = [x for _n, x in b] if isinstance(b, (list, tuple)) else None
        campos = ('n',) + (CAMPOS if pg and len(pg[0]) == len(CAMPOS) + 2 else ('versao',))
        return _diferencas_das_versoes('%s, formato %s' % (onde, k), pg, pm, brutas, campos)
    if k == 'grupo' and isinstance(g, list) and isinstance(m, list) and len(g) == len(m) == len(CAMPOS_DO_GRUPO):
        return ['%s, grupo, campo %s: gravado %s, medido %s%s' % (
            onde, c, sg, sm, '' if not isinstance(b, dict) else ' (valor medido %s)' % _curto(b.get(c)))
            for c, sg, sm in zip(CAMPOS_DO_GRUPO, g, m) if sg != sm]
    valor = '' if b is None else ' (valor medido %s)' % _curto(b)
    return ['%s, campo %s: gravado %s, medido %s%s' % (onde, k, _curto(g, 200), _curto(m, 200), valor)]


def _diferencas(chave, gravado, medido, bruto):
    if gravado == medido:
        return []
    onde = _onde(chave)
    linhas = []
    if _linhas_de_versoes(gravado) and _linhas_de_versoes(medido):
        campos = CAMPOS if len(gravado[0]) == len(CAMPOS) + 1 else ('versao',)
        linhas = _diferencas_das_versoes(onde, gravado, medido, bruto, campos)
    elif isinstance(gravado, dict) and isinstance(medido, dict):
        for k in sorted(set(gravado) | set(medido)):
            if gravado.get(k) != medido.get(k):
                b = bruto.get(k) if isinstance(bruto, dict) else None
                linhas += _diferencas_do_campo(onde, k, gravado.get(k), medido.get(k), b)
    # o que mudou e nenhuma regra acima explicou sai inteiro
    return linhas or ['%s: gravado %s, medido %s' % (onde, _curto(gravado, 2000), _curto(medido, 2000))]


@pytest.fixture(scope='module')
def gravada():
    dados = json.loads(ARQUIVO.read_text(encoding='utf-8'))
    assert isinstance(dados.get('decisao'), int), 'a rede gravada sem o numero da decisao do Duda'
    return dados['rede']


@pytest.fixture(scope='module')
def medida():
    """(rede, brutos, segundos gastos). O teto do tempo fica num teste proprio, para uma maquina lenta nao esconder
    o que mudou na galeria."""
    inicio = time.perf_counter()
    rede, brutos = medir()
    return rede, brutos, time.perf_counter() - inicio


@pytest.mark.parametrize('camada', ['A', 'B', 'C', 'D'])
def test_rede_da_galeria(gravada, medida, camada):
    rede, brutos, _gasto = medida
    gravado = {k: v for k, v in gravada.items() if k.startswith(camada + '|')}
    medido = {k: v for k, v in rede.items() if k.startswith(camada + '|')}
    assert gravado, 'a camada %s sem nada gravado' % camada
    linhas = ['%s: saiu da rede' % _onde(k) for k in sorted(set(gravado) - set(medido))]
    linhas += ['%s: entrou na rede' % _onde(k) for k in sorted(set(medido) - set(gravado))]
    for k in sorted(set(gravado) & set(medido)):
        linhas += _diferencas(k, gravado[k], medido[k], brutos.get(k))
    assert not linhas, 'a galeria mudou em %d lugares:\n%s' % (len(linhas), '\n'.join(linhas[:60]))


def test_rede_cabe_no_teto(medida):
    _rede, _brutos, gasto = medida
    assert gasto < TETO_S, 'a medida da rede levou %.1f s; o teto e %.1f s' % (gasto, TETO_S)


def test_rede_passa_pela_figura_de_fundo_pela_faixa_pelo_tirado_e_pelo_erro_do_grupo(gravada, medida):
    """A rede passa pelo que a guarda de sha nao ve: a versao com a figura de fundo, a versao a mais, a faixa de borda,
    o grafismo tirado, a familia sem estrutura que sirva a todos (o ValueError), a copia com a figura de fundo e a
    galeria da quebra, que muda com a medida."""
    _rede, brutos, _gasto = medida
    versoes_a = [v for k, vs in brutos.items() if k.startswith('A|') for v in vs]
    assert any((v.get('estrutura') or {}).get('figura_de_fundo') for v in versoes_a)
    assert any(v.get('tirados') for v in versoes_a)
    ids = {x[0] for k, v in gravada.items() if k.startswith('A|') for x in v}
    assert any(i.endswith(('__chamada_na_base', '__centralizado')) for i in ids), sorted(ids)
    assert any('faixa_' in i for i in ids), sorted(ids)
    assert ['erro', 'ValueError'] in [v for k, v in gravada.items() if k.startswith('B|')]
    erros_d = sorted(k for k, v in gravada.items() if k.startswith('D|') and isinstance(v, list) and v[:1] == ['erro'])
    assert not erros_d, erros_d
    for caso, fundo, _edicoes in CASOS_D:
        assert isinstance(gravada['D|familia_%s|versao' % caso], str), caso
        assert bool(brutos['D|familia_%s|v1080x1920' % caso].get('figura_de_fundo')) == fundo, caso
    assert gravada['D|familia_com_fundo|versao'] != gravada['D|familia_sem_fundo|versao']
    for de, para in (('v1080x1920', 'm300x600'), ('m300x600', 'v1080x1350')):
        assert 'D|copia_%s_%s|origem' % (de, para) in gravada
    assert gravada['D|quebra_com_medida|galeria'] != gravada['D|quebra_sem_medida|galeria']
    assert gravada['D|quebra_com_medida|camadas_sem_medida'] != gravada['D|quebra_sem_medida|camadas_sem_medida']


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] != '--gravar' or not re.fullmatch(r'[0-9]+', sys.argv[2]):
        sys.exit('uso: python test_rede_da_galeria.py --gravar <numero da decisao>')
    numero = int(sys.argv[2])
    if ARQUIVO.exists():
        atual = json.loads(ARQUIVO.read_text(encoding='utf-8')).get('decisao')
        if isinstance(atual, int) and numero <= atual:
            sys.exit('a rede foi gravada com a decisao %d: regravar pede o numero de uma decisao nova' % atual)
    # fora do pytest o conftest nao desliga o rastro, e uma falha engolida na medida iria para a pasta de dados
    os.environ.setdefault(rastro.VARIAVEL_SEM_JOB, rastro.DESLIGADO)
    gravar(numero)
