# -*- coding: utf-8 -*-
"""Os donos dos vocabularios (decisao 232, 0.25.0).

Os textos se comparam com FOTO_0240, os valores que cada copia tinha na 0.24.0 (git show 66b50ab), escritos aqui.
Nunca com a copia Python que agora deriva do mesmo dono: duas coisas que vem do mesmo lugar nunca diferem.
Cada consumidor Python tambem se compara com a entrada da foto que leva o nome dele, valor a valor: assim volta a
falhar o consumidor que ganhar de novo uma copia escrita ou uma troca por cima do dono.
A paridade de vocabulario-1 e edicao-1 com os donos fica em test_esquemas_ref.py.
"""
import ast
import importlib
import json
import re
import subprocess
import sys

import pytest

from apoio.job import PASTA_MOTOR, PASTA_PACOTE
from vapt.vocabulario import funcoes_de_camada as vf
from vapt.vocabulario import motivos as vmot
from vapt.vocabulario import origem_do_disparo as vori
from vapt.vocabulario import regras_de_escala as vreg
from vapt.vocabulario import tipos_de_arquivo as vtip

# ------------------------------------------------------------------ a foto da 0.24.0
FOTO_0240 = {
    # a ordem dos botoes do passo 2 (ordem B)
    'ordem_b': ('fundo', 'imagem', 'sujeito', 'veu_de_legibilidade', 'grafismo', 'titulo', 'texto_de_apoio', 'cta',
                'icone_de_cta', 'url_ou_contato', 'texto_legal', 'informacao_de_evento', 'destaque_numerico',
                'logo_principal', 'assinatura_institucional', 'selo', 'logo_de_parceiro', 'ajuste_global', 'estrutura',
                'fora_da_peca', 'indeterminado'),
    # tela.js FUNCOES
    'js_funcoes': {
        'fundo': 'fundo', 'imagem': 'imagem', 'sujeito': 'sujeito', 'veu_de_legibilidade': 'véu de legibilidade',
        'grafismo': 'grafismo', 'titulo': 'título', 'texto_de_apoio': 'texto de apoio', 'cta': 'CTA',
        'url_ou_contato': 'URL ou contato', 'texto_legal': 'texto legal', 'informacao_de_evento': 'informação de evento',
        'destaque_numerico': 'destaque numérico', 'icone_de_cta': 'ícone de CTA', 'logo_principal': 'logo principal',
        'assinatura_institucional': 'assinatura institucional', 'selo': 'selo', 'logo_de_parceiro': 'logo de parceiro',
        'ajuste_global': 'ajuste global', 'estrutura': 'estrutura', 'fora_da_peca': 'fora da peça',
        'indeterminado': 'indeterminado'},
    # tela/estado.py NOMES_DAS_FUNCOES
    'estado_nomes_das_funcoes': {
        'fundo': 'fundo', 'imagem': 'imagem', 'sujeito': 'sujeito', 'veu_de_legibilidade': 'véu de legibilidade',
        'grafismo': 'grafismo', 'titulo': 'título', 'texto_de_apoio': 'texto de apoio', 'cta': 'CTA',
        'url_ou_contato': 'URL ou contato', 'texto_legal': 'texto legal', 'informacao_de_evento': 'informação de evento',
        'destaque_numerico': 'destaque numérico', 'icone_de_cta': 'ícone de CTA', 'logo_principal': 'logo principal',
        'assinatura_institucional': 'assinatura institucional', 'selo': 'selo', 'logo_de_parceiro': 'logo de parceiro',
        'ajuste_global': 'ajuste global', 'estrutura': 'estrutura', 'fora_da_peca': 'fora da peça',
        'indeterminado': 'indeterminado'},
    # derivacao/diferenca.py ROTULO, ROTULO_GERAL e NOME_GERAL
    'diferenca_rotulo': {
        'fundo': 'o fundo', 'imagem': 'a imagem', 'sujeito': 'o sujeito',
        'veu_de_legibilidade': 'o véu de legibilidade', 'grafismo': 'o grafismo', 'titulo': 'o título',
        'texto_de_apoio': 'o texto de apoio', 'cta': 'o CTA', 'url_ou_contato': 'a URL ou contato',
        'texto_legal': 'o texto legal', 'informacao_de_evento': 'a informação de evento',
        'destaque_numerico': 'o destaque numérico', 'icone_de_cta': 'o ícone de CTA',
        'logo_principal': 'o logo principal', 'assinatura_institucional': 'a assinatura institucional',
        'selo': 'o selo', 'logo_de_parceiro': 'o logo de parceiro', 'indeterminado': 'a camada sem função definida',
        'ajuste_global': 'o ajuste global', 'estrutura': 'a estrutura', 'fora_da_peca': 'a camada fora da peça'},
    'diferenca_rotulo_geral': 'um elemento',
    'diferenca_nome_geral': 'outra função',
    # derivacao/galeria.py ROTULO e ROTULO_GERAL
    'galeria_rotulo': {
        'titulo': 'o título', 'texto_de_apoio': 'o texto', 'cta': 'a chamada', 'url_ou_contato': 'o contato',
        'texto_legal': 'o legal', 'informacao_de_evento': 'a informação', 'destaque_numerico': 'o destaque',
        'icone_de_cta': 'o ícone', 'logo_principal': 'a marca', 'assinatura_institucional': 'a assinatura',
        'selo': 'o selo', 'logo_de_parceiro': 'os logos', 'grafismo': 'o grafismo', 'sujeito': 'a foto',
        'imagem': 'a imagem', 'fundo': 'o fundo'},
    'galeria_rotulo_geral': 'o elemento',
    # briefing/modelo.py CLASSES, SEM_GEOMETRIA e INVERSA_DECISAO_10
    'briefing_classes': {
        'fundo': 'base', 'imagem': 'base', 'sujeito': 'base', 'veu_de_legibilidade': 'base', 'grafismo': 'base',
        'titulo': 'texto', 'texto_de_apoio': 'texto', 'cta': 'texto', 'url_ou_contato': 'texto', 'texto_legal': 'texto',
        'informacao_de_evento': 'texto', 'destaque_numerico': 'texto', 'icone_de_cta': 'marca',
        'logo_principal': 'marca', 'assinatura_institucional': 'marca', 'selo': 'marca', 'logo_de_parceiro': 'marca',
        'ajuste_global': 'global', 'estrutura': 'global', 'fora_da_peca': 'fora', 'indeterminado': 'indeterminado'},
    'briefing_sem_geometria': ('fora_da_peca', 'estrutura', 'ajuste_global'),
    'briefing_inversa': {'estrutura': 'fora_da_peca', 'fora_da_peca': 'estrutura'},
    # laudo-1.json, pacote-modelo-1.json e pacote-modelo-2.json, sugestao_da_regra.oneOf[1].funcao
    'decisao_10': ('estrutura', 'fora_da_peca'),
    # tela.js CLASSES_FUNCAO, INVERSA, CONTEUDO e FUNCOES_QUE_VIAJAM
    'js_classes_funcao': (('base', 'Imagem e fundo'), ('texto', 'Texto'), ('marca', 'Marca'),
                          ('global', 'Da peça inteira'), ('fora', 'Fora da peça'), ('indeterminado', 'Outra função')),
    'js_inversa': {'estrutura': 'fora_da_peca', 'fora_da_peca': 'estrutura'},
    'js_conteudo': ('titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'url_ou_contato', 'texto_legal',
                    'informacao_de_evento', 'destaque_numerico', 'logo_principal', 'assinatura_institucional', 'selo',
                    'logo_de_parceiro'),
    'js_funcoes_que_viajam': ('titulo', 'texto_de_apoio', 'cta', 'icone_de_cta', 'destaque_numerico',
                              'informacao_de_evento', 'url_ou_contato', 'grafismo'),
    # tela/edicao.py FUNCOES_DA_MARCA e FUNCOES_DO_ICONE
    'edicao_funcoes_da_marca': ('logo_principal', 'assinatura_institucional', 'selo', 'logo_de_parceiro'),
    'edicao_funcoes_do_icone': ('icone_de_cta',),
    # derivacao/escala.py REGRAS
    'escala_regras': ('largura', 'altura', 'lado_curto', 'lado_longo', 'raiz_area', 'constante', 'contain', 'cover'),
    # tela.js REGRAS
    'js_regras': {
        'largura': 'pela largura', 'altura': 'pela altura', 'lado_curto': 'pelo lado menor',
        'lado_longo': 'pelo lado maior', 'raiz_area': 'pela área', 'constante': 'tamanho fixo',
        'contain': 'cabe inteiro na peça', 'cover': 'cobre a peça inteira'},
    # derivacao/diferenca.py REGRAS
    'diferenca_regras': {
        'largura': 'pela largura', 'altura': 'pela altura', 'lado_curto': 'pelo lado menor',
        'lado_longo': 'pelo lado maior', 'raiz_area': 'pela área', 'constante': 'tamanho fixo',
        'contain': 'cabe inteiro na peça', 'cover': 'cobre a peça inteira'},
    # tela.js REGRAS_TEXTO
    'js_regras_texto': {
        'largura': 'Acompanha a largura. Fica pequeno nos formatos estreitos e grande nos largos.',
        'altura': 'Acompanha a altura. Fica pequeno nos formatos baixos e grande nos altos.',
        'lado_curto': 'Acompanha o lado menor. Nos formatos compridos, deitados ou em pé, não cresce demais.',
        'lado_longo': 'Acompanha o lado maior. Nos formatos compridos, deitados ou em pé, cresce junto.',
        'raiz_area': 'Acompanha o tamanho geral da peça. Cresce nas peças maiores e diminui nas menores.',
        'constante': 'Fica do mesmo tamanho do KV.',
        'contain': 'Muda de tamanho como se o KV inteiro coubesse na peça. '
                   'Quanto mais a proporção da peça muda em relação à do KV, menor ele fica.',
        'cover': 'Muda de tamanho como se o KV inteiro cobrisse a peça. '
                 'Quanto mais a proporção da peça muda em relação à do KV, maior ele fica. '
                 'Só o que encosta na borda do KV passa da borda.'},
    # humano.py MEIO_* e ORIGEM_*, briefing/modelo.py:486 (o meio do importar de teste)
    'origem_da': 'da',
    'origem_fixture': 'fixture_de_teste',
    'meio_terminal': 'terminal',
    'meio_tela': 'tela',
    'meio_medicao': 'medicao',
    'meio_importar_teste': 'importar_teste',
    # specs/confirmar.py TIPOS_MIME, tela/estado.py TIPOS_NA_TELA, specs/modelo.py TIPOS_DA_TELA,
    # tela/servidor.py MIME_IMAGEM, tela.js TIPOS_DE_ARQUIVO e NOMES_DOS_TIPOS
    'confirmar_tipos_mime': (('jpg', 'image/jpeg'), ('png', 'image/png')),
    'estado_tipos_na_tela': {'jpg': 'JPEG', 'png': 'PNG'},
    'specs_tipos_da_tela': {'jpg': 'JPG', 'png': 'PNG'},
    'servidor_mime_imagem': {'png': 'image/png', 'jpg': 'image/jpeg'},
    'js_tipos_de_arquivo': (('jpg',), ('png',), ('jpg', 'png')),
    'js_nomes_dos_tipos': {'jpg': 'JPEG', 'png': 'PNG'},
    # os codigos de motivo (derivacao/nucleo.py, render/execucao.py, tela/ato_aprovar.py e os literais)
    'motivos': {
        'SPEC_POR_CONFIRMAR': 'spec_por_confirmar', 'MESTRE_POR_CONFIRMAR': 'mestre_por_confirmar',
        'FAMILIA_SEM_CONFIRMACAO': 'familia_sem_confirmacao', 'FORMATO_DEVOLVIDO': 'formato_devolvido',
        'QUEBRA_SEM_MEDIDA': 'quebra_sem_medida', 'QUADRO_SEM_ESCOLHA': 'quadro_sem_escolha',
        'FALTA_SENTIDO': 'falta_sentido'},
    # tela.js MARCAS e MARCA_GERAL
    'js_marcas': {
        'texto_abaixo_de_8px': 'Texto pequeno', 'fundo_pouco_visivel': 'Fundo cortado',
        'grafismo_acima_da_regra': 'Grafismo grande', 'sangria_da_arte_mudou': 'Sangria muda',
        'conteudo_nao_cabe': 'Conteúdo apertado'},
    'js_marca_geral': 'Atenção',
}


