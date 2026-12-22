# -*- coding: utf-8 -*-
"""Rede do ritual das fases: o ato do DA na tela refaz a fase no proprio processo e so a deixa em dia se ela estava.

Tudo entra pela tela (os atos de vapt.tela.atos, numa sessao de teste) e sai pelo que fica gravado: o estado.json, as
fases invalidas pela API do job, os eventos do log na ordem em que entram e os arquivos de cada fase. Nenhum nome do
motor e trocado. Os cinco atos que refazem fase: confirmar um valor de spec, confirmar em lote, escolher o tipo de
arquivo, os formatos digitados e o texto como imagem.
  - a fase em dia no comeco do ato fica em dia no fim, com o mesmo registro e um evento fase_renovada por refacao;
  - o ato que o motor recusa depois de refazer a fase (o rascunho refeito diz outra coisa que o gravado) nao grava
    acao, e a fase fica em dia;
  - a fase desatualizada continua desatualizada, com o registro intacto e sem evento fase_renovada;
  - o bloqueio gravado fica como estava em specs e so troca em fontes;
  - o texto como imagem refaz a segunda passada do laudo e o design system so quando a fase de cada um estava em dia;
  - os formatos digitados gravam o evento deles e so depois refazem a fase: o log guarda o evento mesmo quando a
    refacao quebra.
Mais dois caminhos que refazem a fase specs fora da tela: a sessao do terminal (spec confirmar) refaz e nao renova;
a conferencia dos pacotes, quando so o mapeamento do Claude saiu, refaz, renova e mantem o bloqueio.
Os cinco atos e a sessao gravam sob a trava do job: com ela tomada, recusam como ocupado e nada muda na pasta.
Tudo sintetico: as folhas de apoio.specs com o PSD e a fonte de autoteste de apoio.partida, e o KV A de
sinteticos.kv_a_b com a fonte inventada que falta no job.
"""
import copy
import json

import pytest

from apoio import disparo as adis
from apoio import job as ajob
from apoio import lido as alid
from apoio import partida as apar
from apoio import servidor as asrv
from apoio import specs as sap
from vapt import arquivos, caminhos_do_job, contratos, estado_do_job
from vapt.fontes import como_imagem
from vapt.job import fases as mod_fases
from vapt.job import nucleo
from vapt.resultado import Codigo
from vapt.specs import confirmar
from vapt.specs import digitados
from vapt.specs import modelo as sm
from vapt.sugestao import pacote
from vapt.tela import estado as te
from vapt.vocabulario import origem_do_disparo as vori
from sinteticos import kv_a_b as kv

# as folhas de apoio.partida e mais duas fichas: a vertical e as orientacoes, que trazem o peso por tag de duas fontes
FOLHAS = dict(apar.FOLHAS, **{'globo/vertical.html': sap.html_vertical(),
                              'globo/orientacoes.html': sap.html_orientacoes()})
MAPEAMENTO = caminhos_do_job.MAPEAMENTO_SPECS
RASCUNHO = caminhos_do_job.RASCUNHO_SPECS
CONFIRMACOES = caminhos_do_job.CONFIRMACOES_SPECS
CONFERENCIA = caminhos_do_job.CONFERENCIA_FONTES
LAUDO_FONTES = caminhos_do_job.LAUDO_FONTES
DS = caminhos_do_job.DS
PS = 'FonteInventada-Bold'
DIGITADO = '970x250'
# o bloqueio posto a mao no registro de specs: so ele mostra que a renovacao da fase mantem o bloqueio gravado
BLOQUEIO = {'situacao': 'bloqueado', 'o_que_fazer': 'Bloqueio posto pelo teste.', 'contagens': {'n': 1}}
# os campos do registro que a renovacao refaz; os outros ficam como a fase rodou no job proxima
REFEITOS = ('hash_entradas', 'hash_saidas', 'fim')


# ------------------------------------------------------------------ apoio
@pytest.fixture(scope='module')
def base_specs(tmp_path_factory):
    """O job sintetico com todas as fases em dia, folhas com valores simples e um peso divergente."""
    job, _funcoes = apar.criar(tmp_path_factory.mktemp('rede-ritual-specs'), folhas=FOLHAS)
    assert nucleo.fases_invalidas(job) == set()
    return job


