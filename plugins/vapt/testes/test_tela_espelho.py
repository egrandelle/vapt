# -*- coding: utf-8 -*-
"""As previas da pagina tem paridade com o motor.

A pagina refaz sem esperar o Vapt cinco contas: a heranca das funcoes e o que falta no passo 2 (resolver,
vistasDoDesign e pendenciasP2), a geometria ao vivo do arraste e das setas (tamanhoDe, tamanhoXY, faixaDoEixo,
faixaDoFator e naFaixa), o leitor dos formatos digitados (interpretarFormatos) e o encaixe do motor que a linha guia
do arraste mostra (normalizar, argumentosDoEncaixe e guiaDoArraste). Elas moram no bloco ESPELHO do
tela.js, entre duas marcas, e recebem tudo por parametro. Aqui o bloco e recortado do tela.js e roda num Chromium com
a pagina em branco, sem servidor, contra o Python:
  - heranca e pendencias: vapt.tela.funcoes.resolver, pendencias e pendencias_na_tela (a lista que o estado leva em
    passo_2.pendencias), com o indeterminado sem observacao, que fica indeterminado e pede a observacao;
  - geometria: vapt.tela.edicao.escalas, escalas_xy e escala_fora (o que a pagina grava pelas setas, pelos botoes e
    pelo arraste o motor aceita, e a borda da faixa e a borda do motor);
  - leitor: vapt.specs.digitados.interpretar, com o limite do texto contado em caracteres, como o motor;
  - encaixe: vapt.layout.edicao.normalizar nos casos do gerador da foto (test_edicao_geometria_foto, pela copia em
    apoio.encaixe presa ao sha dela) e nos de linha igual, os mesmos floats; e as entradas que a previa manda
    (entradas_do_encaixe) mais o arraste do espelho dao as linhas que editar encaixa quando o DA solta.
Os casos: os da rede do passo 1 e os gerados com semente fixa. A diferenca achada que fica para depois vai marcada
como xfail, com o motivo. Tudo sintetico."""
import inspect
import json
import math
import random
import re

import pytest

from apoio import encaixe as aenc
from apoio import foto_da_tela as afot
from apoio import material as amat
from apoio import pagina as apag
from apoio.foto import ou_erro, sha_das_saidas
from vapt.briefing import modelo as mb
from vapt.chromium import navegador
from vapt.derivacao import proposta
from vapt.layout import edicao as le
from vapt.specs import digitados as dg
from vapt.tela import edicao
from vapt.tela import estatico
from vapt.tela import funcoes as tf
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import regras_de_escala as vreg

COMECO = '// ESPELHO, comeco'
FIM = '// ESPELHO, fim'
SEMENTE = 20261209  # numero-neutro: semente fixa dos casos gerados
# as funcoes do bloco que a pagina chama pelo atalho de uma linha, com o nome do atalho
ATALHOS = {'resolver': 'resolver', 'designDe': 'designDe', 'vistasDoDesign': 'vistasDoDesign',
           'pendenciasP2': 'pendenciasP2', 'geometria': 'geometria', 'membrosDa': 'membros', 'tamanhoDe': 'tamanhoDe',
           'tamanhoXY': 'tamanhoXY', 'faixaDoEixo': 'faixaDoEixo', 'faixaDoFator': 'faixaDoFator',
           'fracao': 'fracao', 'interpretarFormatos': 'interpretarFormatos', 'observacaoLimpa': 'observacaoLimpa'}
# o encaixe do motor da linha guia do arraste. A pagina so chama guiaDoArraste, direto (como naFaixa); normalizar
# e argumentosDoEncaixe saem do bloco para a paridade daqui
SEM_ATALHO = {'normalizar', 'argumentosDoEncaixe', 'guiaDoArraste', 'guiaComLeve'}


def _js():
    return (estatico.PASTA_TELA / 'tela.js').read_text(encoding='utf-8')


def _bloco(js=None):
    js = js if js is not None else _js()
    assert js.count(COMECO) == 1 and js.count(FIM) == 1
    return js[js.index(COMECO):js.index(FIM)]


def _constante(nome):
    """Um numero da pagina fora do bloco (o passo das setas, o piso do arraste), lido do tela.js."""
    m = re.search(r'const %s = ([0-9.e+-]+);' % nome, _js())
    assert m, nome
    return float(m.group(1))


@pytest.fixture(scope='module')
def espelho():
    """A pagina em branco com o bloco recortado, sem servidor: window.ESPELHO."""
    from playwright.sync_api import sync_playwright
    navegador.apontar_playwright()
    with sync_playwright() as pw:
        nav = apag.lancar(pw)
        try:
            pg = nav.new_page()
            assert pg.url == 'about:blank'
            pg.add_script_tag(content="window.ESPELHO = (function () {\n'use strict';\n%s\nreturn ESPELHO;\n})();"
                              % _bloco())
            assert sorted(pg.evaluate('() => Object.keys(window.ESPELHO)')) == sorted(
                set(ATALHOS.values()) | {'naFaixa', 'DIGITADOS_APARAR'} | SEM_ATALHO)
            yield pg
        finally:
            nav.close()


# ------------------------------------------------------------------ o bloco na fonte
def test_bloco_recebe_tudo_por_parametro_e_a_pagina_so_chama_o_bloco():
    js = _js()
    bloco = _bloco(js)
    # sem os comentarios, o bloco nao cita a pagina, o estado, a meta nem as escolhas guardadas fora dele
    codigo = re.sub(r'/\*.*?\*/|//[^\n]*', '', bloco, flags=re.S)
    for nome in ('document', 'window', 'estado', 'rascunho', 'p2idx', 'INVERSA', 'edicoesDa', 'limitesEscala',
                 'digitadosRegras', 'ESCALA_MIN', 'CASAS_FRACAO'):
        assert not re.search(r'\b%s\b' % nome, codigo), nome
    assert not re.search(r'\bV\.', codigo)
    fora = js.replace(bloco, '')
    # o atalho de uma linha e a unica definicao fora do bloco
    for atalho, nome in ATALHOS.items():
        defs = re.findall(r'\n  function %s\(([^)]*)\) \{([^\n]*)\n' % atalho, fora)
        assert len(defs) == 1, atalho
        assert re.fullmatch(r' return ESPELHO\.%s\([^;]*\); \}' % nome, defs[0][1]), (atalho, defs[0][1])
    # as contas do limite das setas, dos botoes e do arraste passam pelo bloco
    assert not re.search(r'Math\.min\([a-z.]*faixa\[1\], Math\.max\(', fora)
    assert not re.search(r'Math\.min\(f[xy]s\[1\]', fora)
    assert fora.count('ESPELHO.naFaixa(') == 5  # numero-neutro: setas, os dois eixos do esticar, o canto e a barrinha
    # a linha guia do arraste passa pelo encaixe do motor no bloco, num lugar so da pagina
    assert fora.count('ESPELHO.guiaDoArraste(') == 1
    assert fora.count('ESPELHO.guiaComLeve(ESPELHO.guiaDoArraste(') == 1
    assert fora.count('guiaDoMotor(') == 2  # numero-neutro: a definicao e a chamada no arraste
    for velho in ('const DIGITADOS_BRANCO', 'const DIGITADOS_MEDIDA', 'function chaveDesign('):
        assert velho not in fora, velho


