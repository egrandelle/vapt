# -*- coding: utf-8 -*-
"""M7a, fatia 3: o passo 2 da tela, "Funcoes", e o passo "Design system", com as escolhas do DA no rascunho.

Criterios de pronto cobertos aqui (decisoes-v1.md, 10, rotular por grupo de 29/10, 161, 162 e 167; proposta do M7,
secao 4, fatia a6a; secao 5, criterio 9):
  - nenhum campo tem valor inicial: as opcoes de funcao, regra de escala, ancora e decisao das cobertas saem do esquema
    briefing/1, e o esquema do rascunho aceita exatamente as mesmas; com o rascunho vazio, tudo falta;
  - heranca do motor: a funcao do grupo passa para as camadas de dentro, a da camada vale sobre a do grupo, a camada
    coberta no KV nao herda e pede a decisao do DA (aceitar ou inverter a sugestao da regra da decisao 10);
  - o Design system pede regra e ancora por funcao usada com geometria, e por elemento no indeterminado;
  - indeterminado sem observacao: o rascunho grava, a camada fica indeterminada, a falta da observacao e um item do
    passo 2 e a conferencia do briefing recusa ate o DA escrever;
  - o rascunho grava e devolve as escolhas do passo 2; camada que o laudo nao tem e recusada;
  - a reducao da rotulagem por grupo (112 para 82 decisoes no gabarito; taxonomia-funcoes.md) refeita em dados
    sinteticos com a mesma forma dos tres KVs (plano, agrupado por elemento, grupos misturados): 8, 16 e 58 decisoes
    para 8, 43 e 61 camadas, e as funcoes resolvidas pela heranca do motor iguais as do rotulo camada a camada;
  - no Chromium sem janela: nada marcado no comeco, o grupo passa a funcao e a camada troca, o indeterminado grava e
    pede a observacao, o Design system grava regra e ancora e marca os elementos no KV, o "Faltam N" acompanha e leva ao item,
    a escolha volta ao recarregar, e a rotulagem minima refeita por cliques bate com a do motor.
Tudo sintetico.
"""
import json
import re

import pytest

from apoio.job import RAIZ_PLUGIN  # noqa: E402
from apoio import material as amat
from apoio import pagina as apag
from apoio import sugestao_importar as asim
from apoio import servidor as asrv
from vapt import contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import escala
from vapt.tela import funcoes as tf
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import regras_de_escala as vreg

PROIBIDOS = ('—', '–', 'grupo', 'Grupo', 'decisão 10', '_')


# ------------------------------------------------------------------ laudo sintetico
# fora do contrato laudo/1 de proposito: so as chaves que a arvore do passo 2 le (tela.funcoes), para cada teste
# mostrar o pedaco que confere
def _camada(lid, nome, tipo='pixel', pai=None, caminho=(), coberta=None):
    c = {'identidade': {'layer_id': lid}, 'nome': nome, 'tipo': tipo, 'pai_id': pai, 'caminho_ids': list(caminho),
         'aparencia': {'visivel_efetiva': True}, 'geometria': {'caixa': [0, 0, 10, 10]}}
    if coberta is not None:
        c['geometria']['coberta_no_kv'] = {'coberta': True, 'sugestao_da_regra': {'funcao': coberta}}
    return c


def _laudo(camadas):
    return {'documento': {'largura': 100, 'altura': 100, 'quadros': []}, 'camadas': camadas}  # numero-neutro: medida sintetica


def laudo_pequeno():
    """fundo; grupo do titulo com texto, linha e uma camada coberta (sugestao estrutura); logo; texto solto."""
    return _laudo([_camada(1, 'fundo'), _camada(10, 'titulo', 'grupo'),
                   _camada(11, 'texto do titulo', 'texto', 10, [10]), _camada(12, 'linha', 'pixel', 10, [10]),
                   _camada(13, 'coberta', 'pixel', 10, [10], coberta='estrutura'), _camada(20, 'logo'),
                   _camada(40, 'apoio', 'texto')])


def _f(funcao, obs=None):
    return {'funcao': funcao, 'observacao': obs}


def _inline(no):
    """O no do esquema com o $ref URN trocado pelas chaves do no citado (0.25.0: vocabulario-1.json e edicao-1.json),
    na posicao do $ref. Um no sem $ref URN volta como esta."""
    ref = no.get('$ref', '') if isinstance(no, dict) else ''
    if not ref.startswith('urn:vapt:schema:'):
        return no
    base, _, ponteiro = ref.partition('#')
    nome, versao = base[len('urn:vapt:schema:'):].rsplit(':', 1)
    alvo = contratos.carregar_esquema('%s/%s' % (nome, versao))
    for parte in [p for p in ponteiro.split('/') if p]:
        alvo = alvo[parte.replace('~1', '/').replace('~0', '~')]
    saida = {}
    for k, v in no.items():
        if k == '$ref':
            saida.update(_inline(alvo))
        else:
            saida[k] = v
    return saida


# ------------------------------------------------------------------ opcoes do esquema, sem valor inicial
def test_opcoes_saem_do_esquema_do_briefing():
    # 0.25.0: as funcoes e as regras saem dos donos (vapt.vocabulario); o esquema as cita por $ref
    esq = contratos.carregar_esquema('briefing/1')
    o = tf.opcoes()
    assert [f['id'] for f in o['funcoes']] == list(vf.IDS) == _inline(esq['$defs']['funcao'])['enum']
    assert o['regras'] == list(vreg.IDS) == _inline(esq['$defs']['regra'])['enum']
    assert set(o['regras']) == set(escala.REGRAS)
    assert {f['id']: f['classe'] for f in o['funcoes']} == vf.CLASSE
    assert o['ancora_x'] == ['esquerda', 'centro', 'direita'] and o['ancora_y'] == ['topo', 'meio', 'base']
    assert o['cobertas'] == ['aceita', 'inverte']
    # 0.15.0: o empate das margens da ancora sugerida pelo KV e o limite da familia no motor
    from vapt import limites
    assert o['ancora_empate'] == limites.valor('derivacao.alinhamento_intencao_tolerancia')
    # 0.32.0: a folga da sangria do desenho das regras e a do motor
    assert o['sangria_tolerancia'] == limites.valor('derivacao.enquadramento_tolerancia_px')
    assert o['escala_conteudo_forte'] == limites.valor('derivacao.escala_conteudo_forte_da_regra')
    sem = {f['id'] for f in o['funcoes'] if not f['geometria']}
    assert sem == set(mb.SEM_GEOMETRIA)


def test_esquema_do_rascunho_aceita_exatamente_as_opcoes_do_briefing():
    o = tf.opcoes()
    r = contratos.carregar_esquema(tr.ESQUEMA)
    defs = r['$defs']
    assert _inline(defs['funcao'])['enum'] == [f['id'] for f in o['funcoes']]
    assert _inline(defs['regra'])['enum'] == o['regras']
    assert defs['ancora_x']['enum'] == o['ancora_x'] and defs['ancora_y']['enum'] == o['ancora_y']
    assert r['properties']['cobertas']['additionalProperties']['enum'] == o['cobertas']
    # nenhum campo do passo 2 tem valor padrao no esquema
    assert 'default' not in json.dumps(r)


def test_rascunho_vazio_nada_tem_valor_e_tudo_falta():
    laudo = laudo_pequeno()
    p = tf.pendencias(laudo, {})
    assert p == [{'tipo': 'funcao', 'camada': 40}, {'tipo': 'funcao', 'camada': 20},
                 {'tipo': 'coberta', 'camada': 13}, {'tipo': 'funcao', 'camada': 12},
                 {'tipo': 'funcao', 'camada': 11}, {'tipo': 'funcao', 'camada': 1}]
    nos = tf.nos(laudo)
    assert [n['camada'] for n in nos] == [40, 20, 10, 13, 12, 11, 1]
    assert {n['camada'] for n in nos if not n['folha']} == {10}
    assert next(n for n in nos if n['camada'] == 13)['coberta'] == {'sugestao': 'estrutura'}
    assert all(set(n) == {'camada', 'nome', 'tipo', 'pai', 'nivel', 'folha', 'coberta'} for n in nos)


