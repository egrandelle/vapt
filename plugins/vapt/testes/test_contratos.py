# -*- coding: utf-8 -*-
import json

import pytest
from jsonschema.validators import validator_for

from vapt import contratos
from vapt.contratos import ErroContrato


def test_todos_os_esquemas_sao_validos_e_batem_com_o_nome():
    nomes = contratos.listar_esquemas()
    assert {'estado/1', 'estrutura/1', 'laudo/1', 'envelope/1', 'fontes-de-limites/1', 'recusa/1'} <= set(nomes)
    for nome in nomes:
        esquema = contratos.carregar_esquema(nome)
        validator_for(esquema).check_schema(esquema)
        assert esquema['properties']['esquema'] == {'const': nome}
        assert esquema['$id'] == 'urn:vapt:schema:%s' % nome.replace('/', ':')


def test_modo_dados_saiu_dos_esquemas():
    """decisoes-v1.md, 229: o esquema do modo de dados sai do repositorio, e ninguem pede modo-dados/1."""
    assert 'modo-dados/1' not in contratos.listar_esquemas()
    with pytest.raises(ErroContrato, match='esquema não encontrado'):
        contratos.carregar_esquema('modo-dados/1')


def test_campos_de_modo_sairam_dos_obrigatorios():
    """Os campos de modo ficam aceitos, para os arquivos de antes da 0.23.0, mas nenhum esquema os exige."""
    for nome, campos in (('estado/1', ('modo_dados', 'teto_modo_dados')), ('briefing/1', ('modo_dados',)),
                         ('envelope/1', ('modo_dados',)), ('pacote-modelo/2', ('modo_dados',)),
                         ('pacote-specs/1', ('modo_dados',)), ('sugestoes/1', ('modo_dados',)),
                         ('doctor/1', ('teto_modo_dados',))):
        esquema = contratos.carregar_esquema(nome)
        for campo in campos:
            assert campo not in esquema.get('required', []), (nome, campo)
            assert campo in esquema['properties'], (nome, campo)
    # os condicionais por modo sairam junto: nenhum if olha o modo_dados
    for nome in ('envelope/1', 'pacote-modelo/2', 'pacote-specs/1'):
        texto = json.dumps(contratos.carregar_esquema(nome).get('allOf', []))
        assert 'modo_dados' not in texto, nome


def test_nome_de_contrato_invalido():
    with pytest.raises(ValueError):
        contratos.arquivo_do_esquema('estado')
    with pytest.raises(ErroContrato, match='esquema não encontrado'):
        contratos.carregar_esquema('naoexiste/1')


def _estado_valido():
    return {'esquema': 'estado/1', 'job_id': '0' * 32, 'criado_em': '2026-10-29T10:00:00-03:00',
            'atualizado_em': '2026-10-29T10:00:00-03:00', 'motor_versao': '0.1.0', 'entradas': {}, 'fases': {},
            'proxima': {'tipo': 'concluido', 'fase': None, 'o_que_fazer': 'nada'}}


def test_estado_antigo_com_modo_e_teto_continua_valido():
    estado = dict(_estado_valido(), modo_dados='c', teto_modo_dados='b')
    contratos.validar(estado, 'estado/1')
    contratos.validar(dict(estado, modo_dados=None, teto_modo_dados=None), 'estado/1')


def test_erro_claro_com_campo():
    estado = _estado_valido()
    estado['modo_dados'] = 'z'
    with pytest.raises(ErroContrato) as e:
        contratos.validar(estado, 'estado/1', origem='estado.json')
    texto = str(e.value)
    assert 'estado.json' in texto and 'estado/1' in texto and '/modo_dados' in texto
    assert e.value.onde == '/modo_dados'
    estado = dict(_estado_valido(), teto_modo_dados='z')
    with pytest.raises(ErroContrato):
        contratos.validar(estado, 'estado/1')


def test_campo_esquema_tem_de_bater():
    estado = _estado_valido()
    contratos.validar(estado, 'estado/1')
    estado['esquema'] = 'estado/2'
    with pytest.raises(ErroContrato):
        contratos.validar(estado, 'estado/1')