# ------------------------------------------------------------------ heranca e pendencias
def _camada(lid, nome, tipo='pixel', pai=None, caminho=(), coberta=False, visivel=True):
    """coberta: False fora da cobertura; senao a sugestao da regra da decisao 10 (None sem sugestao)."""
    c = {'identidade': {'layer_id': lid}, 'nome': nome, 'tipo': tipo, 'pai_id': pai, 'caminho_ids': list(caminho),
         'aparencia': {'visivel_efetiva': visivel}, 'geometria': {'caixa': [0, 0, 10, 10]}}  # numero-neutro: caixa sintetica
    if coberta is not False:
        c['geometria']['coberta_no_kv'] = {'coberta': True, 'sugestao_da_regra': {'funcao': coberta}}
    return c


def _laudo(camadas):
    return {'documento': {'largura': 100, 'altura': 100, 'quadros': []}, 'camadas': camadas}  # numero-neutro: medida sintetica


def _p2(**k):
    return {'funcoes': {}, 'cobertas': {}, 'design': {}, 'design_camadas': {}, **k}


def _f(funcao, obs=None):
    return {'funcao': funcao, 'observacao': obs}


FORA, ESTRUTURA, IND = vf.FORA, vf.ESTRUTURA, vf.INDETERMINADO


def _laudo_da_rede():
    """O KV da rede do passo 1 (apoio.foto_da_tela.psd_com_cobertas), so com o que a heranca le: a pasta com o titulo
    e a linha, as duas camadas cobertas no KV com a sugestao fora da peca, o quadrado, o apoio e o solto."""
    return _laudo([
        _camada(1, 'fundo-sintetico', coberta=False), _camada(2, amat.NOME_FORM, 'grupo', coberta=False),
        _camada(3, amat.NOME_IMG, 'texto', 2, [2], coberta=False),
        _camada(4, 'linha-sintetica', 'pixel', 2, [2], coberta=False),
        _camada(5, afot.COBERTA_ACEITA, coberta=FORA), _camada(6, afot.COBERTA_INVERTIDA, coberta=FORA),
        _camada(7, 'quadrado-sintetico', coberta=False), _camada(8, amat.NOME_APOIO, 'texto', coberta=False),
        _camada(9, 'solto-sintetico', coberta=False)])


def _roteiro_da_rede():
    """O rascunho depois de cada etapa do roteiro do job novo da rede (apoio.foto_da_tela.roteiro_do_job_novo)."""
    p = _p2()
    saida = [_copia(p)]
    p['funcoes']['2'] = _f('titulo')
    saida.append(_copia(p))
    p['cobertas'].update({'5': 'aceita', '6': 'inverte'})
    saida.append(_copia(p))
    p['funcoes']['7'] = _f(IND, 'selo da campanha')
    saida.append(_copia(p))
    p['funcoes'].update({'1': _f('fundo'), '8': _f('texto_de_apoio'), '9': _f(FORA)})
    saida.append(_copia(p))
    p['design']['titulo'] = dict(zip(('regra', 'x', 'y'), afot.DESIGN['titulo']))
    saida.append(_copia(p))
    for f in ('fundo', 'texto_de_apoio'):
        p['design'][f] = dict(zip(('regra', 'x', 'y'), afot.DESIGN[f]))
    p['design_camadas']['7'] = dict(zip(('regra', 'x', 'y'), afot.OUTRA))
    saida.append(_copia(p))
    # o roteiro do job com briefing: a camada da pasta troca a funcao herdada
    p['funcoes']['3'] = _f('cta')
    saida.append(_copia(p))
    return saida


def _copia(p):
    return {k: {kk: (dict(vv) if isinstance(vv, dict) else vv) for kk, vv in v.items()} for k, v in p.items()}


def _laudo_gerado(rnd):
    """Uma arvore de pastas e camadas, com camadas cobertas, invisiveis e pastas aninhadas."""
    ids = rnd.sample(range(1, 1000), rnd.randint(1, 24))  # numero-neutro: ids e tamanho da arvore sinteticos
    camadas = []
    grupos = []
    for k, lid in enumerate(ids):
        pai = rnd.choice(grupos) if grupos and rnd.random() < 0.6 else None  # numero-neutro: chance sintetica
        caminho = (pai['caminho_ids'] + [pai['identidade']['layer_id']]) if pai else []
        pid = pai['identidade']['layer_id'] if pai else None
        if rnd.random() < 0.25:  # numero-neutro: chance sintetica
            c = _camada(lid, 'pasta %d' % k, 'grupo', pid, caminho, coberta=False)
            grupos.append(c)
        else:
            cob = rnd.choice([FORA, ESTRUTURA, 'titulo', None]) if rnd.random() < 0.3 else False  # numero-neutro: chance
            c = _camada(lid, 'camada %d' % k, rnd.choice(['pixel', 'texto']), pid, caminho, coberta=cob,
                        visivel=rnd.random() < 0.9)  # numero-neutro: chance sintetica
        camadas.append(c)
    return _laudo(camadas)


