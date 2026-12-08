# -*- coding: utf-8 -*-
"""A referencia entre esquemas (decisao 232, 0.25.0): o $ref pela URN absoluta, resolvido por contratos.citados e
contratos._registro, sem buscar nada fora de motor/schemas e sem ler arquivo depois do gancho dos filhos."""
import json
import os
import subprocess
import sys

import pytest

from apoio.job import PASTA_MOTOR
from vapt import contratos
from vapt.contratos import ErroContrato

ESQUEMAS_DOS_FILHOS = ('estrutura/1', 'recusa/1', 'conversao-cor/1', 'leitura-folha/1', 'leitura-fonte/1',
                       'silhueta/1')


def _limpar_caches():
    for f in (contratos.carregar_esquema, contratos.citados, contratos._registro, contratos._validador):
        f.cache_clear()


@pytest.fixture
def pasta_de_esquemas(tmp_path, monkeypatch):
    _limpar_caches()
    monkeypatch.setattr(contratos, 'PASTA_ESQUEMAS', tmp_path)
    yield tmp_path
    monkeypatch.undo()
    _limpar_caches()


def _gravar(pasta, nome, **resto):
    nome_arq, versao = nome.split('/')
    esq = {'$schema': 'https://json-schema.org/draft/2020-12/schema', '$id': 'urn:vapt:schema:%s:%s' % (nome_arq, versao),
           'type': 'object', 'required': ['esquema'], 'properties': {'esquema': {'const': nome}}}
    for chave, valor in resto.items():
        if chave == 'propriedades':
            esq['properties'].update(valor)
        else:
            esq[chave] = valor
    (pasta / ('%s-%s.json' % (nome_arq, versao))).write_text(json.dumps(esq, ensure_ascii=False), encoding='utf-8')


# ------------------------------------------------------------------ os esquemas do repositorio
@pytest.mark.parametrize('nome', contratos.listar_esquemas())
def test_toda_ref_resolve(nome):
    esq = contratos.carregar_esquema(nome)
    registro = contratos._registro(nome)
    resolvedor = registro.resolver_with_root(contratos._recurso(esq))
    for ref in contratos._refs(esq):
        assert ref.startswith(('#', contratos.URN)), ref
        resolvedor.lookup(ref)
    for citado in contratos.citados(nome):
        assert citado in contratos.listar_esquemas()
        for ref in contratos._refs(contratos.carregar_esquema(citado)):
            registro.resolver_with_root(contratos._recurso(contratos.carregar_esquema(citado))).lookup(ref)
    contratos._validador(nome)


@pytest.mark.parametrize('nome', ESQUEMAS_DOS_FILHOS)
def test_esquemas_dos_filhos_nao_citam_ninguem(nome):
    """Os filhos sob o gancho carregam o esquema e o validador antes do gancho; sem citado, nada fica por ler."""
    assert contratos.citados(nome) == ()
    assert contratos._refs_urn(contratos.carregar_esquema(nome)) == []


def test_citados_fecha_e_ordena(pasta_de_esquemas):
    _gravar(pasta_de_esquemas, 'base/1', **{'$defs': {'cor': {'enum': ['a', 'b']}}})
    _gravar(pasta_de_esquemas, 'meio/1', **{'$defs': {'cor': {'$ref': 'urn:vapt:schema:base:1#/$defs/cor'}}})
    _gravar(pasta_de_esquemas, 'topo/1', propriedades={
        'x': {'$ref': 'urn:vapt:schema:meio:1#/$defs/cor'}, 'y': {'$ref': 'urn:vapt:schema:topo:1#/$defs/z'}},
        **{'$defs': {'z': {'type': 'integer'}}})
    assert contratos.citados('topo/1') == ('base/1', 'meio/1')
    contratos.validar({'esquema': 'topo/1', 'x': 'a', 'y': 3}, 'topo/1')
    with pytest.raises(ErroContrato, match="'c' is not one of \\['a', 'b'\\]") as e:
        contratos.validar({'esquema': 'topo/1', 'x': 'c'}, 'topo/1')
    assert e.value.onde == '/x'


# ------------------------------------------------------------------ a ref que falta vira ErroContrato na montagem
def test_esquema_citado_ausente(pasta_de_esquemas):
    _gravar(pasta_de_esquemas, 'topo/1', propriedades={'x': {'$ref': 'urn:vapt:schema:falta:1#/$defs/cor'}})
    with pytest.raises(ErroContrato, match='o esquema cita urn:vapt:schema:falta:1#/\\$defs/cor, que não está'):
        contratos.citados('topo/1')
    with pytest.raises(ErroContrato, match='falta:1'):
        contratos.validar({'esquema': 'topo/1', 'x': 1}, 'topo/1')


@pytest.mark.parametrize('ref', ['urn:vapt:schema:Base:1#/$defs/cor', 'urn:vapt:schema:base#/$defs/cor',
                                 'urn:vapt:schema:base:0'])
