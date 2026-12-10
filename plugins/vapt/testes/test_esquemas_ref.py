# -*- coding: utf-8 -*-
"""0.25.0 (C9, decisoes-v1.md, 232): os esquemas citam os vocabularios por $ref e aceitam e recusam o mesmo de antes.

Os enums da funcao, da regra de escala, da origem do Disparo e do tipo de arquivo passam a morar em
motor/schemas/vocabulario-1.json, e as partes iguais do item de edicao em motor/schemas/edicao-1.json. Os 21 esquemas
que tinham a copia levam um $ref com URN absoluta no lugar exato da chave que saiu. As provas:
  1. estrutural: depois de trocar cada $ref URN pelas chaves do no citado, o esquema canonico (sem anotacao) tem o
     mesmo sha256 que tinha na 0.24.0 (IMPRESSOES_0240, tiradas uma vez com git show 66b50ab e escritas aqui);
  2. diferencial: cada no com $ref, pelo validador do contrato, da a mesma validade e a mesma mensagem que o no citado
     validado sozinho, em todas as sondas;
  3. paridade: vocabulario-1 tem os valores dos donos em vapt.vocabulario, e o acao do edicao-1 e o tela/edicao.ACOES;
  4. as diferencas do item de edicao entre o rascunho e o briefing sao exatamente as declaradas aqui.
Os $ref ficam so nos lugares listados (ALVOS e o item de edicao), e nenhuma copia do enum sobra em outro esquema.
Os documentos reais passam pelos testes que gravam e leem os arquivos do job.
"""
import hashlib
import json

import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import best_match

from vapt import contratos
from vapt.tela import edicao
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import origem_do_disparo as vori
from vapt.vocabulario import regras_de_escala as vreg
from vapt.vocabulario import tipos_de_arquivo as vtip

URN = 'urn:vapt:schema:'
VOCABULARIO = 'urn:vapt:schema:vocabulario:1'
EDICAO = 'urn:vapt:schema:edicao:1'

# sha256 de canon(esquema) de cada contrato no commit 66b50ab (0.24.0), antes de qualquer $ref URN
IMPRESSOES_0240 = {
    'aprovacao/1': '5eeb8c77256527a380d5dda40e6abe31dcf12706ab9c9963f9d0c3d0bfbddfa9',
    'aprovacao/2': '75ae1522000033397029d4eeb927ae0fe4d88ca6ecfde66ccc3b1241fb647aa9',
    'briefing/1': 'daf8836f7387eb180f1a12cf536bef4f30bceb5f8004bb8a63d1439fb961a301',
    'conferencia-fontes/1': '68f07892ae24cd072356adc47bdabfbf1ee5ce6018516ec38d31b4c1ad5feb74',
    'derivacao/1': '3e86afcc24a396817aac5e71e71d2461ff1d2c38b9b3a0a116ff6b0a23525d9a',
    'formatos-digitados/1': 'd91fe6d156c014ea787eee55fbb02f5afb052c246634036aecdf956eec69923e',
    'laudo/1': 'aa2dc93a44e2335d15f5ec303f0ebce6ff9492360a940b82348352f70d37cb38',
    'linkados-confirmados/1': '780530d68070295917e754c23a2562c10801a1baa6d05dbf4200c9a781c2ac68',
    'manifesto-licenca/1': '43a603ecd8560d8cb38e8cd8b204610a451d13157b5854ddd5bbcf3ad7f3a1b4',
    'medicoes-sugestao/1': '1f2d51293a5391f7bebb31791acb03baaef9b74e9ccc6c13c5cf0dc90a2e91e6',
    'medicoes-tela/1': '9c4852930839117a5d841e5f40f406c841ccb68036b3844b833995161951a3c4',
    'pacote-modelo/1': '332c958ae3b9a96ee428d6665f48db69c0efc5ada3c76bad192227de7eeaf745',
    'pacote-modelo/2': 'fe13b5ab046719392dcdff7895cf6f76b7758e5e1c98a0b6a0ec15b3c3621fa5',
    'parametros-entrega/1': 'c4f89c31d548d6599869f0fba59a34169143751c2f52a3da283e722b83e9aee2',
    'rascunho-tela/1': '745203d1c6e7488dc33081b3cb1640271089197c902ef1cc4d6bcff1a5d312f2',
    'relatorio-entrega/1': '0c5abc2728ee5a09739594e1c4c0df5c51b1790b575a3688e6b6e971b31e26d9',
    'render/1': 'c91413f13759deb03fc60cd01f6ed76f03a8aad06ab6e361fcfc839cd3090c04',
    'spec/1': 'e57dbd11143ab9e70e0a9b6285ae724905f31df36266931423793661af316a7e',
    'spec-confirmacoes/1': '9e4d28381f521476ee351ddfb67abdfc15ac64204a52f26934e9c3fccd9bb7c8',
    'sugestoes/1': '1d4b975eeb6227fc0cce29daf20bd705eeff02d5174304b6eb9d82e5396f4c83',
    'texto-como-imagem/1': '107613615246595022ba370c3e323a8b4d9152286d9dff0b59deb693b350a6ad',
}

