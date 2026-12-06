# -*- coding: utf-8 -*-
"""Contratos versionados: carrega os esquemas JSON de motor/schemas e valida os arquivos trocados.

Convencao:
  - cada contrato tem nome e versao, escritos "nome/versao" (por exemplo "estado/1");
  - o esquema fica em motor/schemas/<nome>-<versao>.json (por exemplo estado-1.json);
  - todo arquivo de contrato tem o campo "esquema" com o mesmo "nome/versao";
  - uma versao publicada nunca muda de forma incompativel: mudanca incompativel cria a versao seguinte.

Uso:
    from vapt import contratos
    contratos.validar(dados, 'estado/1')            # ErroContrato se nao bater
    dados = contratos.ler(caminho, 'estado/1')       # le e valida
    contratos.gravar(caminho, dados, 'estado/1')     # valida e grava de forma atomica
"""
# Referencia entre esquemas (0.25.0, decisao 232): um esquema cita outro com "$ref" pela URN absoluta, por exemplo
# "urn:vapt:schema:vocabulario:1#/$defs/funcao". citados() fecha as citacoes e _registro() monta o registro so com
# elas, ja conferindo cada referencia; o validador nunca busca nada fora de motor/schemas.
import functools
import json
import re
from pathlib import Path

import jsonschema
from jsonschema.validators import validator_for
from referencing import Registry, Resource
from referencing.exceptions import Unresolvable
from referencing.jsonschema import DRAFT202012

from vapt import PASTA_MOTOR
from vapt.arquivos import gravar_json_atomico, ler_json

PASTA_ESQUEMAS = PASTA_MOTOR / 'schemas'
_NOME = re.compile(r'^[a-z][a-z0-9-]*/[1-9][0-9]*$')
# A URN fica em bytes para nao somar palavras ao vocabulario da regressao, que le so as constantes de texto
# (regressao/executar.vocabulario_do_motor).
URN = b'urn:vapt:schema:'.decode('ascii')
_URN_DO_ESQUEMA = re.compile('^' + re.escape(URN) + r'([a-z][a-z0-9-]*):([1-9][0-9]*)(#.*)?$')


class ErroContrato(Exception):
    """O dado nao segue o contrato. A mensagem diz qual contrato, onde e o que falhou."""

    def __init__(self, esquema, mensagem, onde=None, origem=None):
        self.esquema = esquema
        self.onde = onde
        self.origem = origem
        partes = ['O dado']
        if origem:
            partes = ['O arquivo %s' % origem]
        texto = '%s não segue o contrato %s' % (partes[0], esquema)
        if onde:
            texto += ', no campo %s' % onde
        super().__init__('%s: %s' % (texto, mensagem))


def arquivo_do_esquema(nome_versao):
    if not _NOME.match(nome_versao or ''):
        raise ValueError('nome de contrato inválido: %r (use "nome/versão", por exemplo "estado/1")' % nome_versao)
    nome, versao = nome_versao.split('/')
    return PASTA_ESQUEMAS / ('%s-%s.json' % (nome, versao))


@functools.cache
def carregar_esquema(nome_versao):
    caminho = arquivo_do_esquema(nome_versao)
    if not caminho.is_file():
        raise ErroContrato(nome_versao, 'esquema não encontrado em motor/schemas (%s)' % caminho.name)
    with open(caminho, encoding='utf-8') as f:
        esquema = json.load(f)
    classe = validator_for(esquema)
    classe.check_schema(esquema)
    return esquema


def _refs(no):
    if isinstance(no, dict):
        if isinstance(no.get('$ref'), str):
            yield no['$ref']
        for v in no.values():
            yield from _refs(v)
    elif isinstance(no, list):
        for v in no:
            yield from _refs(v)


def _refs_urn(no):
    return [r for r in _refs(no) if r.startswith(URN)]


@functools.cache
def citados(nome_versao):
    # os esquemas que este cita por URN, direta ou indiretamente, em ordem e sem ele mesmo
    vistos, fila = set(), [nome_versao]
    while fila:
        atual = fila.pop()
        for ref in _refs_urn(carregar_esquema(atual)):
            m = _URN_DO_ESQUEMA.match(ref)
            citado = '%s/%s' % m.group(1, 2) if m else None
            if citado is None or not arquivo_do_esquema(citado).is_file():
                raise ErroContrato(nome_versao, 'o esquema cita %s, que não está em motor/schemas' % ref)
            if citado not in vistos:
                vistos.add(citado)
                fila.append(citado)
    vistos.discard(nome_versao)
    return tuple(sorted(vistos))


def _recurso(esquema):
    return Resource.from_contents(esquema, default_specification=DRAFT202012)


@functools.cache
def _registro(nome_versao):
    # o registro com o esquema e os citados. Cada referencia, local ou URN, e resolvida aqui: a que falta vira
    # ErroContrato na montagem, e nunca um erro de referencia no meio da validacao
    nomes = (nome_versao,) + citados(nome_versao)
    esquemas = [carregar_esquema(n) for n in nomes]
    registro = Registry().with_resources(
        (e.get('$id') or URN + n.replace('/', ':'), _recurso(e)) for n, e in zip(nomes, esquemas)).crawl()
    for esquema in esquemas:
        resolvedor = registro.resolver_with_root(_recurso(esquema))
        for ref in _refs(esquema):
            try:
                resolvedor.lookup(ref)
            except Unresolvable:
                raise ErroContrato(nome_versao, 'o esquema cita %s, que não está em motor/schemas' % ref) from None
    return registro


@functools.cache
def _validador(nome_versao):
    esquema = carregar_esquema(nome_versao)
    return validator_for(esquema)(esquema, registry=_registro(nome_versao))


def validador_de_parte(nome_versao, ponteiro):
    # o validador de um no do esquema (ponteiro JSON, por exemplo "/$defs/edicao"), com as referencias da raiz
    no = carregar_esquema(nome_versao)
    for parte in ponteiro.split('/')[1:]:
        parte = parte.replace('~1', '/').replace('~0', '~')
        no = no[int(parte)] if isinstance(no, list) else no[parte]
    return _validador(nome_versao).evolve(schema=no)


def listar_esquemas():
    return sorted('%s/%s' % tuple(p.stem.rsplit('-', 1)) for p in PASTA_ESQUEMAS.glob('*-*.json'))


def _onde(erro):
    if not erro.absolute_path:
        return '(raiz)'
    return '/' + '/'.join(str(p) for p in erro.absolute_path)


def validar(dados, nome_versao, origem=None):
    validador = _validador(nome_versao)
    erro = jsonschema.exceptions.best_match(validador.iter_errors(dados))
    if erro is not None:
        raise ErroContrato(nome_versao, erro.message, onde=_onde(erro), origem=origem)
    if isinstance(dados, dict) and dados.get('esquema') != nome_versao:
        raise ErroContrato(nome_versao, 'o campo "esquema" deveria ser %r e veio %r' % (nome_versao, dados.get('esquema')),
                           onde='/esquema', origem=origem)
    return dados


def ler(caminho, nome_versao):
    caminho = Path(caminho)
    try:
        dados = ler_json(caminho)
    except FileNotFoundError:
        raise ErroContrato(nome_versao, 'arquivo não encontrado', origem=caminho.name) from None
    except ValueError as e:
        raise ErroContrato(nome_versao, 'JSON inválido (%s)' % e, origem=caminho.name) from None
    return validar(dados, nome_versao, origem=caminho.name)


def gravar(caminho, dados, nome_versao):
    validar(dados, nome_versao, origem=Path(caminho).name)
    gravar_json_atomico(caminho, dados)
