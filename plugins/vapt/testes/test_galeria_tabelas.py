# -*- coding: utf-8 -*-
"""As duas tabelas da galeria (galeria.EIXOS e galeria.TIPOS) e as funcoes que leem delas: _parametros, _id,
_id_regular, parametros_do_id, descrever, _frase_a_mais e _a_mais.

A rede da galeria (test_rede_da_galeria) grava a saida, mas nao ve a ordem dos eixos, o par que _parametros nao gera
nem a escolha entre pedacos repetidos do id feito a mao: os KVs dela nao empatam a nota previa onde a ordem decide.
Estes testes conferem cada um desses pontos contra o valor escrito a mao, sem ler a tabela. Tudo sintetico, em
memoria."""
import itertools

import pytest

from apoio import derivacao as ap
from apoio import galeria as agal
from apoio import galeria_densa as agd
from vapt import limites
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd

KW = {'specs': {}, 'arquivo_specs': None, 'params': None}
FORMATOS = [('v1080x1920', 1080, 1920), ('q1080', 1080, 1080), ('h1280x720', 1280, 720), ('b728x90', 728, 90)]
# os termos da nota que toda candidata muda, sem eixo nem tipo proprio
TERMOS_GERAIS = {'escala', 'menor', 'figura', 'vazio', 'falha'}
CHAVES = ['fig', 'arte', 'faixa', 'serie', 'modo', 'espelhar']
# o KV deitado com a faixa de borda da base, fina e larga, logo abaixo da chamada
CAMADAS_FAIXA = [(1, 'pixel', [0, 0, 1920, 1080], None), (3, 'texto', [120, 120, 1100, 380], 120),
                 (4, 'texto', [120, 760, 300, 860], 100), (5, 'texto', [320, 780, 600, 840], 40),
                 (6, 'texto', [120, 905, 560, 1016], 60), (7, 'pixel', [1500, 80, 1800, 200], None),
                 (9, 'texto', [120, 1032, 1800, 1062], 24)]
FUNCOES_FAIXA = {1: 'fundo', 3: 'titulo', 4: 'destaque_numerico', 5: 'texto_de_apoio', 6: 'cta', 7: 'logo_principal',
                 9: 'texto_de_apoio'}
ANCORAS_FAIXA = {'fundo': ('centro', 'meio'), 'titulo': ('esquerda', 'topo'), 'destaque_numerico': ('esquerda', 'meio'),
                 'texto_de_apoio': ('esquerda', 'meio'), 'cta': ('esquerda', 'base'),
                 'logo_principal': ('direita', 'topo')}


def _derivado(laudo, funcoes, regras, ancoras):
    b = ap.briefing(funcoes=funcoes, regras=regras, ancoras=ancoras,
                    formatos=[ap.formato(i, w, h) for i, w, h in FORMATOS])
    ctx = nd.contexto(laudo, b)
    r = nd.derivar_em_memoria(ctx, specs={})
    return ctx, r['kv'], {f['id']: f for f in b['formatos']}


@pytest.fixture(scope='module')
def contextos():
    """Os contextos da galeria de tres KVs (a figura, a faixa de borda, a lista de itens iguais) em quatro formatos."""
    laudo, funcoes, ancoras, _f = agal.kv_a()
    w, h, camadas, funcoes_d, ancoras_d = agd.kv_denso()
    kvs = [(laudo, funcoes, agal.REGRAS, ancoras),
           (ap.laudo(1920, 1080, [ap.camada(i, t, c, corpo=k) for i, t, c, k in CAMADAS_FAIXA]), FUNCOES_FAIXA,
            dict(agal.REGRAS, destaque_numerico='altura'), ANCORAS_FAIXA),
           (ap.laudo(w, h, [ap.camada(i, t, c, corpo=k) for i, t, c, k in camadas]), funcoes_d, agd.REGRAS,
            ancoras_d)]
    saida = []
    for kv in kvs:
        ctx, mestre, fs = _derivado(*kv)
        saida += [mg._contexto_da_galeria(ctx, mestre, fs[fid], **KW) for fid, _w, _h in FORMATOS]
    return saida


