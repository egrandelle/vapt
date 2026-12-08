# -*- coding: utf-8 -*-
"""Versao do plugin: uma fonte so (o manifesto), com a entrada do CHANGELOG na mesma versao. As bibliotecas de specs
ficam congeladas e nao seguem o manifesto (0.22.1: o hash delas entra na fase specs).

A versao vem so de .claude-plugin/plugin.json (vapt.__version__ le de la). O M7c entrega contratos novos
(pacote-modelo/2, sugestoes/1, medicoes-sugestao/1), e a versao que os leva e a 0.9.0 ou uma posterior; perfil-marca/1
e marca-job/1 sairam com a biblioteca da agencia na 0.19.0 (nº213); modo-dados/1 saiu com os modos de dados na 0.23.0
(nº229); o texto como imagem (texto-como-imagem/1) sai na 0.9.1 ou depois. A primeira entrada do CHANGELOG e a da versao do manifesto, e o texto dele segue a regra de
escrita do projeto (sem travessao nem meia-risca).
"""
import json
import re

from apoio.job import RAIZ_PLUGIN

import vapt

MANIFESTO = RAIZ_PLUGIN / '.claude-plugin' / 'plugin.json'
CHANGELOG = RAIZ_PLUGIN.parent.parent / 'CHANGELOG.md'
SCHEMAS = RAIZ_PLUGIN / 'motor' / 'schemas'
CONTRATOS_DO_M7C = ('pacote-modelo-2.json', 'sugestoes-1.json', 'medicoes-sugestao-1.json')
# 0.19.0 (nº213): os contratos da biblioteca da agencia sairam junto com ela
CONTRATOS_QUE_SAIRAM_NA_0_19_0 = ('perfil-marca-1.json', 'marca-job-1.json')
# 0.23.0 (nº229): o esquema da escolha do modo de dados saiu junto com os modos e o teto
CONTRATOS_QUE_SAIRAM_NA_0_23_0 = ('modo-dados-1.json',)


def _versao_do_manifesto():
    return json.loads(MANIFESTO.read_text(encoding='utf-8'))['version']


def _tupla(versao):
    assert re.fullmatch(r'\d+\.\d+\.\d+', versao), versao
    return tuple(int(p) for p in versao.split('.'))


def test_o_motor_le_a_versao_do_manifesto():
    assert vapt.__version__ == _versao_do_manifesto()


def test_contratos_do_m7c_saem_na_0_9_0_ou_depois():
    for nome in CONTRATOS_DO_M7C:
        assert (SCHEMAS / nome).is_file(), nome
    assert _tupla(_versao_do_manifesto()) >= (0, 9, 0)


def test_contratos_da_biblioteca_da_agencia_sairam():
    for nome in CONTRATOS_QUE_SAIRAM_NA_0_19_0:
        assert not (SCHEMAS / nome).exists(), nome


def test_contrato_do_modo_de_dados_saiu():
    for nome in CONTRATOS_QUE_SAIRAM_NA_0_23_0:
        assert not (SCHEMAS / nome).exists(), nome
    assert _tupla(_versao_do_manifesto()) >= (0, 23, 0)


# 0.9.1: o texto como imagem por decisao do DA traz um contrato novo (a declaracao dele na tela)
CONTRATOS_DO_0_9_1 = ('texto-como-imagem-1.json',)


def test_contrato_do_texto_como_imagem_sai_na_0_9_1_ou_depois():
    for nome in CONTRATOS_DO_0_9_1:
        assert (SCHEMAS / nome).is_file(), nome
    assert _tupla(_versao_do_manifesto()) >= (0, 9, 1)


# 0.9.2: os formatos digitados pelo DA na tela, sem folha de spec, trazem um contrato novo
CONTRATOS_DO_0_9_2 = ('formatos-digitados-1.json',)


def test_contrato_dos_formatos_digitados_sai_na_0_9_2_ou_depois():
    for nome in CONTRATOS_DO_0_9_2:
        assert (SCHEMAS / nome).is_file(), nome
    assert _tupla(_versao_do_manifesto()) >= (0, 9, 2)
    texto = CHANGELOG.read_text(encoding='utf-8')
    assert re.search(r'^## 0\.9\.2 \(\d\d/\d\d/\d{4}\): formatos digitados na tela$', texto, flags=re.M)


def test_primeira_entrada_do_changelog_e_a_versao_do_manifesto():
    texto = CHANGELOG.read_text(encoding='utf-8')
    entradas = re.findall(r'^## (\d+\.\d+\.\d+) ', texto, flags=re.M)
    assert entradas, 'o CHANGELOG nao tem entrada de versao'
    assert entradas[0] == _versao_do_manifesto()
    assert len(entradas) == len(set(entradas))


def test_changelog_sem_travessao_nem_meia_risca():
    texto = CHANGELOG.read_text(encoding='utf-8')
    assert '—' not in texto and '–' not in texto


# a versao gravada nos perfis da biblioteca: muda so quando dev/gerar_biblioteca_specs.py gera os perfis de novo
# (e entao a fase specs de todo job fica desatualizada uma vez, de proposito), nunca a cada versao do plugin
MOTOR_VERSAO_DOS_PERFIS = '0.22.0'


def test_bibliotecas_de_specs_nao_sobem_com_o_manifesto():
    """O hash da biblioteca entra na validade da fase specs (job/fases.py). Se o motor_versao seguisse o manifesto,
    toda versao nova do plugin desatualizaria a fase specs de todo job sem nenhuma spec mudar (ate a 0.22.0, 22 dos
    23 commits na biblioteca so trocavam essa linha; o primeiro criou os arquivos)."""
    arquivos = sorted((RAIZ_PLUGIN / 'biblioteca-specs').glob('*.json'))
    assert arquivos
    for arq in arquivos:
        assert json.loads(arq.read_text(encoding='utf-8'))['motor_versao'] == MOTOR_VERSAO_DOS_PERFIS, arq.name
    assert _tupla(MOTOR_VERSAO_DOS_PERFIS) <= _tupla(_versao_do_manifesto())