@pytest.fixture
def job(base_specs, tmp_path):
    return ajob.copiar_job(base_specs, tmp_path)


@pytest.fixture(scope='module')
def base_kv_a(tmp_path_factory):
    """O job do KV A sem o arquivo da fonte: todas as fases em dia e a fase fontes com bloqueio."""
    base = tmp_path_factory.mktemp('rede-ritual-fontes')
    job = base / 'job'
    nucleo.criar(job, kv.psd(base / 'origem' / 'kv-a.psd', 'a', PS))
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    assert nucleo.fases_invalidas(job) == set() and _registro(job, 'fontes').get('bloqueio')
    return job


@pytest.fixture
def job_kv_a(base_kv_a, tmp_path):
    return ajob.copiar_job(base_kv_a, tmp_path)


def _ato(job, nome, dados):
    """Pede o ato pela rota da tela, numa sessao de teste, e confirma. (codigo do pedido, codigo da confirmacao,
    resposta do ato)."""
    s = alid.servidor(job)
    try:
        biscoito = asrv.entrar(s)
        codigo, p = asrv.pedir_ato(s, biscoito, nome=nome, dados=dados)
        if codigo != 200:
            return codigo, None, None
        c2, _cab, corpo = asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'},
                                        cookie=biscoito)
        return codigo, c2, (json.loads(corpo) if c2 == 200 else None)
    finally:
        s.parar()


def _linhas(job):
    arq = job / caminhos_do_job.LOG
    return [json.loads(x) for x in arq.read_text(encoding='utf-8').splitlines() if x.strip()]


def _eventos_desde(job, marca):
    """Os eventos do motor gravados depois da marca, sem a hora. As linhas de rastro (com quadros) ficam fora."""
    return [{k: v for k, v in e.items() if k != 'quando'} for e in _linhas(job)[marca:] if 'quadros' not in e]


def _registro(job, fase):
    return copy.deepcopy(nucleo.ler_estado(job)['fases'][fase])


def _sha(job, rel):
    return arquivos.sha256_arquivo(job / rel)


def _acoes(job):
    arq = job / CONFIRMACOES
    return json.loads(arq.read_text(encoding='utf-8'))['acoes'] if arq.is_file() else []


def _por_campo(job, campo, sufixo=''):
    """O valor pendente do campo (nome para o DA), no formato cuja chave termina no sufixo."""
    return next(x for x in te.specs_pendentes(job) if x['campo'] == campo and not x['leituras']
                and x['onde'].endswith(sufixo))


def _divergente(job):
    return next(x for x in te.specs_pendentes(job) if x['leituras'])


def _valor_gravado(doc, valor_id):
    return sm.indice_de_valores(doc)[valor_id][2]


def _rascunho_a_mao(job, mexer):
    """Mexe no rascunho gravado e grava as saidas da fase specs como estao, como os testes que renovam a fase a mao
    (apoio.aprovar): a fase segue em dia, e a tela le um rascunho que a refacao do ato nao repete."""
    arq = job / RASCUNHO
    doc = contratos.ler(arq, 'spec/1')
    mexer(doc)
    contratos.gravar(arq, doc, 'spec/1')
    estado = nucleo.ler_estado(job)
    estado['fases']['specs']['hash_saidas'] = nucleo.hashes_das_saidas(job, mod_fases.FASE_SPECS)
    nucleo.gravar_estado(job, estado)
    assert nucleo.fases_invalidas(job) == set()


def _bloqueio_em_specs(job):
    estado = nucleo.ler_estado(job)
    estado['fases']['specs']['bloqueio'] = dict(BLOQUEIO)
    nucleo.gravar_estado(job, estado)


def _specs_desatualizada(job):
    """O Claude grava o mapeamento das specs: a entrada nova deixa a fase specs fora de dia, como no job real."""
    (job / MAPEAMENTO).parent.mkdir(parents=True, exist_ok=True)
    contratos.gravar(job / MAPEAMENTO, {'esquema': 'mapeamento-specs/1', 'propostas': []}, 'mapeamento-specs/1')
    assert 'specs' in nucleo.fases_invalidas(job)


def _regravar_com_outro_recuo(job, rel):
    """O mesmo JSON com outro recuo: o conteudo fica, o sha muda, e a fase dona do arquivo sai de dia."""
    arq = job / rel
    sha = _sha(job, rel)
    arquivos.tornar_gravavel(arq)
    arq.write_text(json.dumps(json.loads(arq.read_text(encoding='utf-8')), ensure_ascii=False, indent=3),
                   encoding='utf-8')
    assert _sha(job, rel) != sha


