# -*- coding: utf-8 -*-
"""Rede da regra "veio do modo de teste?": o que cada lugar que faz a pergunta decide, par a par.

A marca do modo de teste e so dado gravado: a origem (da ou fixture_de_teste) e o meio (terminal, tela ou medicao) do
Disparo, copiados para cada registro de confirmacao. Treze lugares do motor leem a marca, cada um com a sua escrita e o
seu padrao para o registro sem origem. As tabelas abaixo dizem, para cada par (origem, meio) valido pelo esquema, o que
cada lugar devolve, e os testes conferem pelas funcoes publicas, com os registros gravados em disco num job de teste:
  - derivacao/confirmacao.py: familia_sem_confirmacao (com so_do_da e sem);
  - entrega/portao.py: confirmacao_de_teste (linkados, acoes de spec, os quatro campos de parametros/entrega.json,
    formatos digitados) e a aprovacao de teste do conferir;
  - entrega/nucleo_aprovar.py: situacao (a aprovacao de teste e o sentido do giro de teste no painel);
  - render/contrato.py: montar (spec, digitado, texto como imagem e linkado no modo de teste);
  - o campo 'teste' que a tela le: o dos formatos digitados (digitados.na_tela) e o das declaracoes de texto como
    imagem (te.montar).
Os pares que o motor nao grava, como (da, medicao) e o registro sem origem com meio medicao, entram na tabela: o
esquema os aceita, e e neles que as escritas se afastam.
As polaridades de proposito ficam escritas: o linkado sem origem conta como teste; o parametro e a aprovacao sem
origem contam como do DA; o giro no portao olha os quatro campos e nao olha o meio; o painel olha o meio e so o
sentido do giro; o portao recusa o job inteiro, e o painel derruba so o formato.
O texto como imagem do modo de teste fica fora do portao: na entrega ele cai pelo contrato refeito, que no formato
derivado leva os bloqueios do contrato da origem; e o render do formato derivado recusa pelo mesmo bloqueio.
Tudo sintetico: o job renderizado de apoio.aprovar, o PSD com linkado de apoio.render e o KV A de sinteticos.kv_a_b.
"""
import copy
import json
import shutil
import sys
from itertools import product

import pytest

from apoio import aprovar as aapr
from apoio import cadeia as acad
from apoio import derivacao as ap
from apoio import disparo as adis
from apoio import job as ajob
from apoio import render as rap
from apoio import servidor as asrv
from vapt import contratos, humano
from vapt.briefing import modelo as mb
from vapt.derivacao import confirmacao as mconf
from vapt.derivacao import galeria as mg
from vapt.derivacao import nucleo as nd
from vapt.entrega import aprovacao, nucleo_aprovar, portao
from vapt.fontes import como_imagem as ci
from vapt.fontes import conferencia
from vapt.job import nucleo
from vapt.render import contrato as mc
from vapt.render import execucao, linkados
from vapt.specs import digitados, importar
from vapt.tela import atos as ta
from vapt.tela import estado as te
from vapt.tela import servidor as ts
from vapt.vocabulario import motivos as vmot
from vapt.vocabulario import origem_do_disparo as vori
from sinteticos import kv_a_b as kv

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')

DA, FIXTURE = vori.ORIGEM_DA, vori.ORIGEM_FIXTURE
# a origem fora do registro: o esquema deixa faltar em linkados, parametros e aprovacao
AUSENTE = None
TERMINAL, TELA, MEDICAO = vori.MEIO_TERMINAL, vori.MEIO_TELA, vori.MEIO_MEDICAO
RECUSA = 'confirmacao_de_fixture_de_teste'
PS = 'FonteInventada-Bold'
SHA_FALSO = '0' * 64  # numero-neutro: um sha256 qualquer, so para o arquivo seguir o esquema
DIGITADO = (640, 320)  # numero-neutro: a medida do formato digitado, dentro dos limites do motor
VALORES = {'rotacao_sentido': 'horario', 'condicao': 'hospedado', 'borda_1px': True, 'cor_de_achatamento': '#ffffff'}
CAMPOS_OUTROS = ('condicao', 'borda_1px', 'cor_de_achatamento')
# o ato da tela que declara o texto como imagem
ATO_DO_TEXTO = 'texto_como_imagem'
# as fases que a declaracao de texto como imagem refaz, na ordem da esteira
FASES_DO_TEXTO = ('fontes', 'laudo-fontes', 'ds')

# ------------------------------------------------------------------ a tabela
# Cada linha: o par gravado e o que cada lugar devolve. True: o lugar trata o registro como do modo de teste.