def _igual_valor_a_valor(atual, foto):
    assert list(atual) == list(foto) if isinstance(foto, tuple) else set(atual) == set(foto)
    for chave in foto:
        assert atual[chave] == foto[chave], chave


# ------------------------------------------------------------------ ids e ordem
def test_ids_unicos_na_ordem_b():
    assert len(set(vf.IDS)) == len(vf.IDS) == 21
    assert vf.IDS == FOTO_0240['ordem_b']
    assert tuple(f.id for f in vf.FUNCOES) == vf.IDS
    assert len(set(vreg.IDS)) == len(vreg.IDS)
    assert vreg.IDS == FOTO_0240['escala_regras']
    assert len(set(vtip.TIPOS)) == len(vtip.TIPOS)


def test_as_constantes_das_funcoes_sao_ids():
    assert {vf.FORA, vf.ESTRUTURA, vf.INDETERMINADO, vf.AJUSTE} <= set(vf.IDS)
    assert vf.SEM_GEOMETRIA == FOTO_0240['briefing_sem_geometria']
    assert vf.DECISAO_10 == FOTO_0240['decisao_10']
    assert vf.INVERSA_DECISAO_10 == FOTO_0240['briefing_inversa'] == FOTO_0240['js_inversa']
    assert set(vf.QUE_VIAJAM) == {f.id for f in vf.FUNCOES if f.viaja}