# mudancas de regra que vieram depois, cada uma com a sua decisao: a prova desfaz a mudanca e cai no sha da 0.24.0.
# A escolha de funcao do rascunho deixou de exigir a observacao do indeterminado (decisao 241): a falta dela virou
# pendencia do passo 2, e o rascunho grava o indeterminado mesmo sem ela.
_OBSERVACAO_DO_INDETERMINADO = {
    'if': {'properties': {'funcao': {'const': 'indeterminado'}}},
    'then': {'properties': {'observacao': {'type': 'string', 'pattern': '\\S'}}},
}


def _com_a_observacao_obrigatoria(esquema):
    no = esquema['$defs']['escolha_funcao']
    assert 'if' not in no and 'then' not in no
    no.update(_OBSERVACAO_DO_INDETERMINADO)
    return esquema


# A escala da copia entre familias perdeu o teto de 1 (decisao 242): do arquivo menor para o maior, o conteudo cresce.
def _com_o_teto_da_escala(no):
    s = no['properties']['s']
    assert 'maximum' not in s
    s['maximum'] = 1
    return no


def _rascunho_de_antes(esquema):
    _com_o_teto_da_escala(esquema['$defs']['copiado_de'])
    return _com_a_observacao_obrigatoria(esquema)


def _briefing_de_antes(esquema):
    _com_o_teto_da_escala(esquema['properties']['composicoes']['items']['properties']['copiado_de'])
    return esquema


MUDANCAS_DEPOIS_DA_0240 = {'rascunho-tela/1': _rascunho_de_antes, 'briefing/1': _briefing_de_antes}