# ------------------------------------------------------------------ os quatro atos de specs
def _pedido_valor(job):
    return 'spec_valor', {'valor_id': _por_campo(job, 'dimensão', '640x320')['valor_id']}


def _pedido_lote(job):
    return 'spec_valores', {'valor_ids': [x['valor_id'] for x in te.specs_pendentes(job) if x['em_lote']][:3]}


def _pedido_tipos(job):
    # o tipo so e pedido no formato com a medida confirmada: o primeiro clique confirma a medida, em dia
    assert _ato(job, *_pedido_valor(job))[:2] == (200, 200)
    return 'spec_tipos', {'formatos': [x['chave'] for x in te.formatos_sem_tipo(job)], 'tipos': ['jpg']}


def _pedido_digitados(_job):
    return 'formatos_digitados', {'acao': 'acrescentar', 'texto': DIGITADO}


PEDIDOS = {'valor': _pedido_valor, 'lote': _pedido_lote, 'tipos': _pedido_tipos, 'digitados': _pedido_digitados}
RENOVADA = {'evento': 'fase_renovada', 'fase': 'specs'}


def _eventos_do_ato(ato, n_confirmados):
    """Os eventos de cada ato de specs, na ordem do log, com a fase em dia."""
    if ato == 'digitados':
        return [{'evento': 'formatos_digitados', 'acao': 'acrescentar', 'formatos': 1, 'origem': 'fixture_de_teste'},
                RENOVADA]
    extra = {'valor': {}, 'lote': {'lote': True}, 'tipos': {'tipos_de_arquivo': True}}[ato]
    n_acoes = 3 if ato == 'lote' else 1  # numero-neutro: os valores do pedido
    return [RENOVADA, RENOVADA, dict({'evento': 'specs_confirmadas', 'n_acoes': n_acoes}, **extra,
                                     n_confirmados=n_confirmados)]


def _confirmados_no_rascunho(job):
    return contratos.ler(job / RASCUNHO, 'spec/1')['resumo']['valores_confirmados']


def _conferir_o_ato_no_rascunho(job, ato, dados):
    """O rascunho gravado sai da refacao com o ato: a tela ve o que o DA acabou de fazer."""
    if ato in ('valor', 'lote'):
        ids = dados['valor_ids'] if ato == 'lote' else [dados['valor_id']]
        assert not set(ids) & {x['valor_id'] for x in te.specs_pendentes(job)}
    elif ato == 'tipos':
        por_chave = {x['chave']: x['tipos'] for x in te.formatos_sem_tipo(job)}
        assert all(por_chave.get(c) == dados['tipos'] for c in dados['formatos']), por_chave
    else:
        doc = contratos.ler(job / RASCUNHO, 'spec/1')
        assert any((f.get('chave') or '').endswith(DIGITADO) for f in doc['formatos'])


@pytest.mark.parametrize('ato', sorted(PEDIDOS))
def test_ato_com_specs_em_dia_renova_a_fase_e_mantem_o_registro(job, ato):
    """a, d e f: a fase specs em dia fica em dia; o registro guarda tudo o que o job proxima gravou, inclusive o
    bloqueio, e so troca os hashes e o fim; um fase_renovada por refacao, na ordem do log."""
    nome, dados = PEDIDOS[ato](job)
    _bloqueio_em_specs(job)
    registro = _registro(job, 'specs')
    marca = len(_linhas(job))
    codigo, c2, resposta = _ato(job, nome, dados)
    assert (codigo, c2) == (200, 200) and resposta
    assert nucleo.fases_invalidas(job) == set()
    depois = _registro(job, 'specs')
    assert set(depois) == set(registro)
    assert {k: v for k, v in depois.items() if k not in REFEITOS} == \
        {k: v for k, v in registro.items() if k not in REFEITOS}
    assert depois['bloqueio'] == BLOQUEIO and depois['situacao'] == 'concluida'
    assert depois['fim'] >= registro['fim'] and depois['hash_entradas'] != registro['hash_entradas']
    _conferir_o_ato_no_rascunho(job, ato, dados)
    assert _eventos_desde(job, marca) == _eventos_do_ato(ato, _confirmados_no_rascunho(job))