def test_gravar_e_atomico_e_valida_antes(tmp_path):
    destino = tmp_path / 'estado.json'
    contratos.gravar(destino, _estado_valido(), 'estado/1')
    original = destino.read_bytes()
    ruim = _estado_valido()
    ruim['job_id'] = 'x'
    with pytest.raises(ErroContrato):
        contratos.gravar(destino, ruim, 'estado/1')
    assert destino.read_bytes() == original
    assert [p.name for p in tmp_path.iterdir()] == ['estado.json']
    assert contratos.ler(destino, 'estado/1')['job_id'] == '0' * 32


def test_ler_arquivo_ausente_ou_quebrado(tmp_path):
    with pytest.raises(ErroContrato, match='arquivo não encontrado'):
        contratos.ler(tmp_path / 'nada.json', 'estado/1')
    (tmp_path / 'quebrado.json').write_text('{', encoding='utf-8')
    with pytest.raises(ErroContrato, match='JSON inválido'):
        contratos.ler(tmp_path / 'quebrado.json', 'estado/1')


def _envelope(**extra):
    base = {'esquema': 'envelope/1', 'comando': 'ler', 'fase': None, 'situacao': 'ok',
            'codigo': 0, 'o_que_fazer': None, 'contagens': {'camadas': 3}, 'ids': {'job_id': 'ab' * 16},
            'numeros': {'tempo_s': 1.5}, 'segredos_bloqueados': 0}
    base.update(extra)
    return base


def test_envelope_sem_modo_dados_e_valido():
    contratos.validar(_envelope(), 'envelope/1')
    contratos.validar(_envelope(conteudo={'camadas': [{'layer_id': 4, 'nome': 'x', 'textos': ['y']}],
                                          'miniaturas': ['sugestoes/miniaturas/4.png']}), 'envelope/1')
    with pytest.raises(ErroContrato):
        contratos.validar(_envelope(conteudo={'miniaturas': ['laudo/miniaturas/4.png']}), 'envelope/1')


def test_envelope_antigo_com_modo_dados_continua_valido():
    for modo in ('a', 'b', 'c'):
        contratos.validar(_envelope(modo_dados=modo), 'envelope/1')
    # o if/then do modo c saiu: o conteudo nao depende mais do campo antigo
    contratos.validar(_envelope(modo_dados='c', conteudo={'camadas': []}), 'envelope/1')
    with pytest.raises(ErroContrato):
        contratos.validar(_envelope(modo_dados='z'), 'envelope/1')


def test_envelope_nao_aceita_nome_de_arquivo_em_ids():
    with pytest.raises(ErroContrato):
        contratos.validar(_envelope(ids={'arquivo': 'kv final.psd'}), 'envelope/1')


# ------------------------------------------------------------------ o esquema e o dono do contrato do envelope (0.24.0)
# os valores de contagens, ids e numeros do esquema de antes da 0.24.0, copiados: as chaves declaradas aceitam o mesmo
VALORES_DE_ANTES = {'contagens': {'type': 'integer'},
                    'ids': {'oneOf': [{'type': 'integer'}, {'type': 'string', 'pattern': '^[0-9a-f]{8,64}$'},
                                      {'type': 'array', 'items': {'type': 'integer'}}]},
                    'numeros': {'type': ['number', 'null']}}
AMOSTRAS = (0, 7, -1, 1.5, None, True, 'ab' * 8, 'AB' * 8, 'kv.psd', [1, 2], [1, 'a'], {}, float('inf'))


def _resolver(esquema, no):
    ref = no['$ref']
    assert ref.startswith('#/$defs/'), ref
    return esquema['$defs'][ref[len('#/$defs/'):]]