# ------------------------------------------------------------------ heranca
def test_funcao_do_grupo_passa_para_dentro_e_a_camada_troca():
    laudo = laudo_pequeno()
    dados = {'funcoes': {'10': _f('titulo'), '12': _f('grafismo')}}
    res, _e = tf.resolver(laudo, dados)
    assert res[11]['funcao'] == 'titulo' and res[11]['por'] == 'grupo' and res[11]['raiz'] == 10
    assert res[12]['funcao'] == 'grafismo' and res[12]['por'] == 'camada'
    assert 13 not in res  # a coberta nao herda do grupo
    tipos = [(x['tipo'], x.get('camada')) for x in tf.pendencias(laudo, dados) if x['tipo'] in ('funcao', 'coberta')]
    assert tipos == [('funcao', 40), ('funcao', 20), ('coberta', 13), ('funcao', 1)]


@pytest.mark.parametrize('decisao, funcao', [('aceita', 'estrutura'), ('inverte', 'fora_da_peca')])
def test_coberta_aceita_ou_inverte_a_sugestao(decisao, funcao):
    laudo = laudo_pequeno()
    res, _e = tf.resolver(laudo, {'cobertas': {'13': decisao}})
    assert res[13]['funcao'] == funcao and res[13]['por'] == 'decisao_10'


def test_design_pede_regra_e_ancora_por_funcao_e_por_elemento_indeterminado():
    laudo = laudo_pequeno()
    dados = {'funcoes': {'1': _f('fundo'), '10': _f('titulo'), '20': _f('indeterminado', 'selo da campanha'),
                         '40': _f('fora_da_peca')},
             'cobertas': {'13': 'aceita'}}
    faltam = [x for x in tf.pendencias(laudo, dados)]
    assert faltam == [{'tipo': 'regra', 'camada': 20}, {'tipo': 'ancora', 'camada': 20},
                      {'tipo': 'regra', 'funcao': 'titulo'}, {'tipo': 'ancora', 'funcao': 'titulo'},
                      {'tipo': 'regra', 'funcao': 'fundo'}, {'tipo': 'ancora', 'funcao': 'fundo'}]
    dados['design'] = {'titulo': {'regra': 'largura', 'x': 'esquerda', 'y': 'topo'},
                       'fundo': {'regra': 'cover', 'x': 'centro', 'y': None}}
    dados['design_camadas'] = {'20': {'regra': 'constante', 'x': 'direita', 'y': 'base'}}
    assert tf.pendencias(laudo, dados) == [{'tipo': 'ancora', 'funcao': 'fundo'}]
    b = tf.briefing_parcial(dados)
    assert mb.regras_por_funcao(b) == {'titulo': 'largura', 'fundo': 'cover'}
    assert mb.regras_indeterminado(b) == {20: 'constante'}
    assert mb.ancora_do_elemento(b, 20, 'indeterminado') == ('direita', 'base')
    assert mb.ancora_do_elemento(b, 10, 'titulo') == ('esquerda', 'topo')


# ------------------------------------------------------------------ indeterminado pede observacao
@pytest.mark.parametrize('obs', [None, '', '   ', '\x85'])
def test_indeterminado_sem_observacao_grava_e_vira_pendencia(obs):
    laudo = laudo_pequeno()
    dados = {'funcoes': {'20': _f('indeterminado', obs)}}
    assert tf.conferir(dados, laudo) == []
    # a camada fica indeterminada, e a falta da observacao e um item do passo 2, antes do Design system dela
    assert tf.resolver(laudo, dados)[0][20]['funcao'] == 'indeterminado'
    pend = tf.pendencias(laudo, dados)
    assert {'tipo': 'observacao', 'camada': 20} in pend
    assert [x['tipo'] for x in pend if x.get('camada') == 20] == ['observacao', 'regra', 'ancora']
    item = [x for x in tf.pendencias_na_tela(laudo, dados) if x['tipo'] == 'observacao']
    assert item == [{'tipo': 'observacao', 'texto': 'Escreva a observação.', 'detalhe': 'logo',
                     'ir': {'passo': 'funcoes', 'camada': 20}}]
    # a conferencia do briefing recusa ate o DA escrever
    b = tf.briefing_parcial(dados)
    _r, erros, _i = mb.resolver(laudo, b)
    assert 'indeterminado_sem_observacao' in [e['codigo'] for e in erros]
    com = {'funcoes': {'20': _f('indeterminado', 'selo')}}
    assert 'observacao' not in [x['tipo'] for x in tf.pendencias(laudo, com)]
    assert 'indeterminado_sem_observacao' not in [e['codigo'] for e in mb.resolver(laudo, tf.briefing_parcial(com))[1]]


def _laudo_com_pranchetas():
    """Duas pranchetas: o fundo um na q1; o fundo dois e a pasta com o selo na q2; o texto comum fora das duas."""
    camadas = [dict(_camada(1, 'fundo um'), quadro='q1'), dict(_camada(2, 'fundo dois'), quadro='q2'),
               dict(_camada(30, 'pasta dois', 'grupo'), quadro='q2'),
               dict(_camada(31, 'selo', 'pixel', 30, [30]), quadro='q2'), _camada(40, 'apoio', 'texto')]
    laudo = _laudo(camadas)
    laudo['documento']['quadros'] = [{'id': 'q1'}, {'id': 'q2'}]
    return laudo


def _por_camada(laudo, dados, quadro):
    """(itens por camada da lista do passo 2, erros por camada da heranca do motor), como pares (tipo, camada)."""
    _r, erros = tf.resolver(laudo, dados, quadro)
    dos_erros = {(tf.TIPO_DO_ERRO[e['codigo']], e['medidas']['layer_id']) for e in erros if e['codigo'] in tf.TIPO_DO_ERRO}
    da_lista = {(x['tipo'], x['camada']) for x in tf.pendencias(laudo, dados, quadro) if 'camada' in x
                and x['tipo'] in tf.TIPO_DO_ERRO.values()}
    return da_lista, dos_erros


def test_indeterminado_de_outra_prancheta_nao_cobra_nem_trava():
    """O DA marca indeterminado sem observacao numa camada e numa pasta da q2 e depois troca para a q1. A escolha fica
    guardada e nao pede nada: a conferencia do briefing nao recusa o que a lista do passo 2 nao mostra. Na q2, as
    duas cobram, na lista e na conferencia."""
    laudo = _laudo_com_pranchetas()
    dados = {'funcoes': {'1': _f('fundo'), '2': _f('indeterminado'), '30': _f('indeterminado', '  '),
                         '40': _f('texto_de_apoio')}}
    assert tf.conferir(dados, laudo) == []
    da_lista, dos_erros = _por_camada(laudo, dados, 'q1')
    assert da_lista == dos_erros == set()
    b = tf.briefing_parcial(dados, 'q1')
    assert 'indeterminado_sem_observacao' not in [e['codigo'] for e in mb.resolver(laudo, b)[1]]
    da_lista, dos_erros = _por_camada(laudo, dados, 'q2')
    assert da_lista == dos_erros == {('observacao', 2), ('observacao', 30)}