# onde cada esquema cita o vocabulario-1: (contrato, ponteiro do no com o $ref) -> nome do $defs citado
ALVOS = {
    ('aprovacao/1',
     '/properties/formatos/additionalProperties/properties/arquivo_entregue/properties/extensao'): 'tipo_de_arquivo',
    ('aprovacao/2',
     '/properties/formatos/additionalProperties/properties/arquivo_entregue/properties/extensao'): 'tipo_de_arquivo',
    ('aprovacao/2',
     '/properties/formatos/additionalProperties/properties/aprovado_por/properties/origem'): 'origem_do_disparo',
    ('briefing/1', '/$defs/funcao'): 'funcao',
    ('briefing/1', '/$defs/regra'): 'regra_de_escala',
    ('briefing/1',
     '/properties/composicoes/items/properties/confirmacao/oneOf/1/properties/origem'): 'origem_do_disparo',
    ('conferencia-fontes/1', '/properties/texto_como_imagem/properties/origem'): 'origem_do_disparo',
    ('derivacao/1', '/properties/briefing_origem'): 'origem_do_disparo',
    ('derivacao/1', '/properties/apagados_pelo_da/items/properties/origem'): 'origem_do_disparo',
    ('formatos-digitados/1', '/properties/formatos/items/properties/origem'): 'origem_do_disparo',
    ('formatos-digitados/1', '/properties/historico/items/properties/origem'): 'origem_do_disparo',
    ('laudo/1', '/$defs/coberta/properties/sugestao_da_regra/oneOf/1/properties/funcao'): 'funcao_da_decisao_10',
    ('linkados-confirmados/1',
     '/properties/linkados/items/properties/confirmado_por/properties/origem'): 'origem_do_disparo',
    ('manifesto-licenca/1',
     '/properties/textos_como_imagem/items/properties/decidido_por/properties/origem'): 'origem_do_disparo_ou_nulo',
    ('medicoes-sugestao/1', '/$defs/funcao'): 'funcao',
    ('medicoes-tela/1', '/$defs/sessao/properties/origem'): 'origem_do_disparo',
    ('pacote-modelo/1', '/$defs/camada/properties/coberta_no_kv/oneOf/1/properties/sugestao_da_regra/oneOf/1/'
                        'properties/funcao'): 'funcao_da_decisao_10',
    ('pacote-modelo/2', '/$defs/camada/properties/coberta_no_kv/oneOf/1/properties/sugestao_da_regra/oneOf/1/'
                        'properties/funcao'): 'funcao_da_decisao_10',
    ('parametros-entrega/1', '/properties/formatos/additionalProperties/properties/rotacao_sentido/properties/'
                             'confirmado_por/properties/origem'): 'origem_do_disparo',
    ('parametros-entrega/1', '/properties/formatos/additionalProperties/properties/condicao/properties/'
                             'confirmado_por/properties/origem'): 'origem_do_disparo',
    ('parametros-entrega/1', '/properties/formatos/additionalProperties/properties/borda_1px/properties/'
                             'confirmado_por/properties/origem'): 'origem_do_disparo',
    ('parametros-entrega/1', '/properties/formatos/additionalProperties/properties/cor_de_achatamento/properties/'
                             'confirmado_por/properties/origem'): 'origem_do_disparo',
    ('rascunho-tela/1', '/$defs/familia/properties/confirmacao/properties/origem'): 'origem_do_disparo',
    ('rascunho-tela/1', '/$defs/funcao'): 'funcao',
    ('rascunho-tela/1', '/$defs/regra'): 'regra_de_escala',
    ('relatorio-entrega/1', '/properties/arquivos/items/properties/extensao'): 'tipo_de_arquivo_ou_nulo',
    ('render/1', '/properties/derivacao/properties/briefing_origem'): 'origem_do_disparo',
    ('spec/1', '/$defs/valor/properties/confirmacao/oneOf/1/properties/por'): 'origem_do_disparo',
    ('spec-confirmacoes/1', '/properties/acoes/items/properties/tipos/items'): 'tipo_de_arquivo',
    ('spec-confirmacoes/1', '/properties/acoes/items/properties/por'): 'origem_do_disparo',
    ('sugestoes/1', '/$defs/sugestao/properties/funcao'): 'funcao',
    ('sugestoes/1', '/$defs/sugestao/properties/alternativa'): 'funcao',
    ('texto-como-imagem/1', '/properties/faces/items/properties/origem'): 'origem_do_disparo',
    ('texto-como-imagem/1', '/properties/historico/items/properties/origem'): 'origem_do_disparo',
}

# o item de edicao: as 16 propriedades iguais e as 5 regras, cada uma no indice do allOf de cada arquivo
PROPRIEDADES_DA_EDICAO = ('acao', 'caixa', 'doc', 'arquivo', 'medida', 'sangra', 'sangria_do_da', 'do_da', 'piso_do_da',
                          'fundo', 'esticado', 'fator_x', 'fator_y', 'alinhamento', 'alvo', 'referencia')
ITEM_DO_BRIEFING = ('briefing/1', '/properties/composicoes/items/properties/edicoes/items')
ITEM_DO_RASCUNHO = ('rascunho-tela/1', '/$defs/edicao')
REGRAS_DO_BRIEFING = {0: 'regra_elementos', 1: 'regra_caixa', 2: 'regra_esticar', 3: 'regra_alinhar',
                      4: 'regra_alinhar_texto'}
REGRAS_DO_RASCUNHO = {0: 'regra_elementos', 1: 'regra_caixa', 2: 'regra_esticar', 3: 'regra_alinhar_texto',
                      7: 'regra_alinhar'}