# briefing/linkados-confirmados.json, confirmado_por. Colunas: portao (confirmacao_de_teste), contrato (montar).
LINKADOS = [
    (DA, TERMINAL, False, False),
    (DA, TELA, False, False),
    (DA, MEDICAO, False, False),  # o motor nao grava; a origem decide sozinha
    (FIXTURE, TERMINAL, True, True),
    (FIXTURE, TELA, True, True),
    (FIXTURE, MEDICAO, True, True),
    (AUSENTE, TERMINAL, True, True),  # a confirmacao sem origem gravada nao vale como do DA
    (AUSENTE, TELA, True, True),
    (AUSENTE, MEDICAO, True, True),
]

# specs/confirmacoes.json, acao com por e meio (por e obrigatorio). Colunas: portao, contrato.
SPEC = [
    (DA, TERMINAL, False, False),
    (DA, TELA, False, False),
    (DA, MEDICAO, False, False),  # o motor nao grava; o por decide sozinho
    (FIXTURE, TERMINAL, True, True),
    (FIXTURE, TELA, True, True),
    (FIXTURE, MEDICAO, True, True),
]

# parametros/entrega.json, confirmado_por do sentido do giro. Colunas: portao (o job inteiro), painel
# (nucleo_aprovar.situacao, sentido_de_teste do formato).
GIRO = [
    (DA, TERMINAL, False, False),
    (DA, TELA, False, False),
    (DA, MEDICAO, False, True),  # o portao nao olha o meio; o painel olha
    (FIXTURE, TERMINAL, True, True),
    (FIXTURE, TELA, True, True),
    (FIXTURE, MEDICAO, True, True),
    (AUSENTE, TERMINAL, False, False),  # o parametro sem origem conta como do DA
    (AUSENTE, TELA, False, False),
    (AUSENTE, MEDICAO, False, True),  # o portao nao olha o meio; o painel olha
]

# os outros tres campos de parametros/entrega.json: o portao olha cada um como o giro; o painel so olha o giro
OUTROS = [
    (DA, TERMINAL, False, False),
    (DA, TELA, False, False),
    (DA, MEDICAO, False, False),
    (FIXTURE, TERMINAL, True, False),
    (FIXTURE, TELA, True, False),
    (FIXTURE, MEDICAO, True, False),
    (AUSENTE, TERMINAL, False, False),
    (AUSENTE, TELA, False, False),
    (AUSENTE, MEDICAO, False, False),
]

# (campo, origem, meio, portao, painel)
PARAMETROS = [('rotacao_sentido',) + linha for linha in GIRO] + \
    [(campo,) + linha for campo in CAMPOS_OUTROS for linha in OUTROS]

# briefing/formatos-digitados.json: origem do formato e meio de decidido_por (origem obrigatoria). Colunas: portao,
# contrato, tela (o campo 'teste' da lista do passo 1).
DIGITADOS = [
    (DA, TELA, False, False, False),
    (DA, MEDICAO, False, False, False),
    (FIXTURE, TELA, True, True, True),
    (FIXTURE, MEDICAO, True, True, True),
]

# a declaracao de texto como imagem: a origem do bloco de fontes/conferencia.json e a da face de
# briefing/texto-como-imagem.json, com o meio de decidido_por (origem obrigatoria nos dois). Colunas: contrato (o
# bloqueio no contrato da origem), tela (o campo 'teste' da declaracao), portao (o portao nao olha esta declaracao).
TEXTO = [
    (DA, TELA, False, False, False),
    (DA, MEDICAO, False, False, False),
    (FIXTURE, TELA, True, True, False),
    (FIXTURE, MEDICAO, True, True, False),
]

# briefing/aprovacao.json, aprovado_por. Colunas: portao (aprovacao_de_teste no conferir da entrega), painel
# (nucleo_aprovar.situacao do job do DA).
APROVACAO = [
    (DA, TERMINAL, False, False),
    (DA, TELA, False, False),
    (DA, MEDICAO, True, True),
    (FIXTURE, TERMINAL, True, True),
    (FIXTURE, TELA, True, True),
    (FIXTURE, MEDICAO, True, True),
    (AUSENTE, TERMINAL, False, False),  # o registro do terminal sem origem gravada conta como do DA
    (AUSENTE, TELA, False, False),
    (AUSENTE, MEDICAO, True, True),
]

# a confirmacao da familia nas composicoes do briefing (origem obrigatoria, meio tela ou medicao). Colunas: entrega
# (familia_sem_confirmacao com so_do_da), render (sem so_do_da: o modo de teste vale).
FAMILIA = [
    (DA, TELA, False, False),
    (DA, MEDICAO, True, False),
    (FIXTURE, TELA, True, False),
    (FIXTURE, MEDICAO, True, False),
]


# ------------------------------------------------------------------ apoio
def _por(meio, origem):
    """O registro do Disparo como o motor grava, com a origem fora quando AUSENTE."""
    r = adis.registro(meio=meio)
    if origem is not AUSENTE:
        r['origem'] = origem
    return r