def _laudo_com_pranchetas_gerado(rnd):
    """Pastas e camadas soltas em duas pranchetas, algumas comuns e algumas invisiveis."""
    camadas, grupos = [], []
    for k, lid in enumerate(rnd.sample(range(1, 500), rnd.randint(1, 16))):  # numero-neutro: ids e tamanho sinteticos
        pai = rnd.choice(grupos) if grupos and rnd.random() < 0.5 else None  # numero-neutro: chance sintetica
        caminho = (pai['caminho_ids'] + [pai['identidade']['layer_id']]) if pai else []
        quadro = pai.get('quadro') if pai else rnd.choice(['q1', 'q2', None])
        grupo = rnd.random() < 0.3  # numero-neutro: chance sintetica
        c = dict(_camada(lid, 'c%d' % k, 'grupo' if grupo else 'pixel', pai and pai['identidade']['layer_id'], caminho,
                         coberta=rnd.choice([None, None, None, 'fora_da_peca'])), quadro=quadro)
        c['aparencia']['visivel_efetiva'] = rnd.random() < 0.85  # numero-neutro: chance sintetica
        (grupos if grupo else []).append(c)
        camadas.append(c)
    laudo = _laudo(camadas)
    laudo['documento']['quadros'] = [{'id': 'q1'}, {'id': 'q2'}]
    dados = {'funcoes': {}, 'cobertas': {}}
    for c in camadas:
        if rnd.random() < 0.5:  # numero-neutro: chance sintetica
            f = rnd.choice(['indeterminado', 'indeterminado', 'fundo', 'titulo'])
            dados['funcoes'][str(c['identidade']['layer_id'])] = _f(f, rnd.choice([None, ' ', 'selo']))
    return laudo, dados


def test_todo_erro_de_camada_da_heranca_esta_na_lista_do_passo_2():
    """A conferencia do briefing so recusa por camada o que a lista do passo 2 mostra, em qualquer prancheta: nenhum
    erro de camada fica fora da arvore, onde o DA nao o acharia."""
    import random
    rnd = random.Random(20261210)  # numero-neutro: semente sintetica
    vistos = set()
    for _ in range(300):  # numero-neutro: quantos casos gerados
        laudo, dados = _laudo_com_pranchetas_gerado(rnd)
        for quadro in ('q1', 'q2'):
            da_lista, dos_erros = _por_camada(laudo, dados, quadro)
            assert da_lista == dos_erros, (quadro, dados)
            vistos |= {t for t, _c in dos_erros}
    assert vistos == {'funcao', 'coberta', 'observacao'}


def test_conferir_recusa_camada_que_o_laudo_nao_tem_e_coberta_sem_cobertura():
    laudo = laudo_pequeno()
    assert tf.conferir({'funcoes': {'999': _f('fundo')}}, laudo) == ['camada_inexistente']
    assert tf.conferir({'cobertas': {'11': 'aceita'}}, laudo) == ['coberta_sem_cobertura']
    assert tf.conferir({'funcoes': {'20': _f('indeterminado', 'explicado')}, 'cobertas': {'13': 'inverte'}},
                       laudo) == []


# ------------------------------------------------------------------ o rascunho grava o passo 2
@pytest.fixture
def job_funcoes(tmp_path):
    j = tmp_path / 'job'
    (j / 'laudo').mkdir(parents=True)
    (j / 'laudo' / 'laudo.json').write_text(json.dumps(laudo_pequeno()), encoding='utf-8')
    return j


@pytest.fixture
def srv_funcoes(job_funcoes):
    s = ts.ServidorTela(asrv.conteudo(), pasta=job_funcoes, modo_teste=True).iniciar()
    yield s
    s.parar()


def _passo2(s, **campos):
    d = asrv.rascunho(s)
    d.update(campos)
    return d


def test_rascunho_grava_e_devolve_as_escolhas_do_passo_2(srv_funcoes, job_funcoes):
    biscoito = asrv.entrar(srv_funcoes)
    d = _passo2(srv_funcoes, funcoes={'10': _f('titulo'), '20': _f('indeterminado', 'selo da campanha')},
                cobertas={'13': 'inverte'}, design={'titulo': {'regra': 'largura', 'x': None, 'y': None}},
                design_camadas={'20': {'regra': None, 'x': 'direita', 'y': 'base'}})
    assert asrv.escrever(srv_funcoes, '/api/rascunho', d, cookie=biscoito)[0] == 200
    gravado = contratos.ler(job_funcoes / tr.ARQUIVO, tr.ESQUEMA)
    for k in tf.CHAVES_DO_PASSO:
        assert gravado[k] == d[k]
    lido = json.loads(asrv.pedir(srv_funcoes, '/api/rascunho', cookie=biscoito)[2])['rascunho']
    assert lido['funcoes'] == d['funcoes'] and lido['cobertas'] == d['cobertas']
    # o rascunho antigo, so com as familias, continua valendo
    assert asrv.escrever(srv_funcoes, '/api/rascunho', asrv.rascunho(srv_funcoes), cookie=biscoito)[0] == 200


@pytest.mark.parametrize('obs', [None, '  '])
def test_rascunho_grava_o_indeterminado_sem_observacao(srv_funcoes, job_funcoes, obs):
    biscoito = asrv.entrar(srv_funcoes)
    d = _passo2(srv_funcoes, funcoes={'20': _f('indeterminado', obs)})
    assert asrv.escrever(srv_funcoes, '/api/rascunho', d, cookie=biscoito)[0] == 200
    assert contratos.ler(job_funcoes / tr.ARQUIVO, tr.ESQUEMA)['funcoes'] == d['funcoes']


@pytest.mark.parametrize('campos', [
    {'funcoes': {'999': _f('fundo')}},
    {'funcoes': {'20': _f('logotipo')}},
    {'funcoes': {'vinte': _f('fundo')}},
    {'funcoes': {'20': {'funcao': None, 'observacao': None}}},
    {'cobertas': {'13': 'talvez'}},
    {'cobertas': {'11': 'aceita'}},
    {'design': {'titulo': {'regra': 'width', 'x': None, 'y': None}}},
    {'design': {'titulo': {'regra': 'largura', 'x': 'topo', 'y': None}}},
    {'design': {'logotipo': {'regra': 'largura', 'x': None, 'y': None}}},
    {'design_camadas': {'999': {'regra': 'largura', 'x': None, 'y': None}}},
    {'outra_coisa': {}},
])
def test_rascunho_do_passo_2_fora_da_regra_e_recusado_e_nada_e_gravado(srv_funcoes, job_funcoes, campos):
    biscoito = asrv.entrar(srv_funcoes)
    codigo, _c, resto = asrv.escrever(srv_funcoes, '/api/rascunho', _passo2(srv_funcoes, **campos), cookie=biscoito)
    assert codigo == 403 and resto == b''
    assert not (job_funcoes / tr.ARQUIVO).exists()


def test_rascunho_do_passo_2_com_laudo_ilegivel_e_recusado(tmp_path):
    j = tmp_path / 'job'
    (j / 'laudo').mkdir(parents=True)
    (j / 'laudo' / 'laudo.json').write_text('{"laudo": "sintetico"}', encoding='utf-8')
    with ts.ServidorTela(asrv.conteudo(), pasta=j, modo_teste=True) as s:
        biscoito = asrv.entrar(s)
        assert asrv.escrever(s, '/api/rascunho', _passo2(s, funcoes={'1': _f('fundo')}), cookie=biscoito)[0] == 403
        assert asrv.escrever(s, '/api/rascunho', asrv.rascunho(s), cookie=biscoito)[0] == 200


# ------------------------------------------------------------------ 112 para 82, em dados sinteticos
FUNCOES_CICLO = ('titulo', 'texto_de_apoio', 'cta', 'imagem', 'grafismo', 'logo_principal', 'selo', 'texto_legal')


def _kv_plano():
    """8 camadas soltas, uma funcao cada (a forma do KV sem grupos)."""
    fs = ('fundo', 'imagem', 'titulo', 'texto_de_apoio', 'cta', 'logo_principal', 'texto_legal', 'selo')
    camadas = [_camada(100 + k, 'c%d' % k) for k in range(len(fs))]
    return _laudo(camadas), {100 + k: f for k, f in enumerate(fs)}