# ------------------------------------------------------------------ os textos contra a foto
def test_rotulo_igual_a_foto():
    _igual_valor_a_valor(vf.ROTULO, FOTO_0240['js_funcoes'])
    _igual_valor_a_valor(vf.ROTULO, FOTO_0240['estado_nomes_das_funcoes'])


def test_com_artigo_igual_a_foto():
    _igual_valor_a_valor(vf.COM_ARTIGO, FOTO_0240['diferenca_rotulo'])
    assert vf.COM_ARTIGO_GERAL == FOTO_0240['diferenca_rotulo_geral']
    assert vf.NOME_GERAL == FOTO_0240['diferenca_nome_geral']


def test_curto_igual_a_foto():
    _igual_valor_a_valor(vf.CURTO, FOTO_0240['galeria_rotulo'])
    assert vf.CURTO_GERAL == FOTO_0240['galeria_rotulo_geral']
    assert all(f.curto is None for f in vf.FUNCOES if f.id not in vf.CURTO)


def test_classes_iguais_a_foto():
    _igual_valor_a_valor(vf.CLASSE, FOTO_0240['briefing_classes'])
    assert vf.ROTULOS_DAS_CLASSES == FOTO_0240['js_classes_funcao']
    assert [c for c, _r in vf.ROTULOS_DAS_CLASSES] == list(dict.fromkeys(vf.CLASSE.values()))