# as diferencas do item de edicao que ficam locais (perguntas ao Duda na decisao 232)
SO_NO_RASCUNHO = {'additionalProperties': False}
PROPRIEDADES_SO_DO_RASCUNHO = {'dx', 'dy', 'fator', 'texto', 'fx', 'fy'}
ELEMENTO_DO_BRIEFING = {'elemento': {'type': 'string', 'pattern': '^el[0-9]+$'},
                        'elementos': {'type': 'array', 'minItems': 2, 'maxItems': 500, 'uniqueItems': True,
                                      'items': {'type': 'string', 'pattern': '^el[0-9]+$'}}}
ELEMENTO_DO_RASCUNHO = {'elemento': {'$ref': '#/$defs/id'},
                        'elementos': {'type': 'array', 'minItems': 2, 'maxItems': 500, 'uniqueItems': True,
                                      'items': {'$ref': '#/$defs/id'}}}
REGRAS_SO_DO_RASCUNHO = {
    'mover': {'if': {'properties': {'acao': {'const': 'mover'}}}, 'then': {'required': ['dx', 'dy']}},
    'escalar': {'if': {'properties': {'acao': {'const': 'escalar'}}}, 'then': {'required': ['fator']}},
    'texto': {'if': {'properties': {'acao': {'const': 'texto'}}}, 'then': {'required': ['texto']}},
}
ORDEM_DO_ALLOF_NO_BRIEFING = ('regra_elementos', 'regra_caixa', 'regra_esticar', 'regra_alinhar', 'regra_alinhar_texto')
ORDEM_DO_ALLOF_NO_RASCUNHO = ('regra_elementos', 'regra_caixa', 'regra_esticar', 'regra_alinhar_texto', 'mover',
                              'escalar', 'texto', 'regra_alinhar')

# os esquemas dos processos filhos validam antes do gancho de auditoria e nunca citam outro esquema
ESQUEMAS_DOS_FILHOS = ('estrutura/1', 'recusa/1', 'conversao-cor/1', 'leitura-folha/1', 'leitura-fonte/1',
                       'silhueta/1')

ANOTACOES = {'description', 'title', '$comment', 'examples', 'default', 'deprecated', 'readOnly', 'writeOnly'}
# as palavras-chave cujo valor e um mapa de esquemas, uma lista de esquemas ou um esquema so
_MAPAS = {'properties', 'patternProperties', '$defs', 'definitions', 'dependentSchemas'}
_LISTAS = {'allOf', 'anyOf', 'oneOf', 'prefixItems'}
_UNICOS = {'items', 'additionalProperties', 'not', 'if', 'then', 'else', 'contains', 'propertyNames',
           'unevaluatedProperties', 'unevaluatedItems', 'additionalItems', 'contentSchema'}


# ------------------------------------------------------------------ canon e inline
def _sem_anotacao(no):
    """Tira as anotacoes so onde o dict e um esquema: uma propriedade chamada "title" continua."""
    if not isinstance(no, dict):
        return no
    limpo = {}
    for chave, valor in no.items():
        if chave in ANOTACOES:
            continue
        if chave in _MAPAS and isinstance(valor, dict):
            limpo[chave] = {k: _sem_anotacao(v) for k, v in valor.items()}
        elif chave in _LISTAS and isinstance(valor, list):
            limpo[chave] = [_sem_anotacao(v) for v in valor]
        elif chave in _UNICOS:
            limpo[chave] = [_sem_anotacao(v) for v in valor] if isinstance(valor, list) else _sem_anotacao(valor)
        else:
            limpo[chave] = valor
    return limpo


def canon(esquema):
    """O esquema sem anotacao, com a ordem das chaves, em JSON compacto."""
    return json.dumps(_sem_anotacao(esquema), ensure_ascii=False, separators=(',', ':'))


def impressao(esquema):
    return hashlib.sha256(canon(esquema).encode('utf-8')).hexdigest()


def _no(raiz, ponteiro):
    no = raiz
    for parte in ponteiro.split('/')[1:]:
        parte = parte.replace('~1', '/').replace('~0', '~')
        no = no[int(parte)] if isinstance(no, list) else no[parte]
    return no


def citado(ref):
    """O no que uma ref URN cita, lido do esquema de motor/schemas."""
    base, _, ponteiro = ref.partition('#')
    assert base.startswith(URN), ref
    nome, versao = base[len(URN):].rsplit(':', 1)
    return _no(contratos.carregar_esquema('%s/%s' % (nome, versao)), ponteiro)