def _produto(cf, livre):
    """O produto escrito a mao, sem ler a tabela: a ordem dos eixos e a dos valores decidem o empate da nota previa."""
    fx = cf['_figura']
    figs = [None] if fx is None or livre else [('x', 'esq'), ('x', 'dir'), ('y', 'topo'), ('y', 'base'), None]
    artes = ['inicio', 'fim'] if livre else [None, 'inicio', 'fim'] if fx is None else [None]
    faixas = [None, 'inteira', 'conteudo'] if cf['_faixas'] else [None]
    sers = [False, True] if mg.series(cf['an']) else [False]
    return [list(zip(CHAVES, c))
            for c in itertools.product(figs, artes, faixas, sers, ['melhor', 'outra'], [False, True])
            if not (c[0] is None and c[2] == 'conteudo')]


def test_parametros_na_ordem_do_produto(contextos):
    # nenhum KV daqui tem a figura e a faixa de borda juntas: os contextos cruzam a figura e as faixas de KVs diferentes
    # (_parametros so le a figura, as faixas e a lista de itens iguais)
    com_figura = next(cf['_figura'] for cf in contextos if cf['_figura'] is not None)
    com_faixas = next(cf['_faixas'] for cf in contextos if cf['_faixas'])
    cruzados = [dict(cf, _figura=fx, _faixas=fa) for cf in contextos for fx in (None, com_figura)
                for fa in ([], com_faixas)]
    vistos = set()
    for cf in contextos + cruzados:
        for livre in (False, True):
            ps = mg._parametros(cf, livre)
            assert [list(p.items()) for p in ps] == _produto(cf, livre), livre
            assert all(type(p['serie']) is bool and type(p['espelhar']) is bool for p in ps)
        vistos |= {('figura', cf['_figura'] is not None), ('faixas', bool(cf['_faixas'])),
                   ('series', bool(mg.series(cf['an'])))}
    # os contextos passam pelos dois lados de cada condicao
    assert len(vistos) == 6, vistos


IDS = [
    ({'fig': None, 'arte': None, 'faixa': None, 'serie': False, 'modo': 'melhor', 'espelhar': False}, 'reorganizado'),
    ({'fig': ('x', 'esq'), 'arte': None, 'faixa': 'inteira', 'serie': True, 'modo': 'outra', 'espelhar': True},
     'figura_esq__faixa_inteira__serie_girada__outra_estrutura__espelhado'),
    ({'fig': None, 'arte': 'fim', 'faixa': None, 'serie': False, 'modo': 'outra', 'espelhar': False},
     'imagem_livre_fim__outra_estrutura'),
    ({'fig': ('y', 'base'), 'arte': None, 'faixa': 'conteudo', 'serie': False, 'modo': 'melhor', 'espelhar': True,
      'base': True}, 'figura_base__faixa_conteudo__espelhado__chamada_na_base'),
    ({'fig': None, 'arte': None, 'faixa': None, 'serie': False, 'modo': 'melhor', 'espelhar': False, 'base': True},
     'reorganizado__chamada_na_base'),
    ({'fig': None, 'arte': 'inicio', 'faixa': None, 'serie': False, 'modo': 'melhor', 'espelhar': False,
      'base': True, 'centro': True}, 'imagem_livre_inicio__chamada_na_base__centralizado'),
]


@pytest.mark.parametrize('p,vid', IDS)
def test_id_de_cada_eixo(p, vid):
    assert mg._id(p) == vid


# (id feito a mao, o que muda do vazio): entre dois pedacos do mesmo eixo vale o primeiro em ordem alfabetica, e o
# pedaco que nao e da galeria fica fora (proposta le ids gravados)
VOLTAS = [
    ('', {}), ('reorganizado', {}), ('id_que_nao_existe', {}), ('figura_meio', {}), ('faixa_', {}),
    ('figura_esq__figura_base', {'fig': ('y', 'base')}),
    ('figura_topo__figura_dir', {'fig': ('x', 'dir')}),
    # o lado que nao existe nao toma o lugar do lado valido que vem depois dele na ordem alfabetica
    ('figura_meio__figura_topo', {'fig': ('y', 'topo')}),
    ('imagem_livre_inicio__imagem_livre_fim', {'arte': 'fim'}),
    ('faixa_inteira__faixa_conteudo', {'faixa': 'conteudo'}),
    ('espelhado__figura_dir', {'fig': ('x', 'dir'), 'espelhar': True}),
    ('x__chamada_na_base__centralizado', {'base': True, 'centro': True}),
    ('serie_girada__outra_estrutura', {'serie': True, 'modo': 'outra'}),
]
VAZIO = {'fig': None, 'arte': None, 'faixa': None, 'serie': False, 'modo': 'melhor', 'espelhar': False,
         'base': False, 'centro': False}