def test_listas_da_tela_iguais_a_foto():
    assert vf.CONTEUDO_DA_TELA == FOTO_0240['js_conteudo']
    assert vf.QUE_VIAJAM == FOTO_0240['js_funcoes_que_viajam']
    marca = tuple(i for i in vf.IDS if vf.CLASSE[i] == 'marca' and i not in FOTO_0240['edicao_funcoes_do_icone'])
    assert marca == FOTO_0240['edicao_funcoes_da_marca']


def test_texto_das_funcoes_igual_ao_aprovado():
    """0.33.0 (F5 da critica da tela, S10): a linha que explica cada funcao, na ordem dos botoes, com o texto que o
    Duda aprovou em 11/12 (escrito a mao em apoio/vocabulario.py)."""
    from apoio.vocabulario import TEXTOS_DAS_FUNCOES_0330
    _igual_valor_a_valor(vf.TEXTO, TEXTOS_DAS_FUNCOES_0330)
    assert tuple(vf.TEXTO) == vf.IDS


def test_regras_iguais_a_foto():
    _igual_valor_a_valor(vreg.ROTULO, FOTO_0240['js_regras'])
    _igual_valor_a_valor(vreg.ROTULO, FOTO_0240['diferenca_regras'])
    _igual_valor_a_valor(vreg.TEXTO, FOTO_0240['js_regras_texto'])
    assert tuple(vreg.ROTULO) == tuple(vreg.TEXTO) == vreg.IDS