def inline(x):
    """Troca cada {..., "$ref": URN} pelas chaves do no citado, ja com o inline dele, na posicao do $ref. A ref local
    (#/...) fica como esta."""
    if isinstance(x, list):
        return [inline(v) for v in x]
    if not isinstance(x, dict):
        return x
    novo = {}
    for chave, valor in x.items():
        if chave == '$ref' and isinstance(valor, str) and valor.startswith(URN):
            for k, v in inline(citado(valor)).items():
                assert k not in x and k not in novo, (valor, k)
                novo[k] = v
        else:
            novo[chave] = inline(valor)
    return novo


def _refs_urn(no, ponteiro=''):
    """(ponteiro do no, ref) de cada $ref URN."""
    if isinstance(no, dict):
        if isinstance(no.get('$ref'), str) and no['$ref'].startswith(URN):
            yield ponteiro, no['$ref']
        for k, v in no.items():
            yield from _refs_urn(v, '%s/%s' % (ponteiro, k.replace('~', '~0').replace('/', '~1')))
    elif isinstance(no, list):
        for i, v in enumerate(no):
            yield from _refs_urn(v, '%s/%d' % (ponteiro, i))


def _enums(no):
    if isinstance(no, dict):
        if isinstance(no.get('enum'), list):
            yield no['enum']
        for v in no.values():
            yield from _enums(v)
    elif isinstance(no, list):
        for v in no:
            yield from _enums(v)


def test_canon_tira_so_anotacao_de_esquema():
    esq = {'type': 'object', 'description': 'sai', 'properties': {
        'title': {'type': 'string', 'title': 'sai', '$comment': 'sai'},
        'default': {'const': {'description': 'fica, e valor'}, 'default': 1}},
        'allOf': [{'examples': [1], 'required': ['title']}], 'items': {'deprecated': True, 'type': 'number'}}
    assert canon(esq) == ('{"type":"object","properties":{"title":{"type":"string"},"default":{"const":'
                          '{"description":"fica, e valor"}}},"allOf":[{"required":["title"]}],'
                          '"items":{"type":"number"}}')


def test_inline_poe_o_citado_na_posicao_do_ref():
    ref = VOCABULARIO + '#/$defs/origem_do_disparo'
    no = {'type': 'string', '$ref': ref, 'description': 'a origem'}
    assert list(inline(no)) == ['type', 'enum', 'description']
    assert inline(no)['enum'] == list(vori.ORIGENS)
    assert inline({'$ref': '#/$defs/id'}) == {'$ref': '#/$defs/id'}
    with pytest.raises(AssertionError):
        inline({'enum': ['x'], '$ref': ref})


# ------------------------------------------------------------------ prova 1: estrutural
@pytest.mark.parametrize('nome', sorted(IMPRESSOES_0240))
def test_esquema_com_ref_e_o_da_0240(nome):
    agora = contratos.carregar_esquema(nome)
    assert list(_refs_urn(agora)), nome
    assert not list(_refs_urn(inline(agora)))
    desfeito = MUDANCAS_DEPOIS_DA_0240.get(nome, lambda e: e)(inline(agora))
    assert impressao(desfeito) == IMPRESSOES_0240[nome]


# ------------------------------------------------------------------ onde ficam os $ref
def _esperados():
    esperado = {chave: '%s#/$defs/%s' % (VOCABULARIO, alvo) for chave, alvo in ALVOS.items()}
    for (nome, base), regras in ((ITEM_DO_BRIEFING, REGRAS_DO_BRIEFING), (ITEM_DO_RASCUNHO, REGRAS_DO_RASCUNHO)):
        for prop in PROPRIEDADES_DA_EDICAO:
            esperado[(nome, '%s/properties/%s' % (base, prop))] = '%s#/$defs/%s' % (EDICAO, prop)
        for indice, regra in regras.items():
            esperado[(nome, '%s/allOf/%d' % (base, indice))] = '%s#/$defs/%s' % (EDICAO, regra)
    return esperado


def test_ref_urn_so_nos_lugares_listados():
    achados = {}
    for nome in contratos.listar_esquemas():
        for ponteiro, ref in _refs_urn(contratos.carregar_esquema(nome)):
            achados[(nome, ponteiro)] = ref
    assert achados == _esperados()
    assert {nome for nome, _p in achados} == set(IMPRESSOES_0240)