@pytest.mark.parametrize('campo', sorted(VALORES_DE_ANTES))
def test_envelope_declara_as_chaves_sem_ficar_mais_estrito(campo):
    """Cada chave declarada (properties) e cada familia (patternProperties) resolve para o mesmo valor do
    additionalProperties, que e o valor de antes. Nenhum envelope de antes deixa de valer."""
    esquema = contratos.carregar_esquema('envelope/1')
    bloco = esquema['properties'][campo]
    assert bloco['propertyNames'] == {'pattern': '^[a-z][a-z0-9_]*$'}
    assert _resolver(esquema, bloco['additionalProperties']) == VALORES_DE_ANTES[campo]
    declaradas = list(bloco.get('properties', {}).values()) + list(bloco.get('patternProperties', {}).values())
    assert declaradas
    for no in declaradas:
        assert no == bloco['additionalProperties']
    chaves = list(bloco.get('properties', {})) + ['%sx' % p.lstrip('^') for p in bloco.get('patternProperties', {})]
    validador = validator_for(VALORES_DE_ANTES[campo])(VALORES_DE_ANTES[campo])
    for chave in chaves + ['chave_que_nenhuma_skill_le']:
        for valor in AMOSTRAS:
            antes = validador.is_valid(valor)
            try:
                contratos.validar(_envelope(**{campo: {chave: valor}}), 'envelope/1')
                agora = True
            except ErroContrato:
                agora = False
            assert agora is antes, (campo, chave, valor)


def test_envelope_pede_so_aceita_os_pedidos_do_motor():
    from vapt import resultado
    esquema = contratos.carregar_esquema('envelope/1')
    assert esquema['properties']['pede']['enum'] == list(resultado.PEDIDOS)
    assert 'pede' not in esquema['required']
    for pede in resultado.PEDIDOS:
        contratos.validar(_envelope(pede=pede), 'envelope/1')
    for ruim in ('x', None, ''):
        with pytest.raises(ErroContrato):
            contratos.validar(_envelope(pede=ruim), 'envelope/1')


def test_situacao_do_esquema_e_a_do_resultado():
    from vapt import resultado
    from vapt.sugestao import envelope
    esquema = contratos.carregar_esquema('envelope/1')
    assert esquema['properties']['situacao']['enum'] == list(resultado.SITUACOES)
    assert envelope.SITUACOES is resultado.SITUACOES


# ------------------------------------------------------------------ arquivos de antes da 0.23.0 (decisoes-v1.md, 229)
def test_briefing_antigo_com_modo_dados_continua_valido():
    import test_derivacao_apoio as ap
    b = ap.briefing()
    assert 'modo_dados' not in b
    contratos.validar(b, 'briefing/1')
    for valor in ('a', 'b', 'c', None):
        contratos.validar(dict(b, modo_dados=ap.decisao(valor)), 'briefing/1')
    contratos.validar(dict(b, modo_dados={'valor': 'c', 'situacao': 'confirmado',
                                         'origem': {'tipo': 'da', 'ref': 'briefing/modo-dados.json'}}), 'briefing/1')


def test_pacote_modelo_antigo_com_modo_dados_continua_valido():
    from vapt.sugestao import pacote
    from test_sugestao_apoio import laudo_cheio_de_conteudo
    p, _ = pacote.montar_pacote(laudo_cheio_de_conteudo()[0], job_id='0' * 32)
    assert 'modo_dados' not in p
    contratos.validar(p, 'pacote-modelo/2')
    for modo in ('a', 'b', 'c'):
        contratos.validar(dict(p, modo_dados=modo), 'pacote-modelo/2')


def _pacote_specs(**extra):
    p = {'esquema': 'pacote-specs/1', 'job_id': 'ab' * 16, 'exposto': {'textos': True}, 'campos': ['dimensao'],
         'contagens': {'folhas': 1, 'trechos': 1, 'trechos_mapeados': 0, 'formatos': 1, 'segredos_bloqueados': 0},
         'folhas': [{'id': 'f1', 'formato': 'html', 'n_paginas': 1, 'camada_texto': True, 'veiculador': 'veiculo'}],
         'alvos': [{'id': 'veiculo', 'nivel': 'veiculador', 'chave': None, 'pagina': None, 'folha': None}],
         'trechos': [{'folha': 'f1', 'trecho': 't1', 'pagina': 1, 'texto': 'Formato 300x600', 'rotulo': None,
                      'secao': None, 'mapeado': False}]}
    p.update(extra)
    return p