def _dados_gerados(rnd, laudo):
    o = tf.opcoes()
    p = _p2()
    for c in laudo['camadas']:
        lid = str(c['identidade']['layer_id'])
        if rnd.random() < 0.35:  # numero-neutro: chance sintetica
            f = rnd.choice(vf.IDS)
            # o indeterminado com observacao, sem ela, vazio ou so com branco (o do Python e o do JS)
            obs = rnd.choice(['observacao %s' % lid, None, '', ' ', '\x1c', '\ufeff', 'ok\x85']) if f == IND else None
            p['funcoes'][lid] = _f(f, obs)
        if (c['geometria'].get('coberta_no_kv') or {}).get('coberta') and rnd.random() < 0.6:  # numero-neutro
            p['cobertas'][lid] = rnd.choice(o['cobertas'])
        if rnd.random() < 0.2:  # numero-neutro: chance sintetica
            p['design_camadas'][lid] = _design_gerado(rnd, o)
    for f in vf.IDS:
        if rnd.random() < 0.4:  # numero-neutro: chance sintetica
            p['design'][f] = _design_gerado(rnd, o)
    return p


def _design_gerado(rnd, o):
    d = {}
    for campo, opcoes in (('regra', vreg.IDS), ('x', o['ancora_x']), ('y', o['ancora_y'])):
        if rnd.random() < 0.7:  # numero-neutro: chance sintetica
            d[campo] = rnd.choice(opcoes)
    return d


def _casos_de_heranca():
    rede = _laudo_da_rede()
    casos = [('rede %d' % i, rede, d) for i, d in enumerate(_roteiro_da_rede())]
    rnd = random.Random(SEMENTE)
    for i in range(300):  # numero-neutro: quantos casos gerados
        laudo = _laudo_gerado(rnd)
        casos.append(('gerado %d' % i, laudo, _dados_gerados(rnd, laudo)))
    return casos


JS_HERANCA = '''([texto, opcoes, inversa, rotulos, indet, textos, outra]) => JSON.parse(texto).map(c => {
  const E = window.ESPELHO;
  const arvore = {nos: c.nos, por: new Map(c.nos.map(n => [n.camada, n])), opcoes: opcoes};
  const mai = t => t ? t.charAt(0).toUpperCase() + t.slice(1) : t;
  // o rotulo num Map: a funcao de fora da lista nao acha o que todo objeto do JS traz (constructor, toString)
  const rot = new Map(Object.entries(rotulos));
  // o nome do detalhe como a pagina escreve (tela.js nomeDaVista)
  const nomeDaVista = v => v.funcao !== indet ? mai(rot.get(v.funcao)) :
    outra + (arvore.por.get(v.raiz) || {nome: ''}).nome;
  return {
    resolvidas: c.nos.filter(n => n.folha).map(n => [n.camada, E.resolver(n, c.p2, arvore, inversa)]),
    vistas: E.vistasDoDesign(c.p2, arvore, inversa).map(v => [v.chave, v.funcao, v.raiz, v.camadas]),
    pendencias: E.pendenciasP2(c.p2, arvore, inversa, nomeDaVista, textos).map(x => [x.tipo, x.ir, x.texto, x.detalhe])};
})'''


def _heranca_no_js(pg, casos):
    entrada = [{'nos': tf.nos(laudo), 'p2': dados} for _n, laudo, dados in casos]
    # o rascunho vai como texto JSON, como a pagina o recebe do Vapt. O JSON.parse guarda a chave __proto__, que o
    # argumento do Playwright perde
    return pg.evaluate(JS_HERANCA, [json.dumps(entrada), tf.opcoes(), dict(vf.INVERSA_DECISAO_10), dict(vf.ROTULO), IND,
                                    tf.TEXTOS_DAS_PENDENCIAS, tf.OUTRA_FUNCAO])


def _chave(x):
    return 'f' + x['funcao'] if 'funcao' in x else 'c%d' % x['camada']


def _heranca_no_python(laudo, dados):
    nos = tf.nos(laudo)
    res, _erros = tf.resolver(laudo, dados)
    resolvidas = []
    for n in nos:
        if n['folha']:
            r = res.get(n['camada'])
            resolvidas.append([n['camada'], r and {'funcao': r['funcao'], 'por': r['por'], 'raiz': r['raiz']}])
    # as vistas: a ordem e a das pendencias do Design system sem nada escolhido nele
    sem_design = dict(dados, design={}, design_camadas={})
    chaves = []
    for x in tf.pendencias(laudo, sem_design):
        if x['tipo'] == 'regra':
            chaves.append(_chave(x))
    vistas = []
    for k in chaves:
        camadas = [n['camada'] for n in nos if n['folha'] and res.get(n['camada'])
                   and ('c%d' % res[n['camada']]['raiz'] if res[n['camada']]['funcao'] == IND
                        else 'f' + res[n['camada']]['funcao']) == k]
        r = res[camadas[0]]
        vistas.append([k, r['funcao'], r['raiz'], camadas])
    # a lista como o estado a leva (passo_2.pendencias), com o tipo, o alvo, o texto e o detalhe
    pendencias = [[x['tipo'], x['ir'], x['texto'], x['detalhe']] for x in tf.pendencias_na_tela(laudo, dados)]
    assert [[x['tipo'], _ir_no_python(x)] for x in tf.pendencias(laudo, dados)] == [x[:2] for x in pendencias]
    return {'resolvidas': resolvidas, 'vistas': vistas, 'pendencias': pendencias}


def test_heranca_e_pendencias_iguais_ao_motor(espelho):
    casos = _casos_de_heranca()
    no_js = _heranca_no_js(espelho, casos)
    diferentes = [n for (n, laudo, dados), js in zip(casos, no_js) if js != _heranca_no_python(laudo, dados)]
    assert not diferentes, diferentes[:5]
    # os casos gerados passam pelos ramos de verdade: coberta decidida e pendente, pasta, indeterminado e Design system
    tudo = [x for js in no_js for x in js['pendencias']]
    assert {x[0] for x in tudo} == {'funcao', 'coberta', 'observacao', 'regra', 'ancora'}
    resolvidas = [r for js in no_js for _c, r in js['resolvidas'] if r]
    assert {r['por'] for r in resolvidas} == {'camada', 'grupo', 'decisao_10'}
    assert any(r['funcao'] == IND for r in resolvidas)