def test_no_com_ref_so_guarda_a_descricao_ao_lado():
    for (nome, ponteiro), ref in _esperados().items():
        no = _no(contratos.carregar_esquema(nome), ponteiro)
        assert no['$ref'] == ref
        assert set(no) - {'$ref'} <= ANOTACOES, (nome, ponteiro)


def test_nenhuma_copia_do_vocabulario_sobra_nos_esquemas():
    copias = [list(vf.IDS), list(vf.DECISAO_10), list(vreg.IDS), list(vori.ORIGENS), list(vori.ORIGENS) + [None],
              list(vtip.TIPOS), list(vtip.TIPOS) + [None]]
    for nome in contratos.listar_esquemas():
        if nome == 'vocabulario/1':
            continue
        for enum in _enums(contratos.carregar_esquema(nome)):
            assert enum not in copias, (nome, enum)
    acoes = list(edicao.ACOES)
    for nome in contratos.listar_esquemas():
        if nome != 'edicao/1':
            assert acoes not in list(_enums(contratos.carregar_esquema(nome))), nome


def test_esquemas_dos_filhos_nao_citam_outro_esquema():
    for nome in ESQUEMAS_DOS_FILHOS:
        assert not list(_refs_urn(contratos.carregar_esquema(nome))), nome


# ------------------------------------------------------------------ prova 2: diferencial por no
def _sondas():
    sondas = [None, '', 'x', 0, [], {}, 'DA', 'jpeg', 'rascunho', 'el1', 'abc', True, 1.5, -1,
              [0, 0, 1, 1], [0, 0, 1], [1, 1], [0, 1], ['esq', 'topo'], ['esq', 'esq'],
              {'esq': True, 'topo': False, 'dir': True, 'base': False}, {'esq': True}]
    for nome in ('vocabulario/1', 'edicao/1'):
        for enum in _enums(contratos.carregar_esquema(nome)):
            sondas.extend(enum)
    extras = ({}, {'elementos': ['el1', 'el2']}, {'caixa': [0, 0, 1, 1]},
              {'caixa': [0, 0, 1, 1], 'doc': [0, 0, 1, 1], 'arquivo': 'a', 'medida': [1, 1],
               'sangra': {'esq': True, 'topo': False, 'dir': True, 'base': False}},
              {'fator_x': 1.2, 'fator_y': 0.8}, {'fator_x': 1.2, 'fator_y': 0.8, 'fator': 1.0},
              {'alvo': 'topo', 'referencia': 'margem'}, {'alvo': 'topo'}, {'alinhamento': 'centro'})
    for acao in edicao.ACOES:
        sondas.extend(dict(extra, acao=acao) for extra in extras)
    return sondas


def _resultado(validador, sonda):
    erros = list(validador.iter_errors(sonda))
    melhor = best_match(iter(erros))
    return (not erros, sorted(e.message for e in erros),
            None if melhor is None else (melhor.validator, melhor.message, list(melhor.absolute_path)))


@pytest.mark.parametrize('nome', sorted(IMPRESSOES_0240))
def test_no_com_ref_valida_como_o_citado_sozinho(nome):
    sondas = _sondas()
    for ponteiro, ref in _refs_urn(contratos.carregar_esquema(nome)):
        parte = contratos.validador_de_parte(nome, ponteiro)
        sozinho = Draft202012Validator(inline(citado(ref)))
        for sonda in sondas:
            assert _resultado(parte, sonda) == _resultado(sozinho, sonda), (nome, ponteiro, sonda)


# ------------------------------------------------------------------ prova 3: paridade com os donos
def test_vocabulario_1_tem_os_valores_dos_donos():
    esq = contratos.carregar_esquema('vocabulario/1')
    assert esq['$schema'] == 'https://json-schema.org/draft/2020-12/schema' and esq['$id'] == VOCABULARIO
    assert esq['type'] == 'object' and esq['required'] == ['esquema'] and esq['additionalProperties'] is False
    assert esq['properties'] == {'esquema': {'const': 'vocabulario/1'}}
    assert contratos.citados('vocabulario/1') == ()
    contratos.validar({'esquema': 'vocabulario/1'}, 'vocabulario/1')
    assert esq['$defs'] == {
        'funcao': {'enum': list(vf.IDS)},
        'funcao_da_decisao_10': {'enum': list(vf.DECISAO_10)},
        'regra_de_escala': {'enum': list(vreg.IDS)},
        'origem_do_disparo': {'enum': list(vori.ORIGENS)},
        'origem_do_disparo_ou_nulo': {'enum': list(vori.ORIGENS) + [None]},
        'tipo_de_arquivo': {'enum': list(vtip.TIPOS)},
        'tipo_de_arquivo_ou_nulo': {'enum': list(vtip.TIPOS) + [None]},
    }