def test_pacote_specs_antigo_com_modo_dados_continua_valido():
    contratos.validar(_pacote_specs(), 'pacote-specs/1')
    for modo in ('a', 'b'):
        contratos.validar(_pacote_specs(modo_dados=modo), 'pacote-specs/1')
    # o pacote do modo c ia fechado: sem textos, sem folhas, sem alvos e sem trechos
    contratos.validar(_pacote_specs(modo_dados='c', exposto={'textos': False}, folhas=[], alvos=[], trechos=[]),
                      'pacote-specs/1')
    with pytest.raises(ErroContrato):
        contratos.validar(_pacote_specs(modo_dados='z'), 'pacote-specs/1')


def test_sugestoes_validadas_antigas_com_modo_dados_continuam_validas():
    base = {'esquema': 'sugestoes/1', 'pacote_sha256': 'a' * 64,
            'sugestoes': [{'layer_id': 10, 'funcao': 'grafismo', 'alternativa': 'estrutura'}]}
    contratos.validar(base, 'sugestoes/1')
    validado = dict(base, job_id='0' * 32, arquivo_sha256='ab' * 32)
    contratos.validar(validado, 'sugestoes/1')
    for modo in ('a', 'b'):
        contratos.validar(dict(validado, modo_dados=modo), 'sugestoes/1')
    # o enum do campo antigo segue a/b, e ele so vale junto com os ids do motor
    for ruim in (dict(validado, modo_dados='c'), dict(base, modo_dados='a'), dict(base, job_id='0' * 32),
                 dict(base, arquivo_sha256='ab' * 32), dict(base, modo_dados='a', job_id='0' * 32)):
        with pytest.raises(ErroContrato):
            contratos.validar(ruim, 'sugestoes/1')


def test_doctor_antigo_com_teto_continua_valido():
    relatorio = {'esquema': 'doctor/1', 'motor_versao': '0.22.1', 'gerado_em': '2026-12-01T10:00:00+00:00',
                 'plataforma': {'sistema': 'win32', 'isolador': 'windows', 'python_versao': '3.14.0',
                                'python_executavel': 'python', 'em_venv': True},
                 'pasta_dados': None, 'verificacoes': [],
                 'resumo': {'verificacoes': 0, 'ok': 0, 'falhas': 0, 'avisos': 0, 'pulados': 0}, 'codigo': 0}
    contratos.validar(relatorio, 'doctor/1')
    for teto in ('a', 'b', 'c', None):
        contratos.validar(dict(relatorio, teto_modo_dados=teto), 'doctor/1')
    with pytest.raises(ErroContrato):
        contratos.validar(dict(relatorio, teto_modo_dados='z'), 'doctor/1')


def test_laudo_minimo_valido_e_d9_aposentada():
    laudo = {
        'esquema': 'laudo/1',
        'origem': {'arquivo': 'teste.psd', 'sha256': 'a' * 64, 'bytes': 10, 'gravado_por': {'programa': None, 'versao': None},
                   'psd_tools': '1.26.0', 'motor': '0.1.0'},
        'documento': {'largura': 1, 'altura': 1, 'modo': 'RGB', 'bits': 8, 'icc': None, 'pranchetas': [],
                      'layer_comps': [], 'tem_previa': True, 'quadros': [], 'variantes_ocultas': []},
        'camadas': [], 'fontes_usadas': [],
        'prova_pixel': {'feita': False, 'motivo': 'sem_merged',
                        'limiar': {'limite_id': 'prova_pixel.limiar_diferenca', 'valor': 24, 'situacao': 'medido',
                                   'efeito': 'registra'}},
        'regras': {'B1': {'descricao': 'x', 'situacao': 'bloqueante', 'fonte': {'arquivo': 'pesquisa/corpus-testes.md'}}},
        'recusas': [], 'recursos': {'tempo_s': 0.1, 'orcamento_bytes': 1},
        'resumo': {'n_camadas': 0, 'por_situacao': {'lida': 0, 'degradada': 0, 'bloqueante': 0},
                   'por_situacao_visiveis': {'lida': 0, 'degradada': 0, 'bloqueante': 0}, 'por_regra': {}, 'n_quadros': 0},
    }
    contratos.validar(laudo, 'laudo/1')
    laudo['regras']['D9'] = {'descricao': 'x', 'situacao': 'degradada', 'fonte': {'arquivo': 'pesquisa/x.md'}}
    with pytest.raises(ErroContrato):
        contratos.validar(laudo, 'laudo/1')