def _gravar(job, rel, dados, esquema):
    (job / rel).parent.mkdir(parents=True, exist_ok=True)
    contratos.gravar(job / rel, dados, esquema)


def _apagar(job, *rels):
    for rel in rels:
        (job / rel).unlink(missing_ok=True)


def _linkados(por):
    return {'esquema': mc.ESQUEMA_LINKADOS, 'laudo_sha256': SHA_FALSO, 'kv_sha256': SHA_FALSO,
            'linkados': [{'unique_id': 'uuid-rede', 'layer_ids': [1], 'arquivo': 'entrada/campanha/rede.png',
                          'sha256': SHA_FALSO, 'bytes': 1, 'confirmado_por': por}]}


def _acoes(origem, meio):
    return {'esquema': importar.ESQUEMA_CONFIRMACOES,
            'acoes': [{'n': 1, 'acao': 'escolher_tipos', 'formato': 'mesma', 'tipos': ['png'], 'por': origem,
                       'meio': meio, 'em': adis.QUANDO}]}


def _parametros(campo, por, fid='mesma'):
    return {'esquema': portao.ESQUEMA_PARAMETROS,
            'formatos': {fid: {campo: {'valor': VALORES[campo], 'confirmado_por': por}}}}


def _digitados(job, origem, meio):
    largura, altura = DIGITADO
    return {'esquema': digitados.ESQUEMA, 'job_id': nucleo.ler_estado(job)['job_id'],
            'formatos': [{'largura': largura, 'altura': altura, 'origem': origem,
                          'decidido_por': adis.registro(meio=meio)}],
            'historico': []}


# os quatro arquivos que portao.confirmacao_de_teste le: (caminho, esquema, dados de uma linha da tabela)
ARQUIVOS = {
    'linkado': (mc.ARQUIVO_LINKADOS, mc.ESQUEMA_LINKADOS),
    'spec': (importar.ARQUIVO_CONFIRMACOES, importar.ESQUEMA_CONFIRMACOES),
    'parametro': (portao.ARQUIVO_PARAMETROS, portao.ESQUEMA_PARAMETROS),
    'digitado': (digitados.ARQUIVO, digitados.ESQUEMA),
}


def _so_este(job, tipo, dados):
    """Grava so o arquivo do tipo, pelo esquema, e tira os outros tres."""
    _apagar(job, *(rel for rel, _e in ARQUIVOS.values()))
    rel, esquema = ARQUIVOS[tipo]
    _gravar(job, rel, dados, esquema)


def _linhas_do_portao(job):
    """(tipo, rotulo, dados, portao) de cada linha da tabela que portao.confirmacao_de_teste le."""
    for origem, meio, esperado, _c in LINKADOS:
        yield 'linkado', (origem, meio), _linkados(_por(meio, origem)), esperado
    for origem, meio, esperado, _c in SPEC:
        yield 'spec', (origem, meio), _acoes(origem, meio), esperado
    for campo, origem, meio, esperado, _p in PARAMETROS:
        yield 'parametro', (campo, origem, meio), _parametros(campo, _por(meio, origem)), esperado
    for origem, meio, esperado, _c, _t in DIGITADOS:
        yield 'digitado', (origem, meio), _digitados(job, origem, meio), esperado


def _codigos(falhas):
    return [f['codigo'] for f in falhas]


def _bloqueios(job):
    return {b['codigo'] for b in mc.montar(job)[1]}


def _do_da(job):
    """O cabecalho do briefing com a origem do DA: o portao da entrega passa da origem do briefing e chega na
    confirmacao_de_teste."""
    acad.mexer_briefing(job, lambda b: b['cabecalho'].update(origem=DA, meio=TERMINAL))


def _aprovar_no_modo_de_teste(job, formatos):
    sessao = humano.abrir_sessao_tela(teste=True)
    try:
        with nucleo.Trava(job):
            conf = nucleo_aprovar.conferir(job, formatos)
            d = humano.exigir_tela('aprovar', sessao, confirmado=True)
            nucleo_aprovar.confirmar(job, formatos, nucleo_aprovar.vista(conf), d)
    finally:
        humano.fechar_sessao_tela(sessao)


def _aprovado_por(job, fid, por):
    """Troca o aprovado_por do registro do formato e refaz o selo dele, como um registro gravado com esse Disparo."""
    dados = aprovacao.ler(job)
    reg = dados['formatos'][fid]
    reg['aprovado_por'] = por
    reg['registro_sha256'] = aprovacao.selo(reg)
    _gravar(job, aprovacao.ARQUIVO, dados, aprovacao.ESQUEMA)