def test_origem_do_disparo_igual_a_foto():
    assert vori.ORIGEM_DA == FOTO_0240['origem_da']
    assert vori.ORIGEM_FIXTURE == FOTO_0240['origem_fixture']
    assert vori.ORIGENS == (FOTO_0240['origem_da'], FOTO_0240['origem_fixture'])
    assert vori.MEIO_TERMINAL == FOTO_0240['meio_terminal']
    assert vori.MEIO_TELA == FOTO_0240['meio_tela']
    assert vori.MEIO_MEDICAO == FOTO_0240['meio_medicao']
    assert vori.MEIO_IMPORTAR_TESTE == FOTO_0240['meio_importar_teste']


@pytest.mark.parametrize('por, de_teste', [
    ({}, False),
    ({'meio': 'terminal'}, False),
    ({'meio': 'tela', 'origem': 'da'}, False),
    ({'meio': 'tela', 'origem': 'fixture_de_teste'}, True),
    ({'meio': 'medicao', 'origem': 'da'}, True),
    ({'meio': 'medicao'}, True),
    ({'origem': 'rascunho'}, True),
    ({'origem': None}, True),
])
def test_disparo_de_teste_igual_ao_criterio_da_0240(por, de_teste):
    """O criterio que portao.py:358 e nucleo_aprovar._de_teste tinham escrito na 0.24.0."""
    criterio_0240 = por.get('meio') == 'medicao' or por.get('origem', 'da') != 'da'
    assert criterio_0240 is de_teste
    assert vori.disparo_de_teste(por) is de_teste


@pytest.mark.parametrize('registro, chave, sem_origem, de_teste', [
    ({}, 'origem', None, True),
    ({}, 'origem', 'da', False),
    ({'origem': 'da'}, 'origem', None, False),
    ({'origem': 'fixture_de_teste'}, 'origem', None, True),
    ({'origem': 'fixture_de_teste'}, 'origem', 'da', True),
    ({'origem': None}, 'origem', 'da', True),
    ({'meio': 'medicao', 'origem': 'da'}, 'origem', None, False),
    ({'por': 'fixture_de_teste'}, 'por', 'da', True),
    ({'por': 'da', 'origem': 'fixture_de_teste'}, 'por', 'da', False),
    ({'origem': 'fixture_de_teste'}, 'por', 'da', False),
])
def test_de_teste_olha_so_a_chave_pedida(registro, chave, sem_origem, de_teste):
    """de_teste olha so registro[chave], nunca o meio. Sem a chave, vale sem_origem: None conta como teste, 'da' como
    do DA."""
    assert vori.de_teste(registro, chave=chave, sem_origem=sem_origem) is de_teste


def test_tipos_de_arquivo_iguais_a_foto():
    assert vtip.TIPOS == ('jpg', 'png') == (vtip.JPG, vtip.PNG)
    assert tuple((t, vtip.MIME[t]) for t in vtip.TIPOS) == FOTO_0240['confirmar_tipos_mime']
    assert {t: vtip.MIME[t] for t in (vtip.PNG, vtip.JPG)} == FOTO_0240['servidor_mime_imagem']
    _igual_valor_a_valor(vtip.NA_TELA, FOTO_0240['estado_tipos_na_tela'])
    _igual_valor_a_valor(vtip.NA_TELA, FOTO_0240['js_nomes_dos_tipos'])
    _igual_valor_a_valor(vtip.NA_FOLHA, FOTO_0240['specs_tipos_da_tela'])
    assert list(vtip.NA_TELA) == list(vtip.NA_FOLHA) == list(vtip.TIPOS)
    assert vtip.COMBINACOES == FOTO_0240['js_tipos_de_arquivo']