@pytest.mark.parametrize('ato', sorted(PEDIDOS))
def test_ato_com_specs_desatualizada_nao_renova(job, ato):
    """c e f: com a fase specs fora de dia (o mapeamento novo do Claude), o ato grava e refaz: o rascunho gravado
    mostra o ato e o evento conta os confirmados dele. A fase continua desatualizada, o registro fica igual e o log
    nao ganha fase_renovada."""
    nome, dados = PEDIDOS[ato](job)
    _specs_desatualizada(job)
    registro = _registro(job, 'specs')
    acoes = len(_acoes(job))
    marca = len(_linhas(job))
    assert _ato(job, nome, dados)[:2] == (200, 200)
    assert 'specs' in nucleo.fases_invalidas(job)
    assert _registro(job, 'specs') == registro
    _conferir_o_ato_no_rascunho(job, ato, dados)
    sem_renovar = [e for e in _eventos_do_ato(ato, _confirmados_no_rascunho(job)) if e != RENOVADA]
    assert _eventos_desde(job, marca) == sem_renovar
    assert len(_acoes(job)) > acoes or ato == 'digitados'


def test_fases_em_dia_mede_antes_e_so_renova_a_que_estava_em_dia(job):
    """job.nucleo.FasesEmDia, sem a tela: a medida sai na criacao, igual a fase_valida de cada fase pedida, e nao
    muda depois. renovar grava so a fase que estava em dia; a outra fica como esta, sem fase_renovada no log."""
    fases = ['specs', 'ds']
    em_dia = nucleo.FasesEmDia(job, fases)
    assert em_dia == {f: True for f in fases}
    _specs_desatualizada(job)
    fora = nucleo.FasesEmDia(job, fases)
    assert fora == {'specs': False, 'ds': nucleo.fase_valida(job, 'ds')}
    assert em_dia == {f: True for f in fases}
    registro = _registro(job, 'specs')
    marca = len(_linhas(job))
    fora.renovar('specs')
    assert _registro(job, 'specs') == registro and _eventos_desde(job, marca) == []
    em_dia.renovar('specs')
    assert 'specs' not in nucleo.fases_invalidas(job) and _eventos_desde(job, marca) == [RENOVADA]


def test_spec_confirmar_do_terminal_refaz_e_nao_renova(job):
    """A sessao do terminal refaz a fase specs e nao a renova: com uma resposta do DA, a fase em dia sai de dia, o
    registro fica igual e o log ganha so o evento da sessao, com os confirmados do rascunho gravado."""
    registro = _registro(job, 'specs')
    acoes = len(_acoes(job))
    marca = len(_linhas(job))
    perguntas = []

    def responder(texto):
        # a primeira pergunta ganha uma resposta que vira acao; a seguinte encerra a sessao
        perguntas.append(texto)
        if len(perguntas) > 1:
            return 's'
        return '1' if texto.startswith('Escolha') else 'c'
    novas = confirmar.sessao(job, disparo=adis.disparo('spec confirmar'), entrada=responder,
                             saida=lambda *_a: None, com_recortes=False)[0]
    assert len(novas) == 1 and len(_acoes(job)) == acoes + 1
    assert 'specs' in nucleo.fases_invalidas(job)
    assert _registro(job, 'specs') == registro
    assert _eventos_desde(job, marca) == [
        {'evento': 'specs_confirmadas', 'n_acoes': 1, 'n_confirmados': _confirmados_no_rascunho(job)}]