def _declaracao(job, origem, meio):
    """A declaracao de texto como imagem com a origem dada: no bloco de fontes/conferencia.json e na face de
    briefing/texto-como-imagem.json, com o meio dado. As fases que ela alimenta e o cabecalho do briefing ficam em
    dia (so a marca muda), como o ato da tela deixa."""
    conf = contratos.ler(job / conferencia.ARQUIVO, conferencia.ESQUEMA)
    conf['texto_como_imagem']['origem'] = origem
    _gravar(job, conferencia.ARQUIVO, conf, conferencia.ESQUEMA)
    decl = ci.ler(job)
    for face in decl['faces']:
        face['origem'] = origem
        face['decidido_por']['meio'] = meio
    _gravar(job, ci.ARQUIVO, decl, ci.ESQUEMA)
    for fase in FASES_DO_TEXTO:
        nucleo.renovar_fase(job, fase)
    acad.mexer_briefing(job, lambda b: b['cabecalho'].update(mb.hashes_atuais(job)))
    assert nucleo.fases_invalidas(job) == set()


def _servidor_do_texto(job, teste):
    return ts.ServidorTela(asrv.conteudo(), pasta=job, modo_teste=teste, atos=ta.atos_do_job(job)).iniciar()


def _declarar_pela_tela(job, teste):
    """A declaracao de texto como imagem pela rota generica dos atos da tela: com teste, o Disparo do modo de teste;
    sem, o da tela do DA (o ambiente sem as marcas do Claude)."""
    with pytest.MonkeyPatch.context() as mp:
        adis.ambiente_limpo(mp)
        s = _servidor_do_texto(job, teste)
        try:
            biscoito = asrv.entrar(s)
            codigo, p = asrv.pedir_ato(s, biscoito, nome=ATO_DO_TEXTO, dados={'nome_ps': PS, 'acao': 'declarar'})
            assert codigo == 200, codigo  # numero-neutro: codigo HTTP
            c2 = asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                               cookie=biscoito)[0]
            assert c2 == 200, c2  # numero-neutro: codigo HTTP
        finally:
            s.parar()


def _briefing_do_kv_a(job, base):
    """O briefing do KV A (funcoes, regras e tres formatos), com o cabecalho do DA, e a derivacao gravada."""
    laudo = contratos.ler(job / mb.ARQUIVO_LAUDO, 'laudo/1')
    por_nome = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    ids = {papel: por_nome[nome] for papel, nome in kv.NOMES.items()}
    b = ap.briefing(funcoes={ids[papel]: f for papel, f in kv.FUNCOES.items()},
                    regras=dict(ap.REGRAS, **{f: r for f, (r, _x, _y) in kv.USADAS.items()}),
                    ancoras=dict(ap.ANCORAS, **{f: (x, y) for f, (_r, x, y) in kv.USADAS.items()}),
                    formatos=[ap.formato(i, w, h, rotacao={'graus': 0, 'sentido': None}) for i, w, h in kv.FORMATOS])
    b.pop('cabecalho')
    b.pop('job_id')
    arq = base / 'fixture-rede.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    mb.importar_teste(job, arq)
    _do_da(job)
    nd.derivar(job)


def _renderizar_do_da(job, formato):
    with adis.console_do_da():
        return execucao.renderizar(job, disparo=humano.exigir('render'), formato=formato)


# ------------------------------------------------------------------ jobs
@pytest.fixture
def job_da(renderizado, tmp_path):
    """O job renderizado de apoio.aprovar com o cabecalho do briefing do DA."""
    job = ajob.copiar_job(renderizado, tmp_path)
    _do_da(job)
    return job


@pytest.fixture
def job_aprovado(renderizado, tmp_path):
    """O job renderizado com perto e mesma aprovados e o aprovado_por do DA na tela."""
    job = ajob.copiar_job(renderizado, tmp_path)
    _aprovar_no_modo_de_teste(job, ['perto', 'mesma'])
    for fid in ('perto', 'mesma'):
        _aprovado_por(job, fid, _por(TELA, DA))
    return job


@pytest.fixture(scope='module')
def base_linkado(tmp_path_factory):
    """O PSD com um linkado, o arquivo da campanha confirmado pelo DA no terminal e o contrato sem bloqueio."""
    base = tmp_path_factory.mktemp('rede-modo-teste-linkado')
    psd, campanha, _dados = rap.linkado_com_campanha(base / 'origem')
    job = rap.job_revisao(base, psd, campanha=campanha, fontes=False)
    linkados.confirmar(job, 'uuid-linkado-sintetico', 'entrada/campanha/arte-linkada.png',
                       disparo=adis.disparo('linkado confirmar'))
    assert _bloqueios(job) == set()
    return job


@pytest.fixture
def job_linkado(base_linkado, tmp_path):
    return ajob.copiar_job(base_linkado, tmp_path)