@pytest.mark.parametrize('vid,muda', VOLTAS)
def test_parametros_do_id_tolerante(vid, muda):
    p = mg.parametros_do_id(vid)
    assert list(p.items()) == list(dict(VAZIO, **muda).items())
    assert p['fig'] is None or type(p['fig']) is tuple
    assert all(type(p[k]) is bool for k in ('serie', 'espelhar', 'base', 'centro'))


def test_ida_e_volta_de_todas_as_combinacoes():
    valores = [[None, ('x', 'esq'), ('x', 'dir'), ('y', 'topo'), ('y', 'base')], [None, 'inicio', 'fim'],
               [None, 'inteira', 'conteudo'], [False, True], ['melhor', 'outra'], [False, True]]
    for c in itertools.product(*valores):
        for base, centro in ((False, False), (True, False), (False, True)):
            p = dict(zip(CHAVES, c), base=base, centro=centro)
            vid = mg._id(p)
            assert mg.parametros_do_id(vid) == p, vid
            assert mg._id(mg.parametros_do_id(vid)) == vid


def test_pedacos_do_id_unicos():
    """Cada valor de cada eixo e cada versao a mais tem um pedaco so, sem '__' e diferente de 'reorganizado': o id
    volta sem ambiguidade."""
    dominio = {'fig': list(mg.FIGURA_NA_BANDA) + [None], 'arte': [None, 'inicio', 'fim'],
               'faixa': [None, 'inteira', 'conteudo'], 'serie': [False, True], 'modo': ['melhor', 'outra'],
               'espelhar': [False, True]}
    assert [e['chave'] for e in mg.EIXOS] == CHAVES
    pedacos = [e['pedaco_do_id'](x) for e in mg.EIXOS for x in dominio[e['chave']]]
    pedacos = [x for x in pedacos if x is not None] + [t['sufixo'] for t in mg.A_MAIS]
    assert len(pedacos) == len(set(pedacos)), pedacos
    for x in pedacos:
        assert '__' not in x and x != mg.ID_SEM_PEDACO and x.replace('_', '').isalpha() and x.islower(), x


def _cf():
    els = [{'funcao': 'titulo', 'caixa': [0, 0, 100, 20]}, {'funcao': 'texto_de_apoio', 'caixa': [0, 30, 50, 40]},
           {'funcao': 'cta', 'caixa': [0, 50, 40, 60]}]
    return {'_figura': {'id': 'el9', 'funcao': 'sujeito'}, 'W': 1000, 'H': 500, '_fundo_elegivel': False,
            'an': {'atomos': [{'els': [els[0]]}, {'els': [els[1]]}, {'els': [els[2]]}]}}


def _v(p, **kw):
    v = {'p': p, 'part': [[0], [1]], 'tipo': 'colunas', 'faixas': [(0, 'topo')], 'espelhar': False, 'arte': None,
         'fundo': (), 'base_is': [2],
         'an2': {'atomos': [{'serie': True, 'caixa': [0, 0, 100, 10], 'els': [{'funcao': 'texto_de_apoio'}]}]}}
    v.update(kw)
    return v