def _kv_por_elemento():
    """43 camadas: 12 grupos de 3 camadas da mesma funcao, um grupo de 4 (2 camadas e um subgrupo de 2) e 3 soltas
    (a forma do KV organizado em grupos por elemento)."""
    camadas, alvo, lid = [], {}, 200
    for g in range(12):
        gid, lid = lid, lid + 1
        camadas.append(_camada(gid, 'g%d' % g, 'grupo'))
        for _k in range(3):
            camadas.append(_camada(lid, 'c%d' % lid, 'pixel', gid, [gid]))
            alvo[lid], lid = FUNCOES_CICLO[g % len(FUNCOES_CICLO)], lid + 1
    gid, sub = lid, lid + 1
    camadas += [_camada(gid, 'g-quatro', 'grupo'), _camada(sub, 'sub', 'grupo', gid, [gid])]
    lid += 2
    for pai, caminho in ((gid, [gid]), (gid, [gid]), (sub, [gid, sub]), (sub, [gid, sub])):
        camadas.append(_camada(lid, 'c%d' % lid, 'pixel', pai, caminho))
        alvo[lid], lid = 'fundo', lid + 1
    for f in ('cta', 'selo', 'texto_legal'):
        camadas.append(_camada(lid, 'c%d' % lid))
        alvo[lid], lid = f, lid + 1
    return _laudo(camadas), alvo


def _kv_misturado():
    """61 camadas: 3 grupos de 3 camadas com uma funcao diferente em cada (um dentro de outro grupo) e 52 soltas
    (a forma do KV em que os grupos misturam funcoes)."""
    camadas, alvo, lid = [], {}, 400
    externo = lid
    camadas.append(_camada(externo, 'externo', 'grupo'))
    lid += 1
    for g in range(3):
        gid, lid = lid, lid + 1
        caminho = [externo, gid] if g == 0 else [gid]
        camadas.append(_camada(gid, 'g%d' % g, 'grupo', externo if g == 0 else None, caminho[:-1]))
        for f in ('titulo', 'titulo', 'grafismo'):
            camadas.append(_camada(lid, 'c%d' % lid, 'pixel', gid, caminho))
            alvo[lid], lid = f, lid + 1
    for k in range(52):
        camadas.append(_camada(lid, 'c%d' % lid))
        alvo[lid], lid = FUNCOES_CICLO[k % len(FUNCOES_CICLO)], lid + 1
    return _laudo(camadas), alvo


@pytest.mark.parametrize('montar, camadas, decisoes', [(_kv_plano, 8, 8), (_kv_por_elemento, 43, 16),
                                                       (_kv_misturado, 61, 58)])
def test_rotulagem_por_grupo_reduz_as_decisoes_e_resolve_igual(montar, camadas, decisoes):
    laudo, alvo = montar()
    assert len(alvo) == camadas
    escolhas = tf.decisoes_minimas(laudo, alvo)
    assert len(escolhas) == decisoes
    dados = {'funcoes': tf.rascunho_de_escolhas(escolhas)}
    assert tf.conferir(dados, laudo) == []
    res, erros = tf.resolver(laudo, dados)
    assert erros == []
    assert {k: v['funcao'] for k, v in res.items()} == alvo
    assert [p for p in tf.pendencias(laudo, dados) if p['tipo'] in ('funcao', 'coberta')] == []


def test_rotulagem_dos_tres_kvs_soma_82_de_112():
    total_c = total_d = 0
    for montar in (_kv_plano, _kv_por_elemento, _kv_misturado):
        laudo, alvo = montar()
        total_c += len(alvo)
        total_d += len(tf.decisoes_minimas(laudo, alvo))
    assert (total_c, total_d) == (112, 82)  # numero-neutro: a conta do gabarito, taxonomia-funcoes.md


def test_decisoes_minimas_contam_a_coberta_sempre():
    laudo = laudo_pequeno()
    alvo = {1: 'fundo', 11: 'titulo', 12: 'titulo', 13: 'titulo', 20: 'logo_principal', 40: 'texto_de_apoio'}
    escolhas = tf.decisoes_minimas(laudo, alvo)
    assert escolhas == {1: 'fundo', 10: 'titulo', 13: 'titulo', 20: 'logo_principal', 40: 'texto_de_apoio'}
    res, _e = tf.resolver(laudo, {'funcoes': tf.rascunho_de_escolhas(escolhas)})
    assert {k: v['funcao'] for k, v in res.items()} == alvo


# ------------------------------------------------------------------ estado da tela e Chromium sem janela


def test_estado_da_tela_leva_os_nos_e_as_opcoes_sem_valor(job_palco):  # noqa: F811
    from vapt.tela import estado as te
    c = te.montar(job_palco)
    d = c['estado']['funcoes']['decisoes']
    laudo = contratos.ler(job_palco / 'laudo' / 'laudo.json', 'laudo/1')
    assert d['nos'] == tf.nos(laudo, d['quadro']) and d['opcoes'] == tf.opcoes()
    assert not any('funcao' in n or 'valor' in n for n in d['nos'])
    assert not (job_palco / tr.ARQUIVO).exists()


SALVO = '() => document.documentElement.dataset.rascunho === "salvo" ? "1" : ""'
ACHAR_IR = ('() => Array.from(document.querySelectorAll("#itens-faltam li"))'
            '.find(li => li.textContent.includes("regra de escala")).querySelector("button").click()')


def _clicar(pg, seletor):
    pg.evaluate('(s) => { const b = document.querySelector(s); if (!b) throw new Error(s); b.click(); }', seletor)


def _faltam(pg):
    """Quantas pendencias a lista aberta mostra: a linha que junta varias camadas (F2, 11/12) conta cada nome dela."""
    return pg.evaluate('() => Array.from(document.querySelectorAll("#itens-faltam > li:not(.vazio)")).reduce((n, li) =>'
                       ' n + (li.classList.contains("varios") ? li.querySelectorAll(".ir-um").length : 1), 0)')


def _pressionados(pg, seletor):
    return pg.evaluate('(s) => document.querySelectorAll(s + " [aria-pressed=true]").length', seletor)


def _salvo(pg, job):
    """Espera a gravacao e devolve o rascunho do disco."""
    apag.esperar(pg, apag.PARADO)
    apag.esperar(pg, SALVO)
    return contratos.ler(job / tr.ARQUIVO, tr.ESQUEMA)