def test_rede_do_passo_2_tem_os_itens_da_foto(espelho):
    """A rede do passo 1 viu estes itens na pagina; o bloco da o mesmo, sem servidor."""
    rede = _laudo_da_rede()
    roteiro = _roteiro_da_rede()
    js = _heranca_no_js(espelho, [('rede', rede, roteiro[3])])[0]
    assert [(x[2], x[3]) for x in js['pendencias']] == [
        ('Escolha a função da camada.', 'solto-sintetico'), ('Escolha a função da camada.', amat.NOME_APOIO),
        ('Escolha a função da camada.', 'fundo-sintetico'),
        ('Escolha a regra de escala.', 'Outra função: quadrado-sintetico'),
        ('Escolha a âncora.', 'Outra função: quadrado-sintetico'),
        ('Escolha a regra de escala.', 'Título'), ('Escolha a âncora.', 'Título')]
    assert _heranca_no_js(espelho, [('rede', rede, roteiro[6])])[0]['pendencias'] == []


# funcoes que a lista do passo 2 nao tem: um nome inventado, a caixa trocada, o vazio, o espaco a mais e os nomes que
# todo objeto do JS ja traz
FORA_DA_LISTA = ['inventada', 'Titulo', 'FUNDO', '', ' titulo', 'fora_da_peca ', 'constructor', 'toString',
                 '__proto__', 'hasOwnProperty']


def _ir_no_python(x):
    if x['tipo'] in ('funcao', 'coberta', 'observacao'):
        return {'passo': 'funcoes', 'camada': x['camada']}
    return {'passo': 'design', 'chave': _chave(x)}


def test_geometria_de_funcao_fora_da_lista_igual_ao_motor(espelho):
    """O motor pede regra e ancora a toda funcao fora de SEM_GEOMETRIA (vapt.tela.funcoes.pendencias), mesmo a que a
    lista nao tem. O bloco, sem a funcao em opcoes.funcoes, pede tambem."""
    o = tf.opcoes()
    assert not set(FORA_DA_LISTA) & {x['id'] for x in o['funcoes']}
    fs = [x['id'] for x in o['funcoes']] + FORA_DA_LISTA
    js = espelho.evaluate('([fs, o]) => fs.map(f => window.ESPELHO.geometria(f, o))', [fs, o])
    assert js == [f not in mb.SEM_GEOMETRIA for f in fs]
    assert js[len(o['funcoes']):] == [True] * len(FORA_DA_LISTA)
    # a heranca inteira: a pasta com a funcao de fora, sem e com o Design system dela
    rede = _laudo_da_rede()
    for f in FORA_DA_LISTA:
        sem = _p2(funcoes={'2': _f(f)})
        com = _p2(funcoes={'2': _f(f)}, design={f: dict(zip(('regra', 'x', 'y'), afot.DESIGN['titulo']))})
        js_sem, js_com = _heranca_no_js(espelho, [('sem', rede, sem), ('com', rede, com)])
        assert js_com == _heranca_no_python(rede, com), f
        # sem o Design system, o nome do detalhe sai do rotulo, que a funcao de fora nao tem: so o tipo e o destino
        py_sem = [[x['tipo'], _ir_no_python(x)] for x in tf.pendencias(rede, sem)]
        assert [x[:2] for x in js_sem['pendencias']] == py_sem, f
        assert ['regra', {'passo': 'design', 'chave': 'f' + f}] in py_sem, f


# a observacao que o motor ve vazia (o strip do Python) e a que ele ve escrita: o trim do JS tira o U+FEFF e deixa o
# U+0085 e o U+001C a U+001F, ao contrario do Python
SO_BRANCO = [None, '', '  ', '\t\n', '\x85', '\x1c', '\x1f', '\u2028', '\u3000', '\xa0']
ESCRITA = ['selo', '\ufeff', ' x ', '\x85x']


def test_indeterminado_sem_observacao_fica_e_pede_a_observacao(espelho):
    """A camada ou a pasta com indeterminado sem observacao fica indeterminada (nao volta a herdar da pasta) e a falta
    da observacao e um item do passo 2, no motor e no bloco, com o mesmo texto e o mesmo alvo. Com a observacao
    escrita, o item sai."""
    laudo = _laudo_da_rede()
    casos = []
    for obs in SO_BRANCO + ESCRITA:
        # a camada de dentro da pasta com titulo, e a propria pasta
        casos.append(('camada %r' % obs, laudo, _p2(funcoes={'2': _f('titulo'), '3': _f(IND, obs)})))
        casos.append(('pasta %r' % obs, laudo, _p2(funcoes={'2': _f(IND, obs)})))
    no_js = _heranca_no_js(espelho, casos)
    for (nome, laudo_, dados), js in zip(casos, no_js):
        assert js == _heranca_no_python(laudo_, dados), nome
    for k, obs in enumerate(SO_BRANCO + ESCRITA):
        camada, pasta = no_js[2 * k], no_js[2 * k + 1]
        # a camada 3 fica indeterminada, e as de dentro da pasta herdam o indeterminado dela
        assert {c: r['funcao'] for c, r in camada['resolvidas'] if r}[3] == IND
        assert {c: r['funcao'] for c, r in pasta['resolvidas'] if r}[4] == IND
        pede = [x for x in camada['pendencias'] + pasta['pendencias'] if x[0] == 'observacao']
        if obs in SO_BRANCO:
            assert pede == [['observacao', {'passo': 'funcoes', 'camada': 3}, 'Escreva a observação.',
                             amat.NOME_IMG],
                            ['observacao', {'passo': 'funcoes', 'camada': 2}, 'Escreva a observação.',
                             amat.NOME_FORM]], obs
        else:
            assert pede == [], obs


def test_observacao_limpa_igual_ao_strip_do_python(espelho):
    """O campo da observacao grava e avisa pela regra de brancos do motor (observacaoLimpa): o que o bloco tira das
    pontas e o que o strip do Python tira. Assim o aviso do campo e o item do passo 2 dizem o mesmo."""
    textos = SO_BRANCO + ESCRITA + ['\x85selo\x1c', '\ufeffselo\ufeff', ' \u2028 a b \u3000', 'x\x85\xa0']
    no_js = espelho.evaluate('ts => ts.map(t => window.ESPELHO.observacaoLimpa(t))', textos)
    assert no_js == [(t or '').strip() for t in textos]


# ------------------------------------------------------------------ geometria ao vivo
IDS = ('el-a', 'el-b', 'el-c', 'el-d')