def test_mapeamento_que_some_com_specs_em_dia_renova_e_mantem_o_bloqueio(job):
    """O mapeamento do Claude sai com a fase specs em dia e e a unica entrada que mudou: a conferencia dos pacotes
    refaz a fase no proprio processo e a renova. O registro guarda o bloqueio e so troca hashes e fim; no log, o
    fase_renovada vem antes do evento da refacao."""
    (job / MAPEAMENTO).parent.mkdir(parents=True, exist_ok=True)
    contratos.gravar(job / MAPEAMENTO, {'esquema': 'mapeamento-specs/1', 'propostas': []}, 'mapeamento-specs/1')
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    assert nucleo.fases_invalidas(job) == set()
    _bloqueio_em_specs(job)
    registro = _registro(job, 'specs')
    (job / MAPEAMENTO).unlink()
    assert 'specs' in nucleo.fases_invalidas(job)
    marca = len(_linhas(job))
    assert pacote.conferir_pacotes(job) is True
    assert nucleo.fases_invalidas(job) == set()
    depois = _registro(job, 'specs')
    assert {k: v for k, v in depois.items() if k not in REFEITOS} == \
        {k: v for k, v in registro.items() if k not in REFEITOS}
    assert depois['bloqueio'] == BLOQUEIO
    # a mesma conferencia regrava o pacote do modelo primeiro, e so depois refaz a fase specs
    eventos = _eventos_desde(job, marca)
    assert [e['evento'] for e in eventos] == ['pacote_modelo_exposto', 'fase_renovada', 'specs_refeita_sem_mapeamento']
    assert eventos[1:] == [RENOVADA, {'evento': 'specs_refeita_sem_mapeamento'}]


# ------------------------------------------------------------------ o ato recusado depois da refacao
def _volta_a_pendente(job, valor_id):
    def mexer(doc):
        _valor_gravado(doc, valor_id).update(situacao='rascunho', confirmacao=None)
    _rascunho_a_mao(job, mexer)


def _sem_valor_pendente_no_gravado(job):
    """O valor ja confirmado volta a pendente so no rascunho gravado: a tela o oferece, e a refacao o confirma."""
    alvo = _por_campo(job, 'dimensão', '640x320')['valor_id']
    assert _ato(job, 'spec_valor', {'valor_id': alvo})[:2] == (200, 200)
    _volta_a_pendente(job, alvo)
    assert alvo in {x['valor_id'] for x in te.specs_pendentes(job)}
    return alvo


def _recusa_valor_confirmado(job):
    return 'spec_valor', {'valor_id': _sem_valor_pendente_no_gravado(job)}


def _recusa_lote_confirmado(job):
    return 'spec_valores', {'valor_ids': [_sem_valor_pendente_no_gravado(job)]}


def _recusa_divergente_simples(job):
    """O divergente aparece simples no gravado: a tela pede sem leitura, e a refacao volta a dar as duas leituras."""
    alvo = _divergente(job)['valor_id']

    def mexer(doc):
        v = _valor_gravado(doc, alvo)
        v['valor'] = v['leituras'][0]['valor']
    _rascunho_a_mao(job, mexer)
    assert not next(x for x in te.specs_pendentes(job) if x['valor_id'] == alvo)['leituras']
    return 'spec_valor', {'valor_id': alvo}


def _recusa_leitura_a_mais(job):
    """O gravado tem uma leitura a mais: a tela aceita o indice dela, e a refacao so tem as duas da folha."""
    alvo = _divergente(job)
    n = len(alvo['leituras'])

    def mexer(doc):
        v = _valor_gravado(doc, alvo['valor_id'])
        v['leituras'].append(copy.deepcopy(v['leituras'][-1]))
    _rascunho_a_mao(job, mexer)
    return 'spec_valor', {'valor_id': alvo['valor_id'], 'leitura': n}


def _recusa_tipo_sem_medida(job):
    """A medida aparece confirmada so no gravado: a tela pede o tipo, e a refacao tira o formato da escolha."""
    alvo = _por_campo(job, 'dimensão', '640x320')['valor_id']

    def mexer(doc):
        _valor_gravado(doc, alvo).update(situacao='confirmado', confirmacao={
            'por': 'fixture_de_teste', 'meio': 'medicao', 'em': '2026-11-04T10:00:00-03:00', 'leitura': None})
    _rascunho_a_mao(job, mexer)
    chaves = [x['chave'] for x in te.formatos_sem_tipo(job)]
    assert chaves
    return 'spec_tipos', {'formatos': chaves, 'tipos': ['png']}


RECUSAS = {'valor_ja_confirmado': (_recusa_valor_confirmado, {'spec': False}),
           'lote_ja_confirmado': (_recusa_lote_confirmado, {'spec': False, 'confirmados': 0}),
           'divergente_sem_leitura': (_recusa_divergente_simples, {'spec': False}),
           'leitura_fora_da_folha': (_recusa_leitura_a_mais, {'spec': False}),
           'tipo_sem_medida': (_recusa_tipo_sem_medida, {'spec': False, 'tipos': 0})}