def test_passo_2_e_design_system_no_chromium(job_palco):  # noqa: F811
    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import estado as te
    laudo = contratos.ler(job_palco / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    alvo = {k: v['funcao'] for k, v in mb.resolver(laudo, mb.ler(job_palco))[0].items()}
    escolhas = tf.decisoes_minimas(laudo, alvo)
    assert ids[amat.NOME_FORM] in escolhas and ids[amat.NOME_IMG] not in escolhas  # o grupo leva o titulo para dentro
    c = te.montar(job_palco)
    servidor_faltam = len(c['estado']['faltam'])
    navegador.apontar_playwright()
    try:
        with ts.ServidorTela(c, pasta=job_palco, modo_teste=True) as srv, sync_playwright() as pw:
            nav = pw.chromium.launch(headless=True, args=list(navegador.ARGUMENTOS))
            pg = nav.new_context(viewport={'width': 2048, 'height': 720}).new_page()  # numero-neutro: a tela do Duda
            try:
                apag.entrar(pg.context, srv)
                pg.goto(srv.url_pagina, wait_until='load')
                apag.esperar(pg, apag.JS_PRONTO)
                # nada marcado no comeco, e tudo falta
                _clicar(pg, '#passos [data-passo=funcoes]')
                _clicar(pg, '#arvore button[data-camada="%d"]' % ids[amat.NOME_FORM])
                assert _pressionados(pg, '#passo-funcoes') == 0 and _pressionados(pg, '#passo-design') == 0
                assert pg.evaluate('() => document.querySelectorAll("#detalhe [data-funcao]").length') == \
                    len(tf.opcoes()['funcoes'])
                assert _faltam(pg) == servidor_faltam + len(tf.pendencias(laudo, {}))
                texto = pg.evaluate('() => document.getElementById("passo-funcoes").innerText')
                assert not any(x in texto for x in ('—', '–', 'grupo', 'Grupo')), texto
                assert amat.NOME_FORM in texto and amat.NOME_IMG in texto
                assert pg.evaluate('() => document.querySelectorAll("form, b, [onerror]").length') == 0
                aviso = '() => document.getElementById("aviso-passo-2").hidden'
                assert pg.evaluate(aviso) is True
                # a rotulagem minima do motor, refeita por cliques: uma escolha de funcao por decisao
                for lid, f in escolhas.items():
                    _clicar(pg, '#arvore button[data-camada="%d"]' % lid)
                    _clicar(pg, '#detalhe button[data-funcao="%s"]' % f)
                r = _salvo(pg, job_palco)
                # revisao do M7a: o passo 3 segue montado com o passo 2 de antes enquanto o novo nao fecha, e diz isso
                assert pg.evaluate(aviso) is False
                assert 'estiverem completos' in pg.evaluate(
                    '() => document.getElementById("aviso-passo-2").textContent')
                assert len(r['funcoes']) == len(escolhas)
                assert {k: v['funcao'] for k, v in tf.resolver(laudo, r)[0].items()} == alvo
                assert r['origem'] == 'fixture_de_teste'
                # a camada de dentro mostra a heranca e troca so ela
                filho = '#arvore button[data-camada="%d"]' % ids[amat.NOME_IMG]
                assert 'da pasta' in pg.evaluate('(s) => document.querySelector(s).innerText', filho)
                _clicar(pg, filho)
                _clicar(pg, '#detalhe button[data-funcao="cta"]')
                r = _salvo(pg, job_palco)
                res = tf.resolver(laudo, r)[0]
                assert res[ids[amat.NOME_IMG]]['funcao'] == 'cta' and res[ids['linha-sintetica']]['funcao'] == 'titulo'
                _clicar(pg, '#detalhe button.tirar')
                r = _salvo(pg, job_palco)
                assert str(ids[amat.NOME_IMG]) not in r['funcoes']
                # indeterminado sem observacao grava e pede a observacao
                q = ids['quadrado-sintetico']
                _clicar(pg, '#arvore button[data-camada="%d"]' % q)
                _clicar(pg, '#detalhe button[data-funcao="indeterminado"]')
                r = _salvo(pg, job_palco)
                assert r['funcoes'][str(q)] == {'funcao': 'indeterminado', 'observacao': None}
                assert not pg.evaluate('() => document.getElementById("observacao-erro").hidden')
                assert pg.evaluate('() => document.activeElement.id') == 'observacao'
                pg.keyboard.type('selo da campanha')
                r = _salvo(pg, job_palco)
                assert r['funcoes'][str(q)] == {'funcao': 'indeterminado', 'observacao': 'selo da campanha'}
                assert pg.evaluate('() => document.getElementById("observacao-erro").hidden')
                _clicar(pg, '#detalhe button[data-funcao="logo_principal"]')
                r = _salvo(pg, job_palco)
                assert r['funcoes'][str(q)] == {'funcao': 'logo_principal', 'observacao': None}
                # o Design system: regra e ancora por funcao, marcadas no KV
                antes = _faltam(pg)
                _clicar(pg, '#passos [data-passo=design]')
                vistas = [p for p in tf.pendencias(laudo, r) if p['tipo'] == 'regra']
                assert pg.evaluate('() => document.querySelectorAll("#resumo-design .funcao-ds").length') == len(vistas)
                # F4 (3.3): um cartao aberto por vez (aria-expanded, e nao mais aria-pressed), nenhuma regra nem ancora
                assert _pressionados(pg, '#passo-design') == 0
                assert pg.evaluate('() => document.querySelectorAll("#resumo-design [aria-expanded=true]").length') == 1
                assert pg.evaluate('() => Array.from(document.querySelectorAll("#resumo-design .funcao-ds-corpo"))'
                                   '.filter((c) => !c.hidden).length') == 1
                apag.esperar(pg, '() => Number(document.getElementById("palco-ds").dataset.marcadas || 0) > 0'
                                 ' ? "1" : ""')
                primeira = '#resumo-design .funcao-ds:first-of-type'
                chave = pg.evaluate('(s) => document.querySelector(s).dataset.chave', primeira)
                _clicar(pg, primeira + ' button[data-regra="largura"]')
                _clicar(pg, primeira + ' button[data-x="esquerda"][data-y="topo"]')
                r = _salvo(pg, job_palco)
                assert r['design'][chave[1:]] == {'regra': 'largura', 'x': 'esquerda', 'y': 'topo'}
                assert _faltam(pg) == antes - 2
                assert pg.evaluate('() => document.getElementById("palco-ds").dataset.ancoras') != '0'
                assert _pressionados(pg, primeira) == 2
                # 0.15.0: a funcao com ancora escolhida nao tem sugestao; cada outra tem um ponto tracejado, pelo
                # terco do KV em que fica o meio do elemento, e o Usar grava esse ponto, sem marcar nada antes
                assert pg.evaluate('(s) => document.querySelectorAll(s + " .ponto.sugerido").length', primeira) == 0
                # F4 (3.4): a frase da ancora fica uma vez, no alto do passo, e nao em cada cartao
                # (textContent: conta tambem o corpo escondido dos cartoes fechados)
                assert 'fica preso quando o formato muda' not in pg.evaluate(
                    '(s) => document.querySelector(s).textContent', primeira)
                assert pg.evaluate('() => document.getElementById("resumo-design").textContent'
                                   '.split("fica preso quando o formato muda").length') == 2
                outras = pg.evaluate('() => Array.from(document.querySelectorAll("#resumo-design .funcao-ds"))'
                                     '.filter((a) => a.querySelector(".ponto.sugerido")).map((a) => a.dataset.chave)')
                assert outras and chave not in outras, outras
                assert all(pg.evaluate('(k) => document.querySelectorAll(\'[data-chave="\' + k + \'"] .ponto.sugerido\')'
                                       '.length', k) == 1 for k in outras)
                if len(outras) > 1:
                    assert pg.evaluate('() => document.querySelector("#resumo-design [data-usar-ancoras]")'
                                       '.textContent') == 'Usar as %d âncoras sugeridas' % len(outras)
                alvo = '#resumo-design [data-chave="%s"]' % outras[0]
                sx, sy = pg.evaluate('(s) => { const b = document.querySelector(s + " .ponto.sugerido");'
                                     ' return [b.dataset.x, b.dataset.y]; }', alvo)
                assert _pressionados(pg, alvo + ' .grade-ancora') == 0
                # o cartao fechado guarda a sugestao; o DA abre o cartao e clica Usar
                _clicar(pg, alvo + ' .funcao-ds-topo')
                assert pg.evaluate('(s) => document.querySelector(s + " .funcao-ds-corpo").hidden', alvo) is False
                assert pg.evaluate('(s) => document.querySelector(s + " .funcao-ds-corpo").hidden', primeira) is True
                _clicar(pg, alvo + ' button[data-usar-ancora]')
                r = _salvo(pg, job_palco)
                feito = (r['design'] if outras[0][0] == 'f' else r['design_camadas'])[outras[0][1:]]
                assert (feito['x'], feito['y']) == (sx, sy), feito
                assert pg.evaluate('(s) => document.querySelectorAll(s + " .ponto.sugerido").length', alvo) == 0
                texto = pg.evaluate('() => document.getElementById("passo-design").innerText')
                assert not any(x in texto for x in PROIBIDOS), texto
                # o "Faltam N" leva ao item
                _clicar(pg, '#faltam')
                pg.evaluate(ACHAR_IR)
                assert not pg.evaluate('() => document.getElementById("passo-design").hidden')
                assert pg.evaluate('() => document.activeElement.dataset.topo') == '1'
                # 0.32.0: o cartao do item abre (um aberto por vez)
                assert pg.evaluate('() => document.activeElement.getAttribute("aria-expanded")') == 'true'
                assert not pg.evaluate('() => document.activeElement.closest("article")'
                                       '.querySelector(".funcao-ds-corpo").hidden')
                # tudo volta ao recarregar, e o que falta na tela e o que o motor diz
                pg.reload(wait_until='load')
                apag.esperar(pg, apag.JS_PRONTO)
                assert _faltam(pg) == servidor_faltam + len(tf.pendencias(laudo, r))
                _clicar(pg, '#passos [data-passo=design]')
                assert _pressionados(pg, '#resumo-design [data-chave="%s"]' % chave) == 2
                _clicar(pg, '#passos [data-passo=funcoes]')
                _clicar(pg, '#arvore button[data-camada="%d"]' % ids[amat.NOME_FORM])
                assert pg.evaluate('() => document.querySelector("#detalhe [aria-pressed=true]").dataset.funcao') \
                    == 'titulo'
                apag.esperar(pg, '() => Number(document.getElementById("palco-kv").dataset.marcadas || 0) > 0'
                                 ' ? "1" : ""')
            finally:
                nav.close()
            assert srv.contagem['csrf_recusado'] == 0 and srv.contagem['dado_recusado'] == 0
    finally:
        (job_palco / tr.ARQUIVO).unlink(missing_ok=True)


# ------------------------------------------------------------------ M7c, S4: a sugestao do Claude na tela, sem gravar
# decisoes-v1.md, 162 e 190 (Q4): a tela mostra a sugestao e a alternativa ao lado da funcao, com a fonte; so o clique
# do DA em "Usar" poe a funcao no rascunho. A rota leve /api/sugestoes leva o sha256 do arquivo validado; quando ele
# muda, a pagina avisa e espera o "Mostrar".
import hashlib  # noqa: E402

from vapt.sugestao import importar as si  # noqa: E402
from vapt.sugestao import pacote as sp  # noqa: E402

SEM_SUGESTAO = {'sha256': None, 'sugestoes': []}


def _job_com_sugestoes(tmp_path, itens=None):
    job = asim.job(tmp_path)
    asim.escrever(job, asim.sugestoes(job, itens or asim.VALIDAS))
    assert si.importar(job)['gravou']
    return job


def _sha_validadas(job):
    return hashlib.sha256(job.joinpath(*asim.ARQ_VALIDADAS).read_bytes()).hexdigest()


def test_sugestoes_na_tela_trazem_so_ids_e_funcoes_do_arquivo_validado(tmp_path):
    job = _job_com_sugestoes(tmp_path)
    s = tf.sugestoes_na_tela(job)
    assert set(s) == {'sha256', 'sugestoes'}
    assert s['sha256'] == _sha_validadas(job)
    assert s['sugestoes'] == sorted(asim.VALIDAS, key=lambda x: x['layer_id'])
    texto = json.dumps(s, ensure_ascii=False)
    assert asim.OFERTA not in texto and asim.NOME_GRUPO not in texto
    # ler a sugestao nunca grava nada: nem rascunho, nem briefing
    assert not (job / tr.ARQUIVO).exists() and not (job / mb.ARQUIVO).exists()


def test_sem_arquivo_validado_a_tela_fica_sem_sugestao(tmp_path):
    job = _job_com_sugestoes(tmp_path)
    job.joinpath(*asim.ARQ_VALIDADAS).unlink()
    assert tf.sugestoes_na_tela(job) == SEM_SUGESTAO


def test_sugestao_de_outro_kv_ou_de_alvo_que_saiu_nao_aparece(tmp_path):
    job = _job_com_sugestoes(tmp_path)
    arq = job.joinpath(*asim.ARQ_VALIDADAS)
    dados = contratos.ler(arq, 'sugestoes/1')
    # decisao 229: o validado antigo com o modo de dados abre, e o campo e ignorado
    contratos.gravar(arq, dict(dados, modo_dados='b'), 'sugestoes/1')
    antigo = tf.sugestoes_na_tela(job)
    assert set(antigo) == {'sha256', 'sugestoes'} and antigo['sha256'] == _sha_validadas(job)
    assert antigo['sugestoes'] == sorted(asim.VALIDAS, key=lambda x: x['layer_id'])
    contratos.gravar(arq, dict(dados, arquivo_sha256='cd' * 32), 'sugestoes/1')
    assert tf.sugestoes_na_tela(job)['sugestoes'] == []
    contratos.gravar(arq, dict(dados, job_id='f' * 32), 'sugestoes/1')
    assert tf.sugestoes_na_tela(job)['sugestoes'] == []
    # o alvo que o laudo nao tem mais sai; os outros ficam
    contratos.gravar(arq, dict(dados, sugestoes=dados['sugestoes'] + [
        {'layer_id': 999, 'funcao': 'cta', 'alternativa': 'selo'}]), 'sugestoes/1')
    assert [x['layer_id'] for x in tf.sugestoes_na_tela(job)['sugestoes']] == [10, 12, 13]
    arq.write_text('{"esquema": "sugestoes/1"', encoding='utf-8')
    assert tf.sugestoes_na_tela(job)['sugestoes'] == []


def test_sugestao_nunca_vira_valor_nem_pendencia_resolvida(tmp_path):
    job = _job_com_sugestoes(tmp_path)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    antes = tf.pendencias(laudo, {})
    assert tf.sugestoes_na_tela(job)['sugestoes']
    assert tf.pendencias(laudo, {}) == antes and any(p['tipo'] == 'funcao' for p in antes)


def test_rota_leve_das_sugestoes_le_o_sha_e_segue_a_importacao(tmp_path):
    job = _job_com_sugestoes(tmp_path)
    conteudo = dict(asrv.conteudo(), sugestoes=lambda: tf.sugestoes_na_tela(job))
    s = ts.ServidorTela(conteudo).iniciar()
    try:
        assert asrv.pedir(s, '/api/sugestoes')[0] == 404  # sem o cookie
        biscoito = asrv.entrar(s)
        codigo, cab, corpo = asrv.pedir(s, '/api/sugestoes', cookie=biscoito)
        assert codigo == 200 and cab['cache-control'] == ['no-store']
        lido = json.loads(corpo)
        assert lido['sha256'] == _sha_validadas(job) and len(lido['sugestoes']) == len(asim.VALIDAS)
        # o Claude escreveu de novo e o motor conferiu: o sha256 muda
        asim.escrever(job, asim.sugestoes(job, asim.VALIDAS[:1]))
        assert si.importar(job)['gravou']
        novo = json.loads(asrv.pedir(s, '/api/sugestoes', cookie=biscoito)[2])
        assert novo['sha256'] == _sha_validadas(job) != lido['sha256'] and len(novo['sugestoes']) == 1
        assert asrv.pedir(s, '/api/sugestoes', metodo='POST', cookie=biscoito)[0] == 404
        assert s.contagem['sugestoes'] == 2  # numero-neutro: as duas leituras com o cookie
    finally:
        s.parar()
    assert not (job / tr.ARQUIVO).exists()


def test_montar_da_tela_leva_a_rota_das_sugestoes(job_palco):  # noqa: F811
    from vapt.tela import estado as te
    c = te.montar(job_palco)
    assert callable(c['sugestoes']) and c['sugestoes']() == SEM_SUGESTAO
    with ts.ServidorTela(c) as s:
        biscoito = asrv.entrar(s)
        assert json.loads(asrv.pedir(s, '/api/sugestoes', cookie=biscoito)[2]) == SEM_SUGESTAO


def test_ref_das_sugestoes_e_o_sha_do_arquivo_validado(tmp_path):
    from vapt.briefing import salvar as bs
    job = _job_com_sugestoes(tmp_path)
    assert bs.sugestoes_ref(job) == _sha_validadas(job)
    job.joinpath(*asim.ARQ_VALIDADAS).unlink()
    assert bs.sugestoes_ref(job) is None


@pytest.fixture
def job_salvar(job_hostil):
    return job_hostil


@pytest.fixture(scope='module')
def modelo(modelo_hostil):
    return modelo_hostil


def test_briefing_montado_leva_sugestoes_ref(job_salvar, modelo):  # noqa: F811
    from vapt.briefing import salvar as bs
    from vapt.tela import estado as te
    job = job_salvar
    conteudo = te.montar(job)
    kw = dict(origem='fixture_de_teste', meio='medicao', por={'usuario': None, 'maquina': None},
              quando='2026-11-13T10:00:00-03:00')
    assert bs.montar(job, conteudo, {'familias': {}}, **kw)['sugestoes_ref'] is None
    sp.refazer_pacotes(job)
    lid = next(iter(modelo['funcoes']))
    asim.escrever(job, asim.sugestoes(job, [{'layer_id': lid, 'funcao': 'titulo', 'alternativa': 'cta'}]))
    assert si.importar(job)['gravou']
    b = bs.montar(job, conteudo, {'familias': {}}, **kw)
    assert b['sugestoes_ref'] == _sha_validadas(job)
    contratos.validar(b, mb.ESQUEMA)


def _sugestao(lid, funcao, alternativa):
    return {'layer_id': lid, 'funcao': funcao, 'alternativa': alternativa}


def _rascunho_do_disco(job):
    arq = job / tr.ARQUIVO
    return contratos.ler(arq, tr.ESQUEMA) if arq.is_file() else None


def test_sugestao_na_tela_no_chromium(job_palco, tmp_path):  # noqa: F811
    """A pagina, com a rota das sugestoes trocada por uma lista sintetica (a rota de verdade tem os testes de cima):
    a sugestao aparece sem nada marcado, a chegada de outra espera o "Mostrar" sem mexer no rascunho, o "Usar" grava a
    funcao como qualquer escolha, a saida do arquivo validado tira tudo, e o cronometro do passo 2 recebe os sinais
    com a marca da sugestao."""
    import shutil

    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import cronometro as tc
    from vapt.tela import estado as te
    job = tmp_path / 'job'
    shutil.copytree(job_palco, job)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    pasta, filho = ids[amat.NOME_FORM], ids[amat.NOME_IMG]
    c = te.montar(job)
    vez = {'v': {'sha256': '1' * 64, 'sugestoes': [_sugestao(pasta, 'titulo', 'texto_de_apoio')]}}
    c['sugestoes'] = lambda: vez['v']
    no_detalhe = '() => Array.from(document.querySelectorAll("#detalhe [data-usar]")).map(b => b.dataset.usar).join(",")'
    navegador.apontar_playwright()
    with ts.ServidorTela(c, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=c)) as srv, \
            sync_playwright() as pw:
        nav = apag.lancar(pw)
        # com o relogio da pagina: o segundo entre dois sinais do cronometro passa sem esperar
        pg = apag.Pagina.abrir(nav, srv, janela=(1600, 900), relogio=True).pg  # numero-neutro: janela do teste
        try:
            apag.esperar(pg, '() => document.documentElement.dataset.sugestoes === "mostradas" ? "1" : ""')
            _clicar(pg, '#passos [data-passo=funcoes]')
            marca = '#arvore button[data-camada="%d"] .sugestao-arvore' % pasta
            assert pg.evaluate('(s) => document.querySelector(s).textContent', marca) == 'Sugestão: título'
            # F5 (S7, 0.33.0): a frase nova nao tem o "quero sugestões"; o que some e a frase e o botao de copiar
            assert tf.FRASE_PEDIR_SUGESTOES not in pg.evaluate('() => document.getElementById("detalhe").innerText')
            assert pg.evaluate('() => !document.getElementById("copiar-pedido")')
            _clicar(pg, '#arvore button[data-camada="%d"]' % pasta)
            texto = pg.evaluate('() => document.querySelector("#detalhe [data-sugestao]").innerText')
            assert 'Sugestão do Claude' in texto and 'modo' not in texto.lower()
            assert 'Título' in texto and 'Texto de apoio' in texto
            assert not any(x in texto for x in ('—', '–')), texto
            assert pg.evaluate(no_detalhe) == 'titulo,texto_de_apoio'
            assert _pressionados(pg, '#passo-funcoes') == 0  # a sugestao nunca aparece como escolhida
            assert not (_rascunho_do_disco(job) or {}).get('funcoes')
            # chegam outras: a faixa avisa, e o que esta na tela e no rascunho nao muda ate o "Mostrar"
            vez['v'] = {'sha256': '2' * 64,
                        'sugestoes': [_sugestao(pasta, 'cta', 'titulo'), _sugestao(filho, 'imagem', 'grafismo')]}
            apag.esperar(pg, '() => document.documentElement.dataset.sugestoes === "chegaram" ? "1" : ""')
            assert pg.evaluate('() => document.getElementById("sugestoes-chegaram").hidden') is False
            assert 'Chegaram as sugestões' in pg.evaluate(
                '() => document.getElementById("sugestoes-chegaram").innerText')
            assert pg.evaluate(no_detalhe) == 'titulo,texto_de_apoio'
            assert not (_rascunho_do_disco(job) or {}).get('funcoes')
            _clicar(pg, '#mostrar-sugestoes')
            assert pg.evaluate(no_detalhe) == 'cta,titulo'
            assert pg.evaluate('() => document.getElementById("sugestoes-chegaram").hidden') is True
            assert _pressionados(pg, '#passo-funcoes') == 0
            # so o clique em "Usar" poe a funcao no rascunho, como qualquer escolha do DA
            _clicar(pg, '#detalhe button[data-usar="cta"]')
            r = _salvo(pg, job)
            assert r['funcoes'] == {str(pasta): {'funcao': 'cta', 'observacao': None}}
            assert r['origem'] == 'fixture_de_teste'
            assert 'Em uso' in pg.evaluate('() => document.querySelector("#detalhe [data-sugestao]").innerText')
            assert pg.evaluate('(s) => document.querySelector(s).hidden', marca) is True  # o DA ja escolheu
            pg.clock.run_for(1000)  # numero-neutro: ms, um sinal por segundo (tela.js, SINAL_MS)
            _clicar(pg, '#arvore button[data-camada="%d"]' % filho)
            apag.esperar(pg, '() => document.documentElement.dataset.sinal === "enviado" ? "1" : ""')
            # o arquivo validado saiu: a sugestao some na hora, sem "Mostrar", e o rascunho fica
            vez['v'] = SEM_SUGESTAO
            apag.esperar(pg, '() => document.documentElement.dataset.sugestoes === "nenhuma" ? "1" : ""')
            assert pg.evaluate('() => document.querySelectorAll("[data-sugestao]").length') == 0
            assert pg.evaluate('() => Array.from(document.querySelectorAll(".sugestao-arvore"))'
                               '.filter(x => !x.hidden).length') == 0
            assert _rascunho_do_disco(job)['funcoes'] == r['funcoes']
        finally:
            nav.close()
    sessao = contratos.ler(job / tc.ARQUIVO, tc.ESQUEMA)['sessoes'][-1]
    assert sessao['passo_2']['sugestao_na_tela'] is True and sessao['passo_2']['total_s'] >= 0