def _fator(rnd):
    return math.exp(rnd.uniform(math.log(0.2), math.log(5.0)))  # numero-neutro: faixa sintetica dos fatores


def _edicoes_soltas(rnd):
    """Edicoes sem o limite da pagina: so a conta do tamanho."""
    eds = []
    for _ in range(rnd.randint(0, 12)):  # numero-neutro: tamanho sintetico da lista
        acao = rnd.choice(['escalar', 'escalar', 'esticar', 'apagar', 'caixa', 'mover'])
        el = rnd.choice(IDS)
        if acao == 'escalar':
            e = {'acao': acao, 'elemento': el, 'fator': round(_fator(rnd), 6)}  # numero-neutro: casas da fracao
            if rnd.random() < 0.4:  # numero-neutro: chance sintetica
                e['elementos'] = [el] + rnd.sample([x for x in IDS if x != el], rnd.randint(1, 3))
        elif acao == 'esticar':
            e = {'acao': acao, 'elemento': el, 'fator_x': round(_fator(rnd), 6), 'fator_y': round(_fator(rnd), 6)}
        elif acao == 'mover':
            e = {'acao': acao, 'elemento': el, 'dx': 3, 'dy': -2}  # numero-neutro: deslocamento sintetico
        else:
            e = {'acao': acao, 'elemento': el}
        eds.append(e)
    return eds


def test_tamanho_por_igual_e_por_eixo_iguais_ao_motor(espelho):
    rnd = random.Random(SEMENTE)
    casos = [_edicoes_soltas(rnd) for _ in range(400)]  # numero-neutro: quantos casos gerados
    no_js = espelho.evaluate('([casos, ids]) => casos.map(eds => ids.map(id => '
                             '[window.ESPELHO.tamanhoDe(id, eds), window.ESPELHO.tamanhoXY(id, eds)]))', [casos, IDS])
    diferentes = []
    for eds, js in zip(casos, no_js):
        por_igual, por_eixo = edicao.escalas(eds), edicao.escalas_xy(eds)
        py = [[por_igual.get(i, 1.0), list(por_eixo.get(i, (1.0, 1.0)))] for i in IDS]
        if js != py:
            diferentes.append((eds, js, py))
    assert not diferentes, diferentes[:3]
    assert sum(any(x[0] != 1 for x in js) for js in no_js) > 250  # numero-neutro: os casos escalam de verdade


# a pagina grava o fator pelas setas e pelos botoes (escalarPor), pelo arraste do canto (o piso do arraste e depois
# escalarPor) e pela barrinha (esticarPor): o fator dentro da faixa, com as casas da fracao
JS_GRAVAR = '''([passos, lim, k]) => {
  const E = window.ESPELHO;
  const eds = [];
  const faixas = [];
  passos.forEach(p => {
    if (p.acao === 'apagar') { eds.push({acao: 'apagar', elemento: p.ids[0]}); return; }
    if (p.acao === 'esticar') {
      const id = p.ids[0];
      const x = E.naFaixa(E.faixaDoEixo(id, 0, eds, lim), p.kx);
      const y = E.naFaixa(E.faixaDoEixo(id, 1, eds, lim), p.ky);
      if (Math.abs(x - 1) <= k.igual && Math.abs(y - 1) <= k.igual) return;
      eds.push({acao: 'esticar', elemento: id, fator_x: E.fracao(x, k.casas), fator_y: E.fracao(y, k.casas)});
      return;
    }
    const faixa = E.faixaDoFator(p.ids, eds, lim);
    faixas.push([eds.length, p.ids, faixa]);
    const bruto = p.acao === 'arraste' ? E.naFaixa(faixa, p.fator, k.piso) : p.fator;
    const f = E.naFaixa(faixa, bruto);
    if (Math.abs(f - 1) <= k.igual) return;
    const e = {acao: 'escalar', elemento: p.ids[0], fator: E.fracao(f, k.casas)};
    if (p.ids.length > 1) e.elementos = p.ids;
    eds.push(e);
  });
  return {edicoes: eds, faixas: faixas};
}'''


def _constantes_da_pagina():
    return {'igual': _constante('FATOR_IGUAL'), 'casas': _constante('CASAS_FRACAO'), 'piso': _constante('ESCALA_MIN')}


def _passos_gerados(rnd):
    tecla = _constante('FATOR_TECLA')
    passos = []
    for _ in range(rnd.randint(1, 30)):  # numero-neutro: tamanho sintetico do roteiro
        acao = rnd.choice(['tecla', 'tecla', 'botao', 'arraste', 'esticar', 'apagar'])
        el = rnd.choice(IDS)
        ids = [el] + (rnd.sample([x for x in IDS if x != el], rnd.randint(1, 2))
                      if acao != 'esticar' and acao != 'apagar' and rnd.random() < 0.3 else [])  # numero-neutro
        if acao == 'tecla':
            fator = tecla if rnd.random() < 0.5 else 1 / tecla  # numero-neutro: + ou -
        else:
            # o fator alem do limite tambem: a pagina para na borda
            fator = math.exp(rnd.uniform(math.log(0.01), math.log(100.0)))  # numero-neutro: faixa sintetica
        passos.append({'acao': 'escalar' if acao in ('tecla', 'botao') else acao, 'ids': ids, 'fator': fator,
                       'kx': _fator(rnd) ** 2, 'ky': _fator(rnd) ** 2})
    return passos


def test_o_que_a_pagina_grava_o_motor_aceita_e_a_borda_da_faixa_e_a_do_motor(espelho):
    rnd = random.Random(SEMENTE)
    lim = list(edicao.limites_da_escala())
    folga = edicao.FOLGA_ESCALA
    k = _constantes_da_pagina()
    recusadas, bordas_erradas, na_borda = [], [], 0
    for _ in range(150):  # numero-neutro: quantos roteiros gerados
        r = espelho.evaluate(JS_GRAVAR, [_passos_gerados(rnd), lim, k])
        eds = r['edicoes']
        if edicao.escala_fora(eds):
            recusadas.append(eds)
        # a borda: o fator na faixa passa; um pouco alem dela, o motor recusa
        for n, ids, (fmin, fmax) in r['faixas']:
            antes = eds[:n]
            for f, fora in ((fmax, False), (fmin, False), (fmax * (1 + 3 * folga), True),
                            (fmin * (1 - 3 * folga), True)):  # numero-neutro: tres folgas alem da borda
                e = {'acao': 'escalar', 'elemento': ids[0], 'fator': f}
                if len(ids) > 1:
                    e['elementos'] = ids
                if bool(set(edicao.escala_fora(antes + [e])) & set(ids)) != fora:
                    bordas_erradas.append((antes, e, fora))
            na_borda += any(abs(f - 1) <= k['igual'] for f in (fmin, fmax))
    assert not recusadas, recusadas[:2]
    assert not bordas_erradas, bordas_erradas[:2]
    assert na_borda > 10  # numero-neutro: os roteiros chegam ao limite do tamanho