@pytest.mark.parametrize('caso', sorted(RECUSAS))
def test_ato_recusado_depois_da_refacao_deixa_specs_em_dia(job, caso):
    """b: o ato que o motor recusa dentro da trava, depois de refazer a fase, nao grava acao; o rascunho sai da
    refacao, a fase fica em dia e o log ganha so o fase_renovada da refacao."""
    montar, resposta = RECUSAS[caso]
    nome, dados = montar(job)
    acoes = _acoes(job)
    gravado = _sha(job, RASCUNHO)
    registro = _registro(job, 'specs')
    marca = len(_linhas(job))
    assert _ato(job, nome, dados) == (200, 200, resposta)
    assert _acoes(job) == acoes
    assert _sha(job, RASCUNHO) != gravado
    assert nucleo.fases_invalidas(job) == set()
    assert {k: v for k, v in _registro(job, 'specs').items() if k not in REFEITOS} == \
        {k: v for k, v in registro.items() if k not in REFEITOS}
    assert _eventos_desde(job, marca) == [RENOVADA]


# ------------------------------------------------------------------ formatos digitados: o evento e depois a refacao
def test_digitados_gravam_o_evento_antes_da_refacao_que_quebra(job):
    """f: o mapeamento ilegivel quebra a refacao da fase specs. A lista do DA e o evento dela ja estao gravados, a
    fase fica desatualizada e nada renova. Fixa a ordem do log: evento do ato, depois a refacao."""
    (job / MAPEAMENTO).parent.mkdir(parents=True, exist_ok=True)
    (job / MAPEAMENTO).write_text('{"esquema": "outro/1"}', encoding='utf-8')
    registro = _registro(job, 'specs')
    marca = len(_linhas(job))
    assert _ato(job, *_pedido_digitados(job))[:2] == (200, 500)
    assert _eventos_desde(job, marca) == [
        {'evento': 'formatos_digitados', 'acao': 'acrescentar', 'formatos': 1, 'origem': 'fixture_de_teste'}]
    assert any(e.get('evento') == 'ato_quebrou' for e in _linhas(job)[marca:])
    assert [(f['largura'], f['altura']) for f in json.loads(
        (job / caminhos_do_job.FORMATOS_DIGITADOS).read_text(encoding='utf-8'))['formatos']] == [(970, 250)]
    assert 'specs' in nucleo.fases_invalidas(job) and _registro(job, 'specs') == registro


# ------------------------------------------------------------------ texto como imagem
DECLARAR = {'nome_ps': PS, 'acao': 'declarar'}
FASES_DE_FONTES = ('fontes', 'laudo-fontes', 'ds')


def _renovadas(*fases):
    return [{'evento': 'fase_renovada', 'fase': f} for f in fases]


def _texto_como_imagem(acao='declarar', faces=1):
    return {'evento': 'texto_como_imagem', 'acao': acao, 'faces': faces, 'origem': 'fixture_de_teste'}


def _conferir_registros(job, registros, trocados_em_fontes=()):
    """Cada fase de FASES_DE_FONTES guarda o registro de antes, menos hashes e fim; em fontes, menos tambem os
    campos dados."""
    for f in FASES_DE_FONTES:
        trocados = REFEITOS + (tuple(trocados_em_fontes) if f == 'fontes' else ())
        assert {k: v for k, v in _registro(job, f).items() if k not in trocados} == \
            {k: v for k, v in registros[f].items() if k not in trocados}, f