def test_chegada_das_primeiras_sugestoes_tira_a_frase_do_pedido(job_palco, tmp_path):  # noqa: F811
    """Revisao do S4, o fluxo da Q4: a tela abre sem sugestao e mostra a frase do pedido; as sugestoes chegam com o
    passo 2 aberto e a faixa "Chegaram" espera o "Mostrar". Enquanto isso, a frase sai: as duas mensagens nao podem
    pedir coisas contrarias ao DA."""
    import shutil

    from playwright.sync_api import sync_playwright

    from vapt.chromium import navegador
    from vapt.tela import atos as ta
    from vapt.tela import estado as te
    job = tmp_path / 'job'
    shutil.copytree(job_palco, job)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    pasta = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}[amat.NOME_FORM]
    c = te.montar(job)
    vez = {'v': {'sha256': None, 'sugestoes': []}}
    c['sugestoes'] = lambda: vez['v']
    detalhe = '() => document.getElementById("detalhe").innerText'
    # F5 (S7, 0.33.0): o botao que copia o pedido, ou null sem ele
    copiar = '() => { const b = document.getElementById("copiar-pedido"); return b ? b.textContent : null; }'
    navegador.apontar_playwright()
    with ts.ServidorTela(c, pasta=job, modo_teste=True, atos=ta.atos_do_job(job, conteudo=c)) as srv, \
            sync_playwright() as pw:
        nav, pg = apag.pagina_da_tela(pw, srv, 1600, 900)  # numero-neutro: janela do teste
        try:
            apag.esperar(pg, '() => document.documentElement.dataset.sugestoes === "nenhuma" ? "1" : ""')
            _clicar(pg, '#passos [data-passo=funcoes]')
            assert tf.FRASE_PEDIR_SUGESTOES in pg.evaluate(detalhe)
            assert pg.evaluate(copiar) == 'Copiar o pedido'
            assert tf.AVISO_MINIATURA in pg.evaluate(detalhe)
            vez['v'] = {'sha256': '3' * 64, 'sugestoes': [_sugestao(pasta, 'titulo', 'cta')]}
            apag.esperar(pg, '() => document.documentElement.dataset.sugestoes === "chegaram" ? "1" : ""')
            assert 'Chegaram as sugestões' in pg.evaluate(
                '() => document.getElementById("sugestoes-chegaram").innerText')
            assert tf.FRASE_PEDIR_SUGESTOES not in pg.evaluate(detalhe) and pg.evaluate(copiar) is None
            _clicar(pg, '#mostrar-sugestoes')
            assert tf.FRASE_PEDIR_SUGESTOES not in pg.evaluate(detalhe) and pg.evaluate(copiar) is None
            assert 'sugestão do Claude' in pg.evaluate(detalhe)
            assert not (_rascunho_do_disco(job) or {}).get('funcoes')
            # com a sugestao mostrada, o aviso da miniatura continua
            assert tf.AVISO_MINIATURA in pg.evaluate(detalhe)
        finally:
            nav.close()