def test_frase_na_ordem_dos_lugares():
    """A figura e as faixas antes da frase do conteudo; o lado oposto, a lista girada e a ordem invertida dentro dela;
    a imagem livre depois."""
    cf = _cf()
    r = mg._rotulo
    fig, tit = r(cf['_figura']), r({'funcao': 'titulo'})
    serie = mg._plural(r({'funcao': 'texto_de_apoio'}))
    p = dict(VAZIO, fig=('x', 'esq'), faixa='inteira')
    # a lista girada sai de an2 e a ordem invertida de v['espelhar'], nao de p
    assert mg.descrever(cf, _v(p, espelhar=True)) == mg._maiuscula(
        '%s à esquerda; %s no topo de ponta a ponta; o resto em 2 colunas à direita, com %s lado a lado, '
        'na ordem invertida' % (fig, tit, serie))
    sem = _v(dict(p, serie=True, espelhar=True), an2={'atomos': []}, faixas=[], part=[[0, 1]])
    assert mg.descrever(cf, sem) == mg._maiuscula('%s à esquerda; o resto empilhado à direita' % fig)
    arte = _v(dict(VAZIO, arte='fim'), faixas=[], an2={'atomos': []}, part=[[0, 1]], arte='a1')
    assert mg.descrever(cf, arte) == mg._maiuscula('tudo empilhado; a arte livre à direita')


def test_frase_das_faixas_e_da_arte():
    """A faixa de ponta a ponta so diz isso com a figura numa banda; a faixa da base diz 'na base'; a imagem livre fica
    embaixo na peca em pe."""
    cf = _cf()
    r = mg._rotulo
    fig, tit = r(cf['_figura']), r({'funcao': 'titulo'})
    v = _v(dict(VAZIO, faixa='inteira'), faixas=[(0, 'base')], an2={'atomos': []}, part=[[1, 2]])
    assert mg.descrever(cf, v) == mg._maiuscula('%s na base; o resto empilhado; %s de fundo' % (tit, fig))
    em_pe = dict(cf, W=500, H=1000)
    arte = _v(dict(VAZIO, arte='fim'), faixas=[], an2={'atomos': []}, part=[[0, 1]], arte='a1')
    assert mg.descrever(em_pe, arte) == mg._maiuscula('tudo empilhado; a arte livre embaixo')


def test_frase_da_serie_no_empate_e_pela_primeira():
    """A serie de caixa quadrada fica lado a lado, e vale a primeira serie do conteudo."""
    cf = _cf()
    r = mg._rotulo
    atomos = [{'serie': True, 'caixa': [0, 0, 10, 10], 'els': [{'funcao': 'texto_de_apoio'}]},
              {'serie': True, 'caixa': [0, 0, 10, 50], 'els': [{'funcao': 'titulo'}]}]
    v = _v(dict(VAZIO), faixas=[], an2={'atomos': atomos}, part=[[0, 1]])
    assert mg.descrever(cf, v) == mg._maiuscula('tudo empilhado, com %s lado a lado; %s de fundo'
                                                % (mg._plural(r({'funcao': 'texto_de_apoio'})), r(cf['_figura'])))


def test_frase_do_centro_e_da_base():
    """No centro, a cta presa numa faixa de borda nao conta como chamada, e o icone da cta conta. Na base, o bloco
    nomeia o maior dos outros elementos e a chamada, na ordem do KV."""
    cf = _cf()
    centro = dict(VAZIO, centro=True)
    assert mg._frase_a_mais(cf, _v(centro, faixas=[(2, 'base')])) == ', com o texto centralizado'
    so_icone = dict(cf, an={'atomos': cf['an']['atomos'][:2] + [{'els': [{'funcao': 'icone_de_cta',
                                                                            'caixa': [0, 50, 10, 60]}]}]})
    assert mg._frase_a_mais(so_icone, _v(centro, faixas=[])) == ', com o texto e a chamada centralizados'
    bloco = [{'funcao': 'texto_de_apoio', 'caixa': [0, 0, 10, 10]},
             {'funcao': 'destaque_numerico', 'caixa': [0, 0, 100, 100]},
             {'funcao': 'cta', 'caixa': [0, 0, 40, 10]}]
    na_base = dict(cf, an={'atomos': cf['an']['atomos'][:2] + [{'els': bloco}]})
    esperado = ', com %s na base' % mg._juntar([mg._rotulo(bloco[1]), mg.ROTULO['cta']])
    assert mg._frase_a_mais(na_base, _v(dict(VAZIO, base=True), faixas=[])) == esperado