def test_motivos_e_marcas_iguais_a_foto():
    for nome, valor in FOTO_0240['motivos'].items():
        assert getattr(vmot, nome) == valor, nome
    _igual_valor_a_valor(vmot.MARCAS_DA_GALERIA, FOTO_0240['js_marcas'])
    assert vmot.MARCA_GERAL == FOTO_0240['js_marca_geral']
    assert vmot.AVISOS_DA_GALERIA == tuple(FOTO_0240['js_marcas'])


# ------------------------------------------------------------------ os consumidores Python contra a foto
# (modulo, nome, chave da foto): cada copia que a 0.24.0 tinha e que agora deriva do dono
CONSUMIDORES = (
    ('vapt.tela.estado', 'NOMES_DAS_FUNCOES', 'estado_nomes_das_funcoes'),
    ('vapt.tela.estado', 'TIPOS_NA_TELA', 'estado_tipos_na_tela'),
    ('vapt.specs.modelo', 'TIPOS_DA_TELA', 'specs_tipos_da_tela'),
    ('vapt.specs.confirmar', 'TIPOS_MIME', 'confirmar_tipos_mime'),
    ('vapt.tela.servidor', 'MIME_IMAGEM', 'servidor_mime_imagem'),
    ('vapt.derivacao.diferenca', 'ROTULO', 'diferenca_rotulo'),
    ('vapt.derivacao.diferenca', 'ROTULO_GERAL', 'diferenca_rotulo_geral'),
    ('vapt.derivacao.diferenca', 'NOME_GERAL', 'diferenca_nome_geral'),
    ('vapt.derivacao.diferenca', 'REGRAS', 'diferenca_regras'),
    ('vapt.derivacao.galeria', 'ROTULO', 'galeria_rotulo'),
    ('vapt.derivacao.galeria', 'ROTULO_GERAL', 'galeria_rotulo_geral'),
    ('vapt.derivacao.escala', 'REGRAS', 'escala_regras'),
    ('vapt.briefing.modelo', 'CLASSES', 'briefing_classes'),
    ('vapt.briefing.modelo', 'SEM_GEOMETRIA', 'briefing_sem_geometria'),
    ('vapt.briefing.modelo', 'INVERSA_DECISAO_10', 'briefing_inversa'),
    ('vapt.tela.edicao', 'FUNCOES_DA_MARCA', 'edicao_funcoes_da_marca'),
    ('vapt.tela.edicao', 'FUNCOES_DO_ICONE', 'edicao_funcoes_do_icone'),
)


@pytest.mark.parametrize('modulo, nome, chave', CONSUMIDORES, ids=['%s.%s' % (m.rsplit('.', 1)[1], n)
                                                                   for m, n, _c in CONSUMIDORES])
def test_consumidor_igual_a_foto(modulo, nome, chave):
    atual, foto = getattr(importlib.import_module(modulo), nome), FOTO_0240[chave]
    assert type(atual) is type(foto), (type(atual), type(foto))
    if isinstance(foto, dict):
        _igual_valor_a_valor(atual, foto)
    else:
        assert atual == foto


def test_mime_imagem_do_servidor_na_ordem_da_foto():
    from vapt.tela import servidor
    assert list(servidor.MIME_IMAGEM.items()) == list(FOTO_0240['servidor_mime_imagem'].items())


