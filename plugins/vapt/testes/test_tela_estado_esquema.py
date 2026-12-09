# -*- coding: utf-8 -*-
"""O estado da tela segue o esquema tela-estado/1 (motor/schemas/tela-estado-1.json), sem Chromium.

O motor nao valida o estado em producao: a conferencia e daqui. Ela olha o estado como a pagina o recebe, em JSON
(o servidor serializa com default=str), na montagem, no recarregar, no atalho do passo 3 e no GET do estado do
servidor, que acrescenta as chaves opcionais. O espelho em Python (vapt.tela.forma.Estado) tem as mesmas chaves do
esquema, com as mesmas obrigatorias.

Os tres jobs sinteticos de apoio.estado_da_tela, cada caso numa copia nova: o job novo que espera o passo 2, o KV da
diagonal com a familia horizontal confirmada e o mesmo KV com o briefing salvo e o passo 2 mudado sem fechar.
"""
import json

import pytest

from apoio import estado_da_tela as aest
from apoio import leitura as alei
from apoio import servidor as asrv
from apoio.previa import ato
from vapt import contratos
from vapt.tela import estado as te
from vapt.tela import forma
from vapt.tela import rascunho as tr
from vapt.tela import servidor as ts
from vapt.tela import tarefas


# as chaves que so o servidor acrescenta ao estado da montagem
DO_SERVIDOR = {'tarefa', 'edicao_bloqueada', 'render_inacabado', 'aviso_atualizacao'}

# os campos da familia (forma.Familia) que o grupo da aba leva para a pagina
DA_FAMILIA_NO_GRUPO = {'arquivo_de_edicao', 'separados', 'separado_de', 'separado_por_tamanho', 'copiar_de'}


def esquema():
    return contratos.carregar_esquema(te.ESQUEMA)


def servido(estado):
    """O estado como a pagina o recebe."""
    return json.loads(json.dumps(estado, ensure_ascii=False, default=str))


def valido(estado):
    contratos.validar(servido(estado), te.ESQUEMA)
    return estado


def recusado(estado):
    with pytest.raises(contratos.ErroContrato):
        contratos.validar(servido(estado), te.ESQUEMA)


@pytest.fixture
def montagens(monkeypatch):
    """Quantas vezes a tela foi montada (te.montar, que o atualizar chama pelo nome do modulo)."""
    contas = []
    real = te.montar

    def contar(*a, **k):
        contas.append(1)
        return real(*a, **k)
    monkeypatch.setattr(te, 'montar', contar)
    return contas


def _estado_do_servidor(job, conteudo):
    """O GET do estado no servidor que grava: o da montagem com a tarefa e edicao_bloqueada."""
    s = asrv.servidor_tela(job, conteudo)
    try:
        return asrv.estado_servido(s, asrv.entrar(s))
    finally:
        s.parar()


def test_o_espelho_tem_as_chaves_do_esquema():
    """forma.Estado tem as chaves do esquema: obrigatorias as da montagem, opcionais as do servidor. O grupo da aba
    declara os campos da familia que leva."""
    e = esquema()
    assert e['$id'] == 'urn:vapt:schema:tela-estado:1' and e['properties']['esquema'] == {'const': te.ESQUEMA}
    assert set(forma.Estado.__annotations__) == set(e['properties'])
    assert forma.Estado.__required_keys__ == set(e['required'])
    assert forma.Estado.__optional_keys__ == DO_SERVIDOR == set(e['properties']) - set(e['required'])
    assert e['additionalProperties'] is False
    grupo = e['$defs']['grupo']['properties']
    assert DA_FAMILIA_NO_GRUPO <= set(grupo) and DA_FAMILIA_NO_GRUPO <= set(forma.Familia.__annotations__)


def test_espera_segue_o_esquema(job_estado_espera, montagens):
    """Na espera do passo 3: a montagem, o GET do servidor, o recarregar depois do autosave do passo 2 pela metade, o
    atalho do passo 3 e o recarregar dele. O esquema e fechado: chave a mais ou obrigatoria a menos e recusada."""
    job, funcoes = job_estado_espera
    conteudo = te.montar(job)
    estado = valido(conteudo['estado'])
    assert estado['orientacoes'] == [] and estado['passo_3']['aguarda_passo_2'] is True
    no_get = valido(_estado_do_servidor(job, conteudo))
    assert no_get['tarefa'] is None and no_get['edicao_bloqueada'] is False
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2_pela_metade(s, job, funcoes)
    finally:
        s.parar()
    valido(conteudo['recarregar']())
    montagens.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and montagens == [], 'o atalho do passo 3'
    valido(novo['estado'])
    valido(novo['recarregar']())
    # as chaves do servidor com o que os donos delas produzem
    aviso = {'texto': tarefas.AVISO_INACABADO, 'formatos': ['f1'], 'quando': None}
    valido(dict(estado, tarefa=tarefas.Tarefa('render', ['f1']).vista(), edicao_bloqueada=True,
                render_inacabado=aviso, aviso_atualizacao=ts.AVISO_SEM_ATUALIZAR))
    recusado(dict(estado, outra=1))
    recusado({k: v for k, v in estado.items() if k != 'faltam'})
    recusado(dict(estado, esquema='tela-estado/2'))
    recusado(dict(estado, render_inacabado=dict(aviso, outra=1)))


def test_derivado_segue_o_esquema(job_estado_derivado, modelo_estado_derivado):
    """Com familias derivadas, uma separada pela regra do tamanho: a montagem, o GET do servidor e o recarregar
    depois do ato "Confirmar familia" na vertical. O grupo da aba tambem e fechado."""
    job = job_estado_derivado
    conteudo = te.montar(job)
    estado = valido(conteudo['estado'])
    grupos = [g for o in estado['orientacoes'] for g in o['grupos']]
    assert len(grupos) == 3 and any(g.get('separado_por_tamanho') and g.get('separado_de') for g in grupos)
    valido(_estado_do_servidor(job, conteudo))
    vertical = alei.familia_de(conteudo, 'f1080x1920')
    f = tr.ler(job, tr.laudo_sha256(job))[0]['familias'][vertical]
    s = asrv.servidor_tela(job, conteudo)
    try:
        ato(s, asrv.entrar(s), 'familia', {'familia': vertical, 'versao': f['versao'], 'edicoes': [], 'quebras': []})
    finally:
        s.parar()
    depois = valido(conteudo['recarregar']())
    assert depois['confirmadas'] == sorted([modelo_estado_derivado['horizontal'], vertical])
    o = estado['orientacoes'][0]
    recusado(dict(estado, orientacoes=[dict(o, grupos=[dict(o['grupos'][0], outra=1)])]))


def test_salvo_segue_o_esquema(job_estado_salvo, montagens):
    """Com o briefing salvo e o passo 2 mudado sem fechar: a montagem, o atalho do passo 3 com familias na tela e o
    recarregar dele."""
    job, funcoes = job_estado_salvo
    conteudo = te.montar(job)
    estado = valido(conteudo['estado'])
    assert estado['orientacoes'] and estado['passo_3']['aguarda_passo_2'] is False
    s = asrv.servidor_tela(job, conteudo)
    try:
        aest.passo_2(s, job, funcoes, sorted(funcoes)[1])
    finally:
        s.parar()
    montagens.clear()
    novo = conteudo['atualizar']()
    assert novo is not None and montagens == [], 'o atalho do passo 3'
    valido(novo['estado'])
    valido(novo['recarregar']())