def test_coberta_no_kv_e_sugestao_nunca_valor():
    esquema = contratos.carregar_esquema('laudo/1')
    coberta = esquema['$defs']['coberta']
    assert 'funcao' not in coberta['properties']
    assert coberta['properties']['sugestao_da_regra']['oneOf'][1]['properties']['regra'] == {'const': 'decisao-10'}


def test_registro_de_limites_segue_o_contrato():
    from vapt.limites import ARQUIVO_REGISTRO
    contratos.ler(ARQUIVO_REGISTRO, 'fontes-de-limites/1')
    dados = json.loads(ARQUIVO_REGISTRO.read_text(encoding='utf-8'))
    ruim = dict(dados['limites'][0], id='teste.ruim', situacao='a_calibrar', efeito='reprova')
    with pytest.raises(ErroContrato):
        contratos.validar({'esquema': 'fontes-de-limites/1', 'limites': [ruim]}, 'fontes-de-limites/1')


def test_estrutura_declara_as_contagens_inteiras_de_pixel():
    from test_laudo_regras import camada, estrutura
    px = {'erro': None, 'pulado': None, 'fracao_coberta': 0.5, 'fracao_canvas': 0.5, 'px_visiveis': 10,
          'px_cobertos': 5, 'px_area_ref': 20}
    est = estrutura([camada(1, pixels=px)])
    est['prova_pixel'] = {'feita': True, 'motivo': None, 'px_acima_qualquer_canal': 3, 'px_total': 5000}
    contratos.validar(est, 'estrutura/1')
    for campo, valor in (('px_visiveis', 10.5), ('px_cobertos', '5'), ('px_area_ref', -1), ('pulado', 3)):
        ruim = estrutura([camada(1, pixels=dict(px, **{campo: valor}))])
        with pytest.raises(ErroContrato):
            contratos.validar(ruim, 'estrutura/1')
    for campo, valor in (('px_acima_qualquer_canal', 2.5), ('px_total', '5000')):
        ruim = estrutura([camada(1, pixels=px)])
        ruim['prova_pixel'] = dict(est['prova_pixel'], **{campo: valor})
        with pytest.raises(ErroContrato):
            contratos.validar(ruim, 'estrutura/1')


def test_formatos_digitados_so_aceitam_medida_inteira_positiva_e_origem_conhecida():
    """0.9.2: briefing/formatos-digitados.json (formatos-digitados/1), gravado so pelo ato da tela."""
    por = {'usuario': 'u', 'maquina': 'm', 'meio': 'tela', 'quando': '2026-11-16T10:00:00-03:00'}
    dados = {'esquema': 'formatos-digitados/1', 'job_id': 'ab' * 16,
             'formatos': [{'largura': 1080, 'altura': 1920, 'origem': 'da', 'decidido_por': por}],
             'historico': [{'acao': 'acrescentar', 'largura': 1080, 'altura': 1920, 'origem': 'da', 'por': por}]}
    contratos.validar(dados, 'formatos-digitados/1')
    for campo, valor in (('largura', 0), ('altura', 10.5), ('origem', 'claude'), ('nome', 'x')):
        ruim = json.loads(json.dumps(dados))
        ruim['formatos'][0][campo] = valor
        with pytest.raises(ErroContrato):
            contratos.validar(ruim, 'formatos-digitados/1')
    ruim = json.loads(json.dumps(dados))
    ruim['historico'][0]['acao'] = 'apagar'
    with pytest.raises(ErroContrato):
        contratos.validar(ruim, 'formatos-digitados/1')