def test_rota_leve_nao_valida_o_laudo_a_cada_consulta(tmp_path, monkeypatch):
    """Revisao do S4: o laudo nao muda com a tela aberta. A consulta a cada poucos segundos le o laudo uma vez e so
    volta a ler quando o arquivo muda; o arquivo validado grande demais nao se le."""
    import os
    job = _job_com_sugestoes(tmp_path)
    arq_laudo = job / 'laudo' / 'laudo.json'
    leituras = []
    ler = contratos.ler

    def contar(caminho, *a, **k):
        if os.path.basename(str(caminho)) == 'laudo.json':
            leituras.append(1)
        return ler(caminho, *a, **k)
    monkeypatch.setattr(contratos, 'ler', contar)
    primeira = tf.sugestoes_na_tela(job)
    for _ in range(5):  # numero-neutro: consultas seguidas
        assert tf.sugestoes_na_tela(job) == primeira
    assert primeira['sugestoes'] and len(leituras) == 1
    # o laudo mudou: le de novo
    st = arq_laudo.stat()
    os.utime(arq_laudo, ns=(st.st_atime_ns, st.st_mtime_ns + 10 ** 9))
    assert tf.sugestoes_na_tela(job) == primeira and len(leituras) == 2
    # o arquivo validado grande demais fica de fora, como na importacao
    arq = job.joinpath(*asim.ARQ_VALIDADAS)
    arq.write_bytes(arq.read_bytes() + b' ' * (si.LIMITE_BYTES + 1))
    assert tf.sugestoes_na_tela(job) == SEM_SUGESTAO