@pytest.fixture(scope='module')
def base_kv_a(tmp_path_factory):
    """O job do KV A sem arquivo de fonte: o titulo e o apoio sao texto vivo na fonte PS."""
    base = tmp_path_factory.mktemp('rede-modo-teste-kv-a')
    job = base / 'job'
    nucleo.criar(job, kv.psd(base / 'origem' / 'kv-a.psd', 'a', PS))
    assert nucleo.proxima(job, todas=True).codigo == 0
    return job


@pytest.fixture(scope='module')
def texto_do_da(base_kv_a, tmp_path_factory):
    """O KV A com a declaracao do DA pela tela, o briefing do DA derivado e o formato p800 renderizado."""
    base = tmp_path_factory.mktemp('rede-modo-teste-texto')
    job = base / 'job'
    shutil.copytree(base_kv_a, job)
    _declarar_pela_tela(job, teste=False)
    _briefing_do_kv_a(job, base)
    _renderizar_do_da(job, 'p800')
    return job


@pytest.fixture
def job_texto(texto_do_da, tmp_path):
    return ajob.copiar_job(texto_do_da, tmp_path)


# ------------------------------------------------------------------ a) a tabela cobre os pares validos
def _esquema(nome):
    return json.loads((ajob.PASTA_MOTOR / 'schemas' / ('%s.json' % nome)).read_text(encoding='utf-8'))


def _pares(origem_obrigatoria, meios):
    origens = list(_esquema('vocabulario-1')['$defs']['origem_do_disparo']['enum'])
    return set(product(origens + ([] if origem_obrigatoria else [AUSENTE]), meios))


def _por_do_esquema(no):
    return 'origem' in no['required'], no['properties']['meio']['enum']


def test_a_tabela_tem_todo_par_valido_pelo_esquema_e_so_ele():
    lk = _esquema('linkados-confirmados-1')['properties']['linkados']['items']['properties']['confirmado_por']
    assert {(o, m) for o, m, *_r in LINKADOS} == _pares(*_por_do_esquema(lk))
    acao = _esquema('spec-confirmacoes-1')['properties']['acoes']['items']
    assert {(o, m) for o, m, *_r in SPEC} == _pares('por' in acao['required'], acao['properties']['meio']['enum'])
    campos = _esquema('parametros-entrega-1')['properties']['formatos']['additionalProperties']['properties']
    assert sorted(campos) == sorted(VALORES)
    for campo, no in campos.items():
        assert {(o, m) for c, o, m, *_r in PARAMETROS if c == campo} == \
            _pares(*_por_do_esquema(no['properties']['confirmado_por'])), campo
    dg = _esquema('formatos-digitados-1')
    assert 'origem' in dg['properties']['formatos']['items']['required']
    assert {(o, m) for o, m, *_r in DIGITADOS} == _pares(True, dg['$defs']['por']['properties']['meio']['enum'])
    tx = _esquema('texto-como-imagem-1')
    bloco = _esquema('conferencia-fontes-1')['properties']['texto_como_imagem']
    assert 'origem' in tx['properties']['faces']['items']['required'] and 'origem' in bloco['required']
    assert {(o, m) for o, m, *_r in TEXTO} == _pares(True, tx['$defs']['por']['properties']['meio']['enum'])
    ap_ = _esquema('aprovacao-2')['properties']['formatos']['additionalProperties']['properties']['aprovado_por']
    assert {(o, m) for o, m, *_r in APROVACAO} == _pares(*_por_do_esquema(ap_))
    comp = _esquema('briefing-1')['properties']['composicoes']['items']['properties']['confirmacao']['oneOf'][1]
    assert {(o, m) for o, m, *_r in FAMILIA} == _pares(*_por_do_esquema(comp))


# ------------------------------------------------------------------ b) cada lugar, pela tabela
def test_portao_da_entrega_recusa_o_job_inteiro_nas_linhas_de_teste(job_da):
    """portao.confirmacao_de_teste nos linkados, nas acoes de spec, nos quatro campos dos parametros e nos digitados;
    o conferir da entrega devolve o codigo no briefing e em cada formato."""
    ids = aapr.IDS
    divergencias = []
    for tipo, rotulo, dados, teste in _linhas_do_portao(job_da):
        _so_este(job_da, tipo, dados)
        codigo = portao.confirmacao_de_teste(job_da)
        conf = portao.conferir(job_da, aprovacao=False, final=False)
        por_formato = {fid: _codigos(conf['formatos'][fid]['falhas']) for fid in ids}
        if teste:
            certo = codigo == RECUSA and conf['briefing'] == RECUSA and \
                por_formato == {fid: [RECUSA] for fid in ids}
        else:
            certo = codigo is None and conf['briefing'] is None and \
                not any(RECUSA in c for c in por_formato.values())
        if not certo:
            divergencias.append((tipo, rotulo, teste, codigo, conf['briefing'], por_formato))
    assert divergencias == []