def test_edicao_1_tem_as_partes_iguais_e_o_acao_da_tela():
    esq = contratos.carregar_esquema('edicao/1')
    assert esq['$schema'] == 'https://json-schema.org/draft/2020-12/schema' and esq['$id'] == EDICAO
    assert esq['type'] == 'object' and esq['required'] == ['esquema'] and esq['additionalProperties'] is False
    assert esq['properties'] == {'esquema': {'const': 'edicao/1'}}
    assert contratos.citados('edicao/1') == ()
    contratos.validar({'esquema': 'edicao/1'}, 'edicao/1')
    regras = set(REGRAS_DO_BRIEFING.values())
    assert set(esq['$defs']) == set(PROPRIEDADES_DA_EDICAO) | regras
    assert set(REGRAS_DO_RASCUNHO.values()) == regras
    # tirados por script do briefing, so com as chaves de validacao
    for nome, no in esq['$defs'].items():
        assert canon(no) == json.dumps(no, ensure_ascii=False, separators=(',', ':')), nome
    assert esq['$defs']['acao'] == {'enum': list(edicao.ACOES)}


# ------------------------------------------------------------------ prova 4: as diferencas declaradas do item
def test_diferencas_do_item_de_edicao_sao_as_declaradas():
    briefing = inline(_no(contratos.carregar_esquema(ITEM_DO_BRIEFING[0]), ITEM_DO_BRIEFING[1]))
    rascunho = inline(_no(contratos.carregar_esquema(ITEM_DO_RASCUNHO[0]), ITEM_DO_RASCUNHO[1]))
    pb, pr = briefing['properties'], rascunho['properties']
    # a ordem das propriedades difere (alinhamento vem antes de fator_x no rascunho) e nao muda a validacao
    assert set(pr) - set(pb) == PROPRIEDADES_SO_DO_RASCUNHO and set(pb) <= set(pr)
    diferentes = {p for p in pb if canon(pb[p]) != canon(pr[p])}
    assert diferentes == set(ELEMENTO_DO_BRIEFING)
    for prop in diferentes:
        assert _sem_anotacao(pb[prop]) == ELEMENTO_DO_BRIEFING[prop]
        assert _sem_anotacao(pr[prop]) == ELEMENTO_DO_RASCUNHO[prop]
    # fora das propriedades e das regras, so o additionalProperties do rascunho
    resto_b = {k: v for k, v in _sem_anotacao(briefing).items() if k not in ('properties', 'allOf')}
    resto_r = {k: v for k, v in _sem_anotacao(rascunho).items() if k not in ('properties', 'allOf')}
    assert {k: v for k, v in resto_r.items() if k not in resto_b} == SO_NO_RASCUNHO
    assert {k: v for k, v in resto_r.items() if k in resto_b} == resto_b
    # as regras: as 5 comuns sao as do edicao-1, e o rascunho tem mais 3
    defs = contratos.carregar_esquema('edicao/1')['$defs']
    por_canon = {canon(defs[r]): r for r in REGRAS_DO_BRIEFING.values()}
    por_canon.update({canon(no): nome for nome, no in REGRAS_SO_DO_RASCUNHO.items()})
    assert tuple(por_canon.get(canon(r)) for r in briefing['allOf']) == ORDEM_DO_ALLOF_NO_BRIEFING
    assert tuple(por_canon.get(canon(r)) for r in rascunho['allOf']) == ORDEM_DO_ALLOF_NO_RASCUNHO
    for prop in PROPRIEDADES_DA_EDICAO:
        assert canon(pb[prop]) == canon(pr[prop]) == canon(defs[prop]), prop