def test_ref_das_sugestoes_le_de_novo_a_cada_pedido(job_salvar, modelo):  # noqa: F811
    """Revisao do S4: a tela aberta antes da importacao le o arquivo validado de novo a cada pedido; o briefing
    montado com ela leva a referencia nova."""
    from vapt.briefing import salvar as bs
    from vapt.tela import estado as te
    job = job_salvar
    antes = te.montar(job)
    sp.refazer_pacotes(job)
    lid = next(iter(modelo['funcoes']))
    asim.escrever(job, asim.sugestoes(job, [{'layer_id': lid, 'funcao': 'titulo', 'alternativa': 'cta'}]))
    assert si.importar(job)['gravou']
    kw = dict(origem='fixture_de_teste', meio='medicao', por={'usuario': None, 'maquina': None},
              quando='2026-11-13T10:00:00-03:00')
    assert antes['sugestoes']()['sha256'] == _sha_validadas(job)
    assert bs.montar(job, antes, {'familias': {}}, **kw)['sugestoes_ref'] == _sha_validadas(job)


# ------------------------------------------------------------------ 0.20.1: a origem antiga do padrao da marca saiu
# nº213 (3), nº223: a compat da 0.19.x saiu. O rascunho de um job aberto antes da 0.19.0 com design[f].origem (o
# clique em "Usar o padrao", tipo padrao_marca) deixa de seguir o esquema rascunho-tela/1. Ref sintetico.
JOB_P1 = 'a1' * 16


def _rascunho_minimo():
    return {'esquema': tr.ESQUEMA, 'job_id': 'f0' * 16, 'laudo_sha256': 'c' * 64, 'origem': 'rascunho',
            'atualizado_em': '2026-11-13T10:00:00-03:00', 'familias': {}}


def _design_com_origem_antiga():
    ref = 'marca:%s@v3#job:%s' % ('a' * 32, JOB_P1)
    return {'titulo': {'regra': 'largura', 'x': None, 'y': None,
                       'origem': {'regra': {'tipo': 'padrao_marca', 'ref': ref}}}}


def test_esquema_do_rascunho_recusa_a_origem_do_padrao_da_marca():
    base = _rascunho_minimo()
    contratos.validar(dict(base, design={'titulo': {'regra': 'largura', 'x': None, 'y': None}}), tr.ESQUEMA)
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(dict(base, design=_design_com_origem_antiga()), tr.ESQUEMA)
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(dict(base, design={'titulo': {'regra': 'largura', 'x': None, 'y': None, 'origem': {}}}),
                          tr.ESQUEMA)
    assert 'padrao_marca' not in (contratos.PASTA_ESQUEMAS / 'rascunho-tela-1.json').read_text(encoding='utf-8')


def test_rascunho_com_a_origem_antiga_nao_volta_a_tela(tmp_path):
    # o caminho do rascunho que nao segue o esquema: a tela abre sem ele e avisa que as escolhas antigas ficaram de fora
    dados = dict(_rascunho_minimo(), design=_design_com_origem_antiga())
    arq = tmp_path / tr.ARQUIVO
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(dados), encoding='utf-8')
    assert tr.ler(tmp_path, dados['laudo_sha256']) == (None, True)


def test_pagina_tem_o_passo_design_system_so_de_leitura():
    html = (RAIZ_PLUGIN / 'tela' / 'tela.html').read_text(encoding='utf-8')
    assert re.search(r'data-passo="design"[^>]*>[^<]*Design system<', html)
    assert 'id="passo-design"' in html and 'id="resumo-design"' in html