def test_contrato_da_origem_bloqueia_linkado_spec_e_digitado_de_teste_e_a_tela_marca_o_digitado(job_linkado):
    """contrato.montar: linkado_confirmado_no_modo_de_teste, spec_confirmada_no_modo_de_teste e
    formato_digitado_no_modo_de_teste; e o campo 'teste' do digitado no passo 1 (digitados.na_tela)."""
    arq = job_linkado / mc.ARQUIVO_LINKADOS
    original = contratos.ler(arq, mc.ESQUEMA_LINKADOS)
    divergencias = []
    for origem, meio, _p, teste in LINKADOS:
        d = copy.deepcopy(original)
        d['linkados'][0]['confirmado_por'] = _por(meio, origem)
        _gravar(job_linkado, mc.ARQUIVO_LINKADOS, d, mc.ESQUEMA_LINKADOS)
        if ('linkado_confirmado_no_modo_de_teste' in _bloqueios(job_linkado)) is not teste:
            divergencias.append(('linkado', origem, meio, teste))
    _gravar(job_linkado, mc.ARQUIVO_LINKADOS, original, mc.ESQUEMA_LINKADOS)
    for origem, meio, _p, teste in SPEC:
        _gravar(job_linkado, importar.ARQUIVO_CONFIRMACOES, _acoes(origem, meio), importar.ESQUEMA_CONFIRMACOES)
        if ('spec_confirmada_no_modo_de_teste' in _bloqueios(job_linkado)) is not teste:
            divergencias.append(('spec', origem, meio, teste))
    _apagar(job_linkado, importar.ARQUIVO_CONFIRMACOES)
    for origem, meio, _p, teste, tela in DIGITADOS:
        _gravar(job_linkado, digitados.ARQUIVO, _digitados(job_linkado, origem, meio), digitados.ESQUEMA)
        if ('formato_digitado_no_modo_de_teste' in _bloqueios(job_linkado)) is not teste:
            divergencias.append(('digitado', origem, meio, teste))
        # a lista do passo 1, como te.lido a monta (o arquivo gravado a mao deixa a fase specs desatualizada, e
        # te.montar pararia nela)
        lista = digitados.na_tela(job_linkado)['lista']
        if [x['teste'] for x in lista] != [tela]:
            divergencias.append(('tela_digitado', origem, meio, tela, lista))
    assert divergencias == []


def test_texto_como_imagem_de_teste_bloqueia_o_contrato_da_origem_marca_a_tela_e_fica_fora_do_portao(job_texto):
    """contrato.montar (texto_como_imagem_no_modo_de_teste no contrato da origem), o campo 'teste' da declaracao
    no passo 1 (te.montar) e portao.confirmacao_de_teste, que nao le a declaracao."""
    divergencias = []
    for origem, meio, contrato, tela, portao_ in TEXTO:
        _declaracao(job_texto, origem, meio)
        if ('texto_como_imagem_no_modo_de_teste' in _bloqueios(job_texto)) is not contrato:
            divergencias.append(('contrato', origem, meio, contrato))
        declaradas = te.montar(job_texto)['estado']['lido']['textos_como_imagem']
        if [x['teste'] for x in declaradas] != [tela]:
            divergencias.append(('tela', origem, meio, tela, declaradas))
        if (portao.confirmacao_de_teste(job_texto) == RECUSA) is not portao_:
            divergencias.append(('portao', origem, meio, portao_))
    assert divergencias == []


def test_declaracao_sem_a_face_no_briefing_fica_marcada_como_de_teste(job_texto):
    """te.textos_como_imagem_na_tela: a face que vale no bloco de fontes/conferencia.json sem a sua linha em
    briefing/texto-como-imagem.json nao tem quem a decidiu, e a tela nao a conta como do DA."""
    laudo = contratos.ler(job_texto / 'laudo' / 'laudo.json', 'laudo/1')
    _declaracao(job_texto, vori.ORIGEM_DA, vori.MEIO_TELA)
    assert [x['teste'] for x in te.textos_como_imagem_na_tela(job_texto, laudo)['declaradas']] == [False]
    _apagar(job_texto, ci.ARQUIVO)
    assert [x['teste'] for x in te.textos_como_imagem_na_tela(job_texto, laudo)['declaradas']] == [True]