def test_borda_do_eixo_e_a_do_motor(espelho):
    rnd = random.Random(SEMENTE)
    lim = list(edicao.limites_da_escala())
    folga = edicao.FOLGA_ESCALA
    erradas = []
    for _ in range(200):  # numero-neutro: quantos casos gerados
        eds = espelho.evaluate(JS_GRAVAR, [_passos_gerados(rnd), lim, _constantes_da_pagina()])['edicoes']
        el = rnd.choice(IDS)
        faixas = espelho.evaluate('([el, eds, lim]) => [0, 1].map(i => window.ESPELHO.faixaDoEixo(el, i, eds, lim))',
                                  [el, eds, lim])
        for eixo, (fmin, fmax) in enumerate(faixas):
            for f, fora in ((fmax, False), (fmin, False), (fmax * (1 + 3 * folga), True),
                            (fmin * (1 - 3 * folga), True)):  # numero-neutro: tres folgas alem da borda
                e = {'acao': 'esticar', 'elemento': el, 'fator_x': f if eixo == 0 else 1.0,
                     'fator_y': f if eixo == 1 else 1.0}
                if (el in edicao.escala_fora(eds + [e])) != fora:
                    erradas.append((eds, e, fora))
    assert not erradas, erradas[:2]


@pytest.mark.xfail(strict=True, reason=(
    'Diferenca conhecida, deixada como esta: o arraste do canto tem o piso ESCALA_MIN, que so a pagina tem. Com '
    'o elemento acima de escala_min / ESCALA_MIN do tamanho, um arraste so nao chega ao menor tamanho que o motor '
    'aceita; as setas e o campo chegam.'))
def test_arraste_chega_ao_menor_tamanho_que_o_motor_aceita(espelho):
    lim = list(edicao.limites_da_escala())
    k = _constantes_da_pagina()
    # o elemento no maior tamanho, e um arraste do canto ate o fim
    passos = [{'acao': 'escalar', 'ids': ['el-a'], 'fator': lim[1]}, {'acao': 'arraste', 'ids': ['el-a'], 'fator': 0}]
    eds = espelho.evaluate(JS_GRAVAR, [passos, lim, k])['edicoes']
    menor = edicao.escalas(eds)['el-a']
    assert not edicao.escala_fora(eds)
    assert menor == pytest.approx(lim[0], rel=edicao.FOLGA_ESCALA)


# ------------------------------------------------------------------ a fracao gravada
def _valores_da_fracao(rnd):
    """Os fatores do tamanho, os deslocamentos em fracao do lado e a soma de dois deslocamentos ja gravados, como a
    pagina junta duas setas seguidas."""
    valores = []
    for _ in range(2000):  # numero-neutro: quantos valores gerados
        valores.append(math.exp(rnd.uniform(math.log(0.01), math.log(100.0))))  # numero-neutro: faixa sintetica
        valores.append(rnd.uniform(-2.0, 2.0))  # numero-neutro: faixa sintetica do deslocamento
        valores.append(round(rnd.uniform(-1.0, 1.0), 6) + round(rnd.uniform(-1.0, 1.0), 6))  # numero-neutro: idem
    return valores


def test_fracao_igual_ao_arredondamento_do_motor(espelho):
    """A pagina grava o fator e o deslocamento pela fracao do bloco. O motor arredonda a fracao com o round do Python
    (a caixa copiada, vapt.derivacao.proposta.CASAS_FRACAO) e conta o fator da pagina em 6 casas
    (vapt.tela.edicao.FOLGA_ESCALA). As duas contas dao o mesmo numero, nas casas da pagina e nas da copia."""
    casas_da_pagina = _constante('CASAS_FRACAO')
    digitos = round(math.log10(casas_da_pagina))
    assert 10 ** digitos == casas_da_pagina  # numero-neutro: a base das casas
    valores = _valores_da_fracao(random.Random(SEMENTE))
    for d in (digitos, proposta.CASAS_FRACAO):
        js = espelho.evaluate('([vs, c]) => vs.map(v => window.ESPELHO.fracao(v, c))',
                              [valores, 10 ** d])  # numero-neutro: a base das casas
        diferentes = [(v, a, round(v, d)) for v, a in zip(valores, js) if a != round(v, d)]
        assert not diferentes, (d, diferentes[:5])
        # os valores perdem casas de verdade
        assert sum(a != v for v, a in zip(valores, js)) > len(valores) // 2, d  # numero-neutro: mais da metade


# ------------------------------------------------------------------ leitor dos formatos digitados
# os da rede (test_tela_foto_dos_digitados e test_formatos_digitados) e os pedidos no plano
CASOS_DE_TEXTO = [
    '640x320', '1080x1920, 300x600', '1080 x 1920; 300×600', '1080X1920\n300*600', '1080x1920px',
    '  1080 px x 1920 px ,\r\n', '640x320, , 300x600;', '', ' , ;\n', '1080', 'abc', '1080.5x1920', '0x600', '8x8',
    '20000x100', '1080x1920, 1080 x 1920', '1080x1920, abc', 'x' * 2001, '١٠x20', '1.080 x 1.920',
    '1.080x1.920, 300x600', '10.000x1.000', '1.08x1920', '1.0800x600',
    # emoji, espaco duro, tab e PX
    '1080x1920 \U0001F600', '\U0001F600', '\U0001F600x600', '1080 x 1920', ' 1080x1920 ',
    '1080\tx\t1920', '\t300x600\t', '1080PXx1920PX', '1080 Px X 1920 pX', '300PX*600px',
    # o limite do texto com emoji: o motor conta caracteres
    '\U0001F600' * 2000, '\U0001F600' * 2001, '1080x1920,' + '\U0001F600' * 1990, 'x' * 2000,
    # outros brancos e digitos que nao valem
    '1080 x1920', '1080　x　1920', '１０８０x1920', '1080×1920', None, 123,
]
TOKENS = ['1', '0', '9', '16', '300', '600', '1080', '1920', '16384', '16385', '15', '1.080', '10.000', '1.0800',
          '0.5', 'x', 'X', '×', '*', 'px', 'PX', 'Px', ' ', '\t', ' ', ' ', ',', ';', '\n', '\r', '.',
          '\U0001F600', 'ab', '١', '-', '+', 'e3']