# ------------------------------------------------------------------ os donos so carregam a biblioteca padrao
SONDA_DOS_DONOS = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from vapt.vocabulario import funcoes_de_camada, motivos, origem_do_disparo, regras_de_escala, tipos_de_arquivo
print(json.dumps(sorted(n for n in sys.modules if n == 'vapt' or n.startswith(('vapt.', 'jsonschema', 'referencing')))))
'''


def test_os_donos_carregam_so_a_biblioteca_padrao():
    r = subprocess.run([sys.executable, '-I', '-c', SONDA_DOS_DONOS, str(PASTA_MOTOR)], capture_output=True, text=True,
                       encoding='utf-8', timeout=120)
    assert r.returncode == 0, r.stderr
    carregados = set(json.loads(r.stdout.strip().splitlines()[-1]))
    assert carregados == {'vapt', 'vapt.vocabulario', 'vapt.vocabulario.funcoes_de_camada', 'vapt.vocabulario.motivos',
                          'vapt.vocabulario.origem_do_disparo', 'vapt.vocabulario.regras_de_escala',
                          'vapt.vocabulario.tipos_de_arquivo'}


def test_os_donos_so_importam_typing():
    for p in sorted((PASTA_PACOTE / 'vocabulario').glob('*.py')):
        for no in ast.walk(ast.parse(p.read_text(encoding='utf-8'))):
            if isinstance(no, ast.Import):
                assert False, (p.name, [a.name for a in no.names])
            if isinstance(no, ast.ImportFrom):
                assert no.module == 'typing' and no.level == 0, (p.name, no.module)
    assert (PASTA_PACOTE / 'vocabulario' / '__init__.py').read_text(encoding='utf-8') == ''


# ------------------------------------------------------------------ apelidos fixos (teste de AST)
APELIDOS = {'funcoes_de_camada': 'vf', 'regras_de_escala': 'vreg', 'origem_do_disparo': 'vori',
            'tipos_de_arquivo': 'vtip', 'motivos': 'vmot'}
NOMES_RESERVADOS = frozenset(APELIDOS.values())
PACOTE = 'vapt.vocabulario'
_CONSTANTE = re.compile(r'^[A-Z][A-Z0-9_]*$')


def _modulo_absoluto(no, rel):
    if not no.level:
        return no.module or ''
    pacote = ['vapt'] + rel.split('/')[:-1]
    base = pacote[:len(pacote) - (no.level - 1)]
    return '.'.join(base + ([no.module] if no.module else []))


def _constante_do_dono(modulo, nome):
    if not _CONSTANTE.match(nome):
        return False
    try:
        return hasattr(importlib.import_module(modulo), nome)
    except ImportError:
        return False


def _violacoes(fonte, rel):
    """(arquivo, linha, nome) de cada import do dono fora da regra e de cada nome que liga um apelido fixo.

    Regra 1: o import de vapt.vocabulario.<modulo> fica no topo do modulo e usa o apelido fixo, ou importa so
    constantes pelo nome. Regra 2: nenhuma funcao, classe, parametro, atribuicao, laco, with, except ou import local
    liga vf, vreg, vori, vtip ou vmot."""
    arvore = ast.parse(fonte)
    do_topo = {id(no) for no in arvore.body}
    achados = []
    for no in ast.walk(arvore):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and no.name in NOMES_RESERVADOS:
            achados.append((rel, no.lineno, no.name))
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            a = no.args
            for arg in a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]:
                if arg.arg in NOMES_RESERVADOS:
                    achados.append((rel, arg.lineno, arg.arg))
        elif isinstance(no, ast.Name) and isinstance(no.ctx, (ast.Store, ast.Del)) and no.id in NOMES_RESERVADOS:
            achados.append((rel, no.lineno, no.id))
        elif isinstance(no, ast.ExceptHandler) and no.name in NOMES_RESERVADOS:
            achados.append((rel, no.lineno, no.name))
        elif isinstance(no, (ast.Global, ast.Nonlocal)):
            achados += [(rel, no.lineno, n) for n in no.names if n in NOMES_RESERVADOS]
        elif isinstance(no, ast.ImportFrom):
            modulo = _modulo_absoluto(no, rel)
            no_topo = id(no) in do_topo
            for alias in no.names:
                ligado = alias.asname or alias.name
                if modulo == PACOTE:
                    certo = no_topo and alias.asname is not None and APELIDOS.get(alias.name) == alias.asname
                elif modulo.startswith(PACOTE + '.'):
                    certo = (no_topo and alias.asname in (None, alias.name)
                             and _constante_do_dono(modulo, alias.name))
                elif modulo == 'vapt' and alias.name == 'vocabulario':
                    certo = False
                else:
                    certo = ligado not in NOMES_RESERVADOS
                if not certo:
                    achados.append((rel, no.lineno, ligado))
        elif isinstance(no, ast.Import):
            for alias in no.names:
                ligado = alias.asname or alias.name.split('.')[0]
                if alias.name == PACOTE or alias.name.startswith(PACOTE + '.'):
                    mod = alias.name[len(PACOTE) + 1:]
                    certo = id(no) in do_topo and mod in APELIDOS and APELIDOS[mod] == alias.asname
                else:
                    certo = ligado not in NOMES_RESERVADOS
                if not certo:
                    achados.append((rel, no.lineno, ligado))
    return achados


def test_imports_do_dono_usam_o_apelido_fixo():
    achados = []
    for p in sorted(PASTA_PACOTE.rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        achados += _violacoes(p.read_text(encoding='utf-8'), p.relative_to(PASTA_PACOTE).as_posix())
    assert achados == []


@pytest.mark.parametrize('fonte', [
    'def f(vf):\n    pass\n',
    'def f(*, vreg=None):\n    pass\n',
    'def f(**vmot):\n    pass\n',
    'g = lambda vori: 0\n',
    'def f():\n    vori = 1\n',
    'vf = 1\n',
    'def vreg():\n    pass\n',
    'class vtip:\n    pass\n',
    'def f():\n    for vtip in []:\n        pass\n',
    'x = [0 for vmot in []]\n',
    'def f():\n    with open("x") as vori:\n        pass\n',
    'def f():\n    try:\n        pass\n    except Exception as vmot:\n        pass\n',
    'def f():\n    global vf\n',
    'def f():\n    from vapt.vocabulario import funcoes_de_camada as vf\n',
    'def f():\n    import vapt.vocabulario.motivos as vmot\n',
    'def f():\n    from vapt.vocabulario.motivos import FALTA_SENTIDO\n',
    'from vapt.vocabulario import origem_do_disparo\n',
    'from vapt.vocabulario import origem_do_disparo as origem\n',
    'from vapt.vocabulario import regras_de_escala as vf\n',
    'from vapt.tela import estado as vf\n',
    'import vapt.vocabulario.motivos\n',
    'import vapt.vocabulario.motivos as motivos\n',
    'import os as vtip\n',
    'from vapt import vocabulario\n',
    'from vapt.vocabulario.origem_do_disparo import disparo_de_teste\n',
    'from vapt.vocabulario.tipos_de_arquivo import JPG as J\n',
    'from vapt.vocabulario.tipos_de_arquivo import NAO_EXISTE\n',
    'from vapt.vocabulario.tipos_de_arquivo import *\n',
])
def test_o_ast_pega_a_colisao(fonte):
    assert _violacoes(fonte, 'tela/x.py')


def test_o_ast_pega_o_import_relativo():
    assert _violacoes('from ..vocabulario import motivos\n', 'tela/x.py')
    assert _violacoes('from .vocabulario import motivos as m\n', 'x.py')


def test_o_ast_aceita_o_apelido_e_a_constante_pelo_nome():
    fonte = ('from vapt.vocabulario import funcoes_de_camada as vf, motivos as vmot\n'
             'from vapt.vocabulario import origem_do_disparo as vori\n'
             'import vapt.vocabulario.regras_de_escala as vreg\n'
             'from ..vocabulario import tipos_de_arquivo as vtip\n'
             'from vapt.vocabulario.origem_do_disparo import MEIO_MEDICAO, ORIGEM_DA\n'
             'ORIGEM = ORIGEM_DA\n'
             'def f(origem, tipos, regras, motivos):\n'
             '    return vf.IDS, vreg.IDS, vori.ORIGEM_DA, vtip.TIPOS, vmot.FALTA_SENTIDO, MEIO_MEDICAO\n')
    assert _violacoes(fonte, 'tela/x.py') == []