def test_aprovacao_de_teste_no_portao_e_no_painel(job_aprovado):
    """O conferir da entrega (aprovacao_de_teste, com o meio e a origem gravados) e nucleo_aprovar.situacao do job
    do DA (aceita_teste falso). A aprovacao do DA passa inteira; no job do modo de teste toda aprovacao vale."""
    divergencias = []
    for origem, meio, portao_, painel in APROVACAO:
        _aprovado_por(job_aprovado, 'mesma', _por(meio, origem))
        falhas = portao.conferir(job_aprovado, ['mesma'], origem=False, aprovacao=True)['formatos']['mesma']['falhas']
        esperado = [{'codigo': 'aprovacao_de_teste', 'medidas': {'meio': meio, 'origem': origem}}] if portao_ else []
        if [{'codigo': f['codigo'], 'medidas': f.get('medidas')} for f in falhas] != esperado:
            divergencias.append(('portao', origem, meio, portao_, falhas))
        sit = nucleo_aprovar.situacao(job_aprovado, aceita_teste=False)['mesma']
        if (sit['campos'] == ['aprovacao_de_teste']) is not painel or (sit['situacao'] == 'aprovado') is painel:
            divergencias.append(('painel', origem, meio, painel, sit))
        if nucleo_aprovar.situacao(job_aprovado)['mesma']['situacao'] != 'aprovado':
            divergencias.append(('painel_do_modo_de_teste', origem, meio))
    assert divergencias == []


def test_painel_derruba_so_o_formato_pelo_sentido_do_giro_de_teste(job_aprovado):
    """nucleo_aprovar.situacao: sentido_de_teste so no formato do registro, so pelo campo rotacao_sentido, com o meio
    olhado. O outro formato aprovado fica aprovado."""
    divergencias = []
    for campo, origem, meio, _p, painel in PARAMETROS:
        _gravar(job_aprovado, portao.ARQUIVO_PARAMETROS, _parametros(campo, _por(meio, origem)),
                portao.ESQUEMA_PARAMETROS)
        sit = nucleo_aprovar.situacao(job_aprovado, aceita_teste=False)
        if ('sentido_de_teste' in sit['mesma']['campos']) is not painel:
            divergencias.append((campo, origem, meio, painel, sit['mesma']))
        if sit['perto']['situacao'] != 'aprovado':
            divergencias.append((campo, origem, meio, 'perto', sit['perto']))
    assert divergencias == []


def test_familia_confirmada_so_vale_para_a_entrega_do_da_na_tela(job_da):
    """confirmacao.familia_sem_confirmacao com so_do_da (a entrega) e sem (o render e o aprovar), direto e pelo conferir
    da entrega e do aprovar."""
    divergencias = []
    for origem, meio, entrega, render in FAMILIA:
        def mexer(b):
            comp = next(c for c in b['composicoes'] if 'mesma' in c['formatos'])
            comp['confirmacao'] = dict(comp['confirmacao'], origem=origem, meio=meio, galeria=mg.GALERIA_VERSAO)
        acad.mexer_briefing(job_da, mexer)
        b = mb.ler(job_da)
        obtido = (mconf.familia_sem_confirmacao(b, 'mesma'),
                  mconf.familia_sem_confirmacao(b, 'mesma', so_do_da=False))
        na_entrega = _codigos(portao.conferir(job_da, ['mesma'], aprovacao=False, final=False)['formatos']['mesma']
                              ['falhas'])
        no_aprovar = _codigos(portao.conferir(job_da, ['mesma'], origem=False, aprovacao=False, final=False)
                              ['formatos']['mesma']['falhas'])
        if obtido != (entrega, render) or (vmot.FAMILIA_SEM_CONFIRMACAO in na_entrega) is not entrega or \
                (vmot.FAMILIA_SEM_CONFIRMACAO in no_aprovar) is not render:
            divergencias.append((origem, meio, (entrega, render), obtido, na_entrega, no_aprovar))
    assert divergencias == []


# ------------------------------------------------------------------ c) condicao, borda e cor do modo de teste
@pytest.mark.parametrize('campo', CAMPOS_OUTROS)
def test_campo_de_parametro_de_teste_recusa_a_entrega_e_sem_origem_nao(job_da, campo):
    """O portao olha todo campo de parametros/entrega.json, e nao so o giro: o campo com origem fixture_de_teste
    recusa o job inteiro com confirmacao_de_fixture_de_teste; o mesmo campo sem origem gravada nao recusa."""
    _gravar(job_da, portao.ARQUIVO_PARAMETROS, _parametros(campo, _por(MEDICAO, FIXTURE)), portao.ESQUEMA_PARAMETROS)
    conf = portao.conferir(job_da, aprovacao=False, final=False)
    assert conf['briefing'] == RECUSA
    assert {fid: _codigos(item['falhas']) for fid, item in conf['formatos'].items()} == \
        {fid: [RECUSA] for fid in aapr.IDS}
    _gravar(job_da, portao.ARQUIVO_PARAMETROS, _parametros(campo, _por(TERMINAL, AUSENTE)), portao.ESQUEMA_PARAMETROS)
    conf = portao.conferir(job_da, aprovacao=False, final=False)
    assert conf['briefing'] is None
    assert not any(RECUSA in _codigos(item['falhas']) for item in conf['formatos'].values())