def test_texto_como_imagem_em_dia_renova_as_tres_e_troca_o_bloqueio_de_fontes(job_kv_a):
    """a, d e f: as tres fases em dia ficam em dia, na ordem da esteira. So a fase fontes leva o bloqueio da
    conferencia refeita (some ao declarar, volta igual ao desfazer); laudo-fontes e ds seguem sem bloqueio e guardam
    o registro, menos hashes e fim, depois do declarar e do desfazer."""
    job = job_kv_a
    registros = {f: _registro(job, f) for f in FASES_DE_FONTES}
    assert registros['fontes']['bloqueio'] and not any(registros[f].get('bloqueio') for f in ('laudo-fontes', 'ds'))
    marca = len(_linhas(job))
    assert _ato(job, 'texto_como_imagem', DECLARAR) == (200, 200, {'texto_como_imagem': 'declarar'})
    assert nucleo.fases_invalidas(job) == set()
    assert _eventos_desde(job, marca) == [_texto_como_imagem()] + _renovadas(*FASES_DE_FONTES)
    _conferir_registros(job, registros, trocados_em_fontes=('bloqueio',))
    assert 'bloqueio' not in _registro(job, 'fontes')
    marca = len(_linhas(job))
    assert _ato(job, 'texto_como_imagem', {'nome_ps': PS, 'acao': 'desfazer'})[:2] == (200, 200)
    assert _eventos_desde(job, marca) == [_texto_como_imagem('desfazer', 0)] + _renovadas(*FASES_DE_FONTES)
    _conferir_registros(job, registros)
    assert _registro(job, 'fontes').get('bloqueio') == registros['fontes']['bloqueio']
    assert not any(_registro(job, f).get('bloqueio') for f in ('laudo-fontes', 'ds'))
    assert nucleo.fases_invalidas(job) == set()


def test_texto_como_imagem_com_fontes_desatualizada_nao_renova_nada(job_kv_a):
    """c: a conferencia mexida deixa fontes fora de dia, e com ela laudo-fontes e ds. O ato grava a declaracao e
    refaz a conferencia com ela; nada renova, o bloqueio de fontes fica, e a segunda passada e o ds nao sao refeitos."""
    job = job_kv_a
    _regravar_com_outro_recuo(job, CONFERENCIA)
    assert nucleo.fases_invalidas(job) == set(FASES_DE_FONTES)
    registros = {f: _registro(job, f) for f in FASES_DE_FONTES}
    shas = {rel: _sha(job, rel) for rel in (LAUDO_FONTES, DS)}
    marca = len(_linhas(job))
    assert _ato(job, 'texto_como_imagem', DECLARAR)[:2] == (200, 200)
    assert _eventos_desde(job, marca) == [_texto_como_imagem()]
    assert {f: _registro(job, f) for f in FASES_DE_FONTES} == registros
    assert {rel: _sha(job, rel) for rel in shas} == shas
    assert nucleo.fases_invalidas(job) == set(FASES_DE_FONTES)
    # a conferencia sai refeita com a declaracao, mesmo com a fase fora de dia
    conf = json.loads((job / CONFERENCIA).read_text(encoding='utf-8'))
    assert conf['texto_como_imagem']['faces'] == [PS]


@pytest.mark.parametrize('fora,renovadas', [
    ((LAUDO_FONTES, DS), ('fontes',)),
    ((LAUDO_FONTES,), ('fontes', 'ds')),
    ((DS,), ('fontes', 'laudo-fontes')),
], ids=['so_fontes_em_dia', 'fontes_e_ds_em_dia', 'fontes_e_laudo_fontes_em_dia'])
def test_texto_como_imagem_refaz_so_as_fases_que_estavam_em_dia(job_kv_a, fora, renovadas):
    """e: com fontes em dia e a saida de laudo-fontes ou de ds mexida, o ato renova fontes e refaz cada fase seguinte
    so se ela estava em dia. O arquivo da fase fora de dia fica com os mesmos bytes e a fase segue fora.
    O ds depende de fontes: o caso com so o ds em dia nao existe pelo ato."""
    job = job_kv_a
    for rel in fora:
        _regravar_com_outro_recuo(job, rel)
    dona = {LAUDO_FONTES: 'laudo-fontes', DS: 'ds'}
    invalidas = {dona[rel] for rel in fora}
    assert nucleo.fases_invalidas(job) == invalidas
    shas = {rel: _sha(job, rel) for rel in (LAUDO_FONTES, DS)}
    registros = {f: _registro(job, f) for f in invalidas}
    marca = len(_linhas(job))
    assert _ato(job, 'texto_como_imagem', DECLARAR)[:2] == (200, 200)
    assert _eventos_desde(job, marca) == [_texto_como_imagem()] + _renovadas(*renovadas)
    assert nucleo.fases_invalidas(job) == invalidas
    for rel in (LAUDO_FONTES, DS):
        if rel in fora:
            assert _sha(job, rel) == shas[rel], rel
        else:
            assert _sha(job, rel) != shas[rel], rel
    assert {f: _registro(job, f) for f in invalidas} == registros
    assert 'bloqueio' not in _registro(job, 'fontes')