def test_ref_fora_do_padrao(pasta_de_esquemas, ref):
    _gravar(pasta_de_esquemas, 'base/1', **{'$defs': {'cor': {'enum': ['a']}}})
    _gravar(pasta_de_esquemas, 'topo/1', propriedades={'x': {'$ref': ref}})
    with pytest.raises(ErroContrato, match='o esquema cita'):
        contratos._validador('topo/1')


@pytest.mark.parametrize('ref', ['urn:vapt:schema:base:1#/$defs/nao_existe', '#/$defs/nao_existe',
                                 'urn:vapt:schema:base:1#/properties/esquema/x'])
def test_ponteiro_inexistente(pasta_de_esquemas, ref):
    _gravar(pasta_de_esquemas, 'base/1', **{'$defs': {'cor': {'enum': ['a']}}})
    _gravar(pasta_de_esquemas, 'topo/1', propriedades={'x': {'$ref': ref}, 'y': {'$ref': 'urn:vapt:schema:base:1'}})
    with pytest.raises(ErroContrato, match='o esquema cita %s, que não está' % ref.replace('$', '\\$')):
        contratos._registro('topo/1')
    with pytest.raises(ErroContrato):
        contratos.validar({'esquema': 'topo/1'}, 'topo/1')


def test_citado_com_id_errado(pasta_de_esquemas):
    _gravar(pasta_de_esquemas, 'base/1', **{'$id': 'urn:vapt:schema:outro:1', '$defs': {'cor': {'enum': ['a']}}})
    _gravar(pasta_de_esquemas, 'topo/1', propriedades={'x': {'$ref': 'urn:vapt:schema:base:1#/$defs/cor'}})
    with pytest.raises(ErroContrato, match='o esquema cita'):
        contratos._validador('topo/1')


def test_validador_de_parte_guarda_as_referencias_da_raiz(pasta_de_esquemas):
    _gravar(pasta_de_esquemas, 'base/1', **{'$defs': {'cor': {'enum': ['a', 'b']}}})
    _gravar(pasta_de_esquemas, 'topo/1', **{'$defs': {
        'item': {'type': 'object', 'properties': {'c': {'$ref': 'urn:vapt:schema:base:1#/$defs/cor'},
                                                  'l': {'$ref': '#/$defs/local'}}},
        'local': {'type': 'integer'}}})
    v = contratos.validador_de_parte('topo/1', '/$defs/item')
    assert v.is_valid({'c': 'a', 'l': 1})
    assert [e.message for e in v.iter_errors({'c': 'z'})] == ["'z' is not one of ['a', 'b']"]
    assert [e.message for e in v.iter_errors({'l': 'z'})] == ["'z' is not of type 'integer'"]


# ------------------------------------------------------------------ nada se le depois do gancho
SONDA_DO_GANCHO = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import jsonschema
from vapt import contratos

URN = contratos.URN


def ponteiros(no, caminho=''):
    if isinstance(no, dict):
        if isinstance(no.get('$ref'), str) and no['$ref'].startswith(URN):
            yield caminho
        for k, v in no.items():
            yield from ponteiros(v, '%s/%s' % (caminho, k.replace('~', '~0').replace('/', '~1')))
    elif isinstance(no, list):
        for i, v in enumerate(no):
            yield from ponteiros(v, '%s/%d' % (caminho, i))


nomes = contratos.listar_esquemas()
for nome in nomes:
    contratos._validador(nome)
sondas = [None, '', 'x', 0, [], {}, 'DA', 'jpeg', 'rascunho']
for d in contratos.carregar_esquema('vocabulario/1')['$defs'].values():
    sondas += d['enum']

eventos = []


def gancho(evento, args):
    if evento in ('open', 'urllib.Request', 'socket.connect'):
        eventos.append([evento, repr(args)[:200]])


sys.addaudithook(gancho)
contados = 0
for nome in nomes:
    esq = contratos.carregar_esquema(nome)
    registro = contratos._registro(nome)
    resolvedor = registro.resolver_with_root(contratos._recurso(esq))
    for ref in contratos._refs(esq):
        resolvedor.lookup(ref)
    validador = contratos._validador(nome)
    for s in sondas:
        jsonschema.exceptions.best_match(validador.iter_errors({'esquema': nome, 'x': s}))
    for p in ponteiros(esq):
        parte = contratos.validador_de_parte(nome, p)
        for s in sondas:
            jsonschema.exceptions.best_match(parte.iter_errors(s))
            contados += 1
print(json.dumps({'eventos': eventos, 'contados': contados}))
'''


def test_nada_se_le_depois_do_validador():
    r = subprocess.run([sys.executable, '-I', '-c', SONDA_DO_GANCHO, str(PASTA_MOTOR)], capture_output=True, text=True,
                       encoding='utf-8', timeout=300, env=dict(os.environ, VAPT_RASTRO_SEM_JOB='desligado'))
    assert r.returncode == 0, r.stderr
    saida = json.loads(r.stdout.strip().splitlines()[-1])
    assert saida['eventos'] == []
    assert saida['contados'] > 0