# ------------------------------------------------------------------ d) o texto como imagem de teste na entrega
def test_texto_como_imagem_de_teste_cai_na_entrega_pelo_contrato_refeito_com_o_bloqueio(job_texto):
    """O DA declarou e renderizou p800; depois a declaracao ficou com a marca do modo de teste. O portao nao le a
    declaracao: o formato cai por contrato_desatualizado, com o bloqueio texto_como_imagem_no_modo_de_teste nas
    medidas, porque o contrato refeito do formato derivado leva os bloqueios do contrato da origem."""
    _declaracao(job_texto, FIXTURE, MEDICAO)
    assert 'texto_como_imagem_no_modo_de_teste' in _bloqueios(job_texto)
    assert [b['codigo'] for b in execucao.montar_contrato(job_texto, 'p800')[1]] == \
        ['texto_como_imagem_no_modo_de_teste']
    assert portao.confirmacao_de_teste(job_texto) is None
    conf = portao.conferir(job_texto, ['p800'], final=False)
    assert conf['briefing'] is None
    falhas = conf['formatos']['p800']['falhas']
    assert _codigos(falhas) == [vmot.FAMILIA_SEM_CONFIRMACAO, 'contrato_desatualizado', 'sem_aprovacao']
    assert falhas[1]['medidas'] == {'bloqueios': ['texto_como_imagem_no_modo_de_teste']}


def test_texto_como_imagem_declarado_no_modo_de_teste_bloqueia_o_render_do_formato_derivado(base_kv_a, tmp_path):
    """A declaracao do modo de teste que precede o render bloqueia o contrato da origem e o do formato derivado: o
    render de p800 recusa com texto_como_imagem_no_modo_de_teste e nao grava master, e o portao da entrega pede o
    master, a familia e a aprovacao do DA."""
    job = ajob.copiar_job(base_kv_a, tmp_path)
    _declarar_pela_tela(job, teste=True)
    assert ci.ler(job)['faces'][0]['origem'] == FIXTURE
    _briefing_do_kv_a(job, tmp_path)
    assert 'texto_como_imagem_no_modo_de_teste' in _bloqueios(job)
    with pytest.raises(execucao.ErroRender):
        _renderizar_do_da(job, mc.FORMATO_ORIGEM)
    with pytest.raises(execucao.ErroRender) as erro:
        _renderizar_do_da(job, 'p800')
    assert erro.value.motivo == 'bloqueio'
    assert [b['codigo'] for b in erro.value.medidas['bloqueios']] == ['texto_como_imagem_no_modo_de_teste']
    assert not (job / 'render' / 'p800' / 'master.png').exists()
    assert portao.confirmacao_de_teste(job) is None
    conf = portao.conferir(job, ['p800'], final=False)
    assert conf['briefing'] is None
    assert _codigos(conf['formatos']['p800']['falhas']) == \
        [vmot.FAMILIA_SEM_CONFIRMACAO, 'sem_master', 'sem_aprovacao']


# ------------------------------------------------------------------ e) as polaridades de proposito
def test_polaridades_de_proposito_ficam_escritas_na_tabela():
    todos = object()

    def coluna(tabela, i, origem=todos, meio=todos):
        return {linha[i] for linha in tabela if (origem is todos or linha[0] == origem) and
                (meio is todos or linha[1] == meio)}
    # linkado sem origem: teste no portao e no contrato
    assert coluna(LINKADOS, 2, AUSENTE) == coluna(LINKADOS, 3, AUSENTE) == {True}
    # parametro sem origem: do DA no portao, em todo campo
    assert {p for _c, o, _m, p, _pn in PARAMETROS if o is AUSENTE} == {False}
    # aprovacao sem origem: do DA, menos no meio medicao
    assert coluna(APROVACAO, 2, AUSENTE, TERMINAL) == coluna(APROVACAO, 2, AUSENTE, TELA) == {False}
    assert coluna(APROVACAO, 3, AUSENTE, TERMINAL) == coluna(APROVACAO, 3, AUSENTE, TELA) == {False}
    # o giro no portao: os quatro campos, so pela origem fixture, sem olhar o meio
    assert {campo for campo, *_r in PARAMETROS} == set(VALORES)
    assert all(p is (o == FIXTURE) for _c, o, _m, p, _pn in PARAMETROS)
    # o painel: so o sentido do giro, com o meio olhado
    assert all(not pn for c, _o, _m, _p, pn in PARAMETROS if c != 'rotacao_sentido')
    assert all(pn is (m == MEDICAO or o == FIXTURE) for c, o, m, _p, pn in PARAMETROS if c == 'rotacao_sentido')
    # a familia: so (da, tela) vale para a entrega; o render aceita todas
    assert [(o, m) for o, m, entrega, _r in FAMILIA if not entrega] == [(DA, TELA)]
    assert coluna(FAMILIA, 3) == {False}