def test_o_tipo_de_fundo_pergunta_pelo_nome(monkeypatch):
    """A candidata sem o campo 'fundo' pergunta a figura_de_fundo pelo nome do modulo: a troca dos testes chega a
    frase."""
    cf = _cf()
    v = _v(dict(VAZIO), faixas=[], an2={'atomos': []}, part=[[0, 1]])
    del v['fundo']
    monkeypatch.setattr(mg, 'figura_de_fundo', lambda _cf, _p: 'el9')
    assert mg.descrever(cf, v) == mg._maiuscula('tudo empilhado; %s fica de fundo, atrás do conteúdo'
                                                % mg._rotulo(cf['_figura']))
    monkeypatch.setattr(mg, 'figura_de_fundo', lambda _cf, _p: None)
    assert mg.descrever(cf, v) == mg._maiuscula('tudo empilhado; %s de fundo' % mg._rotulo(cf['_figura']))


def test_frase_a_mais_com_as_duas_chaves_e_a_do_centro():
    """Com as duas chaves (so no id feito a mao), a frase e a do centro, e o id e o 'a_mais' da saida sao os da
    base."""
    cf = _cf()
    base = _v(dict(VAZIO, base=True), faixas=[], an2={'atomos': []})
    assert mg._frase_a_mais(cf, base) == ', com %s na base' % mg.ROTULO['cta']
    duas = _v(dict(VAZIO, base=True, centro=True), faixas=[], an2={'atomos': []})
    assert mg._frase_a_mais(cf, duas) == ', com o texto e a chamada centralizados'
    assert mg._id(duas['p']).endswith('__chamada_na_base__centralizado')
    assert mg._a_mais(duas['p']) == 'chamada_na_base'
    assert mg._frase_a_mais(cf, _v(dict(VAZIO))) == ''


@pytest.mark.parametrize('p,a_mais', [({}, None), ({'base': False, 'centro': False}, None),
                                      ({'base': True}, 'chamada_na_base'), ({'centro': True}, 'centralizado'),
                                      ({'base': False, 'centro': True}, 'centralizado'),
                                      ({'base': True, 'centro': True}, 'chamada_na_base')])
def test_a_mais_da_saida(p, a_mais):
    assert mg._a_mais(p) == a_mais


def test_termos_da_nota_das_tabelas():
    """Os termos que as tabelas declaram e os gerais cobrem os pesos da nota, sem sobra: o termo que entrar na nota
    pede o eixo ou o tipo em que ele pesa."""
    pesos = {x['termo'] for x in limites.valor('derivacao.galeria_nota_pesos')}
    declarados = [t for linha in mg.EIXOS + mg.TIPOS for t in linha['nota']]
    assert set(declarados) | TERMOS_GERAIS == pesos, sorted(pesos - set(declarados) - TERMOS_GERAIS)
    assert not set(declarados) & TERMOS_GERAIS


def test_tipos_da_versao_a_mais():
    """Cada orientacao do formato tem uma versao a mais so, e a base vem antes do centro no id."""
    assert list(mg.SUFIXO_A_MAIS.items()) == [('base', 'chamada_na_base'), ('centro', 'centralizado')]
    for orientacao, chave in (('horizontal', 'base'), ('quadrado', 'base'), ('vertical', 'centro')):
        assert [t['chave'] for t in mg.A_MAIS if orientacao in t['orientacoes']] == [chave], orientacao
    assert [t['nome'] for t in mg.TIPOS] == ['regular', 'de_fundo', 'chamada_na_base', 'centralizado']


def test_tabelas_nao_guardam_o_que_os_testes_trocam():
    """As tabelas guardam as funcoes por referencia, e a troca por monkeypatch de uma funcao guardada nao chegaria a
    tabela. So entram nelas as lambdas, as frases (_frase_*) e a volta da figura (_figura_do_id), que nenhum teste
    troca: a funcao que os testes trocam (figura_de_fundo, gerar, _finais...) e chamada pelo nome."""
    for linha in mg.EIXOS + mg.TIPOS:
        for x in linha.values():
            if callable(x):
                nome = x.__name__
                assert nome == '<lambda>' or nome.startswith('_frase_') or nome == '_figura_do_id', (linha, nome)