def _textos_gerados():
    rnd = random.Random(SEMENTE)
    textos = []
    for _ in range(3000):  # numero-neutro: quantos textos gerados
        textos.append(''.join(rnd.choice(TOKENS) for _ in range(rnd.randint(0, 14))))  # numero-neutro: tamanho
    # uma medida valida colada com as pecas soltas, para os ramos repetido, pequeno e grande
    for _ in range(500):  # numero-neutro: quantos textos gerados
        partes = ['%sx%s' % (rnd.choice(['16', '300', '1080', '15', '16384', '16385', '1.080']),
                             rnd.choice(['16', '600', '1920', '1.920', '16385'])) for _ in range(rnd.randint(1, 6))]
        textos.append(rnd.choice([', ', ';', '\n', '\r\n', ' ,\t']).join(partes))
    return textos


def _leitor_no_python(textos, r):
    saida = []
    for t in textos:
        medidas, erros = dg.interpretar(t, r)
        saida.append({'medidas': [list(m) for m in medidas], 'erros': erros})
    return saida


def test_leitor_dos_formatos_igual_ao_motor(espelho):
    r = dg.regras()
    textos = CASOS_DE_TEXTO + _textos_gerados()
    no_js = espelho.evaluate('([textos, r]) => textos.map(t => window.ESPELHO.interpretarFormatos(t, r))', [textos, r])
    diferentes = [(t, js, py) for t, js, py in zip(textos, no_js, _leitor_no_python(textos, r)) if js != py]
    assert not diferentes, diferentes[:5]
    codigos = {e['codigo'] for x in no_js for e in x['erros']}
    assert codigos == {'vazio', 'texto_longo', 'nao_inteiro', 'nao_entendido', 'pequeno', 'grande',
                       'repetido_no_texto'}, codigos
    assert sum(bool(x['medidas']) for x in no_js) > 400  # numero-neutro: os textos tem medidas de verdade


def test_limite_do_texto_conta_caracteres_como_o_motor(espelho):
    """O emoji conta um caractere, como o len do motor. O length do JS conta dois, por isso o bloco conta com
    Array.from."""
    r = dg.regras()
    no_limite = '1080x1920,' + '\U0001F600' * (r['texto_max'] - len('1080x1920,'))
    alem = no_limite + '\U0001F600'
    assert len(no_limite) == r['texto_max'] and len(no_limite.encode('utf-16-le')) // 2 > r['texto_max']
    js = espelho.evaluate('([ts, r]) => ts.map(t => window.ESPELHO.interpretarFormatos(t, r))', [[no_limite, alem], r])
    assert js == _leitor_no_python([no_limite, alem], r)
    assert js[0]['medidas'] == [[1080, 1920]] and [e['codigo'] for e in js[1]['erros']] == ['texto_longo']


@pytest.mark.xfail(strict=True, reason=(
    'Diferenca conhecida, deixada como esta: o numero acima de 2^53 perde digitos no Number do JS, e '
    'o int do Python fica exato. Os dois recusam com grande, mas a frase traz numeros diferentes.'))
def test_numero_enorme_igual_ao_motor(espelho):
    r = dg.regras()
    textos = ['99999999999999999999x600']
    js = espelho.evaluate('([ts, r]) => ts.map(t => window.ESPELHO.interpretarFormatos(t, r))', [textos, r])
    assert js == _leitor_no_python(textos, r)


# ------------------------------------------------------------------ o encaixe da linha guia do arraste
def test_as_entradas_do_encaixe_sao_as_declaradas_no_motor():
    """Um lugar so declara as entradas (CHAVES_DO_ENCAIXE): o motor as monta, editar as le e o bloco so le estas."""
    ent = le.entradas_do_encaixe({'a': [0, 0, 1, 1]}, 10, 10)  # numero-neutro: caixa e peca sinteticas
    assert tuple(ent) == le.CHAVES_DO_ENCAIXE
    codigo = re.sub(r'/\*.*?\*/|//[^\n]*', '', _bloco(), flags=re.S)
    assert set(re.findall(r'\bent\.(\w+)', codigo)) == set(le.CHAVES_DO_ENCAIXE)
    args = le.argumentos_do_encaixe(ent, ['a'])
    assert set(args) == set(inspect.signature(le.normalizar).parameters)
    assert ent['tolerancia'] * 10 == le.tolerancia(10, 10)  # numero-neutro: a mesma conta da tolerancia


def test_a_copia_do_gerador_e_a_da_foto_protegida():
    rng = random.Random(aenc.SEMENTE_NORMALIZAR)
    saidas = [ou_erro(le.normalizar, *aenc.entradas_de_normalizar(rng)) for _ in range(aenc.CASOS)]
    assert sha_das_saidas(saidas) == aenc.foto_protegida('normalizar')


def _normalizar_igual(espelho, casos):
    js = espelho.evaluate('cs => cs.map(c => window.ESPELHO.normalizar(c))', [aenc.para_js(*a) for a, _s in casos])
    for i, ((_a, (caixas, alinhados)), j) in enumerate(zip(casos, js)):
        assert sorted(j['caixas']) == sorted(caixas), i
        assert all(j['caixas'][k] == v for k, v in caixas.items()), i  # os mesmos floats, sem folga
        # o valor sai sem as 4 casas no espelho: a linha so desenha
        assert [dict(a, valor=round(a['valor'], 4)) for a in j['alinhados']] == alinhados, i  # numero-neutro: casas do px


def test_normalizar_do_espelho_e_o_do_motor_nos_casos_da_foto(espelho):
    casos = aenc.casos_de_normalizar()
    _normalizar_igual(espelho, casos)
    assert sum(1 for _a, (_c, al) in casos if al) > 300  # numero-neutro: os casos encaixam de fato