def test_texto_como_imagem_com_o_ds_que_falha_renova_so_fontes_e_laudo_fontes(job_kv_a, monkeypatch):
    """e e f: as tres em dia e a montagem do design system falhando. O ato responde, fontes e laudo-fontes renovam, o
    ds fica fora de dia com o registro e o arquivo intactos, e o log guarda a linha de rastro ds_nao_renovado.
    A falha vem da montagem trocada no pacote ds: o job sintetico nao tem outro jeito de fazer o ds falhar em dia."""
    from vapt import ds as mod_ds

    def falha(_pasta, com_silhuetas=False):
        raise RuntimeError('montagem do ds falhou no teste')
    monkeypatch.setattr(mod_ds, 'executar_montar', falha)
    job = job_kv_a
    registro = _registro(job, 'ds')
    sha = _sha(job, DS)
    marca = len(_linhas(job))
    assert _ato(job, 'texto_como_imagem', DECLARAR) == (200, 200, {'texto_como_imagem': 'declarar'})
    assert _eventos_desde(job, marca) == [_texto_como_imagem()] + _renovadas('fontes', 'laudo-fontes')
    assert [e['evento'] for e in _linhas(job)[marca:] if 'quadros' in e] == ['ds_nao_renovado']
    assert nucleo.fases_invalidas(job) == {'ds'}
    assert _registro(job, 'ds') == registro and _sha(job, DS) == sha


# ------------------------------------------------------------------ a trava do job
def _arquivos_do_job(job):
    """{caminho relativo: sha} de cada arquivo da pasta do job, menos a propria trava."""
    trava = job / caminhos_do_job.TRAVA
    return {p.relative_to(job).as_posix(): arquivos.sha256_arquivo(p) for p in sorted(job.rglob('*'))
            if p.is_file() and p != trava}


def _sob_a_trava(job, ato):
    """O ato chamado direto no motor, com o pedido e o Disparo prontos antes de tomar a trava."""
    if ato == 'sessao':
        d = adis.disparo(confirmar.COMANDO)
        return lambda: confirmar.sessao(job, disparo=d, entrada=lambda _t: 's', saida=lambda *_a: None,
                                        com_recortes=False)
    _nome, dados = PEDIDOS[ato](job)
    if ato == 'digitados':
        d = adis.disparo(digitados.COMANDO, meio=vori.MEIO_TELA)
        return lambda: digitados.gravar(job, dados, disparo=d, fases_em_dia=nucleo.FasesEmDia)
    d = adis.disparo(confirmar.COMANDO, meio=vori.MEIO_TELA)
    if ato == 'valor':
        return lambda: confirmar.confirmar_da_tela(job, dados['valor_id'], disparo=d,
                                                   fases_em_dia=nucleo.FasesEmDia)
    if ato == 'lote':
        return lambda: confirmar.confirmar_lote_da_tela(job, dados['valor_ids'], disparo=d,
                                                        fases_em_dia=nucleo.FasesEmDia)
    return lambda: confirmar.escolher_tipos_da_tela(job, dados['formatos'], dados['tipos'], disparo=d,
                                                    fases_em_dia=nucleo.FasesEmDia)


def _recusa_como_ocupado(job, chamar):
    antes = _arquivos_do_job(job)
    with estado_do_job.Trava(job):
        with pytest.raises(estado_do_job.ErroJob) as e:
            chamar()
    assert e.value.codigo == Codigo.OCUPADO
    assert _arquivos_do_job(job) == antes


@pytest.mark.parametrize('ato', sorted(PEDIDOS) + ['sessao'])
def test_ato_de_specs_com_a_trava_tomada_recusa_e_nao_grava(job, ato):
    """Outro processo com a trava do job: o ato de specs (e a sessao do terminal) recusa como ocupado antes de refazer
    a fase, e cada arquivo da pasta do job fica com os mesmos bytes."""
    _recusa_como_ocupado(job, _sob_a_trava(job, ato))


def test_texto_como_imagem_com_a_trava_tomada_recusa_e_nao_grava(job_kv_a):
    d = adis.disparo(como_imagem.COMANDO, meio=vori.MEIO_TELA)
    _recusa_como_ocupado(job_kv_a, lambda: como_imagem.gravar(job_kv_a, PS, 'declarar', disparo=d,
                                                              fases_em_dia=nucleo.FasesEmDia))