def test_normalizar_do_espelho_e_o_do_motor_na_linha_igual(espelho):
    """O par que ja divide uma linha fica, e o mexido na linha do KV com um terceiro nao sai dela: os ramos que o
    gerador da foto nao alcanca."""
    _normalizar_igual(espelho, aenc.casos_de_linha_igual())


def _editar_inteiro(c):
    caixas, eds, W, H, quadros, conteudo, kv, kvt, vis = c['partida']
    return le.editar(caixas, eds + [aenc.mover(c['ids'], c['fx'], c['fy'])], W, H, quadros, (), conteudo, kv, kvt,
                     vis)


def test_a_guia_do_arraste_e_o_encaixe_do_editar(espelho):
    """As entradas que a previa manda, mais o arraste no espelho, dao as linhas que editar encaixa quando o DA solta:
    o eixo, a linha, o elemento que anda, o que fica e o valor. Vale com o KV, o grupo, os presos e o texto editado.
    Com nenhum arrastado no conteudo do motor, o espelho devolve null (a pagina mostra a guia do encaixe leve), e o
    motor de fato nao encaixa nada."""
    casos = aenc.cadeias()
    guias = espelho.evaluate('cs => cs.map(c => window.ESPELHO.guiaDoArraste(c.ent, c.ids, c.fx, c.fy))',
                             [{'ent': aenc.ent_em_json(c['ent']), 'ids': c['ids'], 'fx': c['fx'], 'fy': c['fy']}
                              for c in casos])
    com_encaixe = fora_do_motor = 0
    for i, (c, g) in enumerate(zip(casos, guias)):
        alinhados = _editar_inteiro(c)[4]
        ent = c['ent']
        fora = not any(k in ent['caixas'] and k in ent['conteudo'] for k in c['ids'])
        assert (g is None) == fora, i
        if fora:
            assert not alinhados, i
            fora_do_motor += 1
            continue
        por_eixo = {a['eixo']: a for a in alinhados}
        assert len(por_eixo) == len(alinhados), i  # o grupo encaixa uma vez por eixo
        for eixo in ('x', 'y'):
            a, j = por_eixo.get(eixo), g[eixo]
            assert (a is None) == (j is None), (i, eixo)
            if a is not None:
                assert (a['elementos'], a['linha'], a['valor']) == (j['elementos'], j['linha'],
                                                                    round(j['valor'], 4)), i  # numero-neutro: casas do px
        com_encaixe += bool(alinhados)
    assert com_encaixe > len(casos) // 2  # numero-neutro: a maior parte dos arrastes encaixa
    assert fora_do_motor > 0, 'a cadeia tem arrastes fora do conteudo do motor'


def test_a_guia_desenhada_e_a_do_motor_e_a_leve_no_eixo_sem_encaixe(espelho):
    """No eixo em que o motor encaixa, a linha do motor; no eixo em que ele nao encaixa, o no fica onde o encaixe leve
    o deixou, e a linha e a leve; sem guia do motor (fora do conteudo), so a leve."""
    m = {'valor': 1.5, 'linha': 'esquerda', 'elementos': ['a', 'b']}
    lx, ly = {'d': 0.25, 'valor': 9}, {'d': -0.5, 'valor': 7}
    casos = [(None, {'x': lx, 'y': ly}), (None, {'x': None, 'y': None}),
             ({'x': m, 'y': None}, {'x': lx, 'y': ly}), ({'x': None, 'y': m}, {'x': lx, 'y': None}),
             ({'x': None, 'y': None}, {'x': None, 'y': ly}), ({'x': m, 'y': m}, {'x': lx, 'y': ly})]
    esperado = [{'x': lx, 'y': ly}, {'x': None, 'y': None}, {'x': m, 'y': ly}, {'x': lx, 'y': m},
                {'x': None, 'y': ly}, {'x': m, 'y': m}]
    assert espelho.evaluate('cs => cs.map(c => window.ESPELHO.guiaComLeve(c[0], c[1]))', casos) == esperado


def test_a_guia_do_motor_so_usa_a_previa_das_edicoes_do_rascunho():
    """encaixeDaPrevia so devolve as entradas da previa pronta, sem falha, sem a quebra esperando, sem previa devida,
    da familia e do arquivo do palco. Fora disso a guia e a leve, e nao a de caixas de uma previa velha."""
    js = _js()
    m = re.search(r'\n  function encaixeDaPrevia\(\) \{\n(.*?)\n  \}\n', js, flags=re.S)
    assert m
    corpo = m.group(1)
    for termo in ("raiz.dataset.previa !== 'pronta'", 'ed.previaFalhou', 'ed.esperaQuebra', 'ed.previaDevida',
                  'p.familia === vista.familia', 'p.arquivo_de_edicao === vista.formato', '!p.encaixe'):
        assert termo in corpo, termo


def test_os_presos_nunca_mudam_o_encaixe_do_mover():
    """O espelho roda o mover sem presos: o mover tira do quadro os eixos em que anda, e no eixo parado o motor nao
    encaixa (antes). Aqui, com os presos que editar usa e sem eles, o mesmo resultado."""
    com = 0
    for c in aenc.cadeias():
        _caixas, eds, W, H, _q, _c, _kv, _kvt, _vis = c['partida']
        ed = aenc.mover(c['ids'], c['fx'], c['fy'])
        presos = {(k, i['eixo']) for i in le.intencoes(eds + [ed]) for k in i['elementos']}
        ent = c['ent']
        mex = [k for k in c['ids'] if k in ent['caixas']]
        mov = dict(ent, caixas=dict(ent['caixas']))
        for k in mex:
            b = ent['caixas'][k]
            mov['caixas'][k] = [b[0] + c['fx'] * W, b[1] + c['fy'] * H, b[2] + c['fx'] * W, b[3] + c['fy'] * H]
        antes = {k: ent['caixas'][k] for k in mex}
        g = [mex] if len(mex) > 1 else []
        assert le.normalizar(**le.argumentos_do_encaixe(mov, mex, g, presos, antes)) == \
            le.normalizar(**le.argumentos_do_encaixe(mov, mex, g, (), antes))
        com += any(k in mex for k, _e in presos)
    assert com > 25  # numero-neutro: os presos aparecem nos arrastes de fato
