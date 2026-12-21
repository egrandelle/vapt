# -*- coding: utf-8 -*-
"""0.23.1: o rastro das falhas engolidas no render e na entrega (vapt.rastro.registrar).

Um teste por alvo. Cada um forca a excecao por monkeypatch e confere tres coisas: o retorno ou o efeito e o de antes,
a linha de rastro sai com o evento, o onde, o tipo e os quadros, e o texto sentinela da mensagem (ou do nome de
arquivo) nunca chega ao arquivo. Os casos que sao fluxo esperado (arquivo que nao existe, ErroDerivacao) nao gravam.
Material sintetico, gerado na hora.
"""
import errno
import hashlib
from datetime import datetime
from pathlib import Path

import pytest

from apoio import leitura as alei
from apoio import entrega as aent
from vapt import __version__, contratos
from vapt.chromium import navegador
from vapt.derivacao import formatos as mod_formatos
from vapt.derivacao import nucleo as nd
from vapt.entrega import codificar, validar
from vapt.entrega import relatorio as mod_relatorio
from vapt.fontes import conferencia
from vapt.job import nucleo
from vapt.render import contrato as mc
from vapt.render import derivado as rd
from vapt.render import execucao
from vapt.specs import digitados, importar
from vapt.vocabulario import origem_do_disparo as vori

SENTINELA = 'TEXTO-DA-PECA-123'
FONTE_DO_CLIENTE = 'entrada/fontes/%s.otf' % SENTINELA


def _estado(pasta, entradas=None):
    """estado.json valido: a pasta passa a ser um job para o rastro."""
    pasta.mkdir(parents=True, exist_ok=True)
    estado = {'esquema': 'estado/1', 'job_id': '0' * 32, 'criado_em': '2026-12-04T10:00:00-03:00',
              'atualizado_em': '2026-12-04T10:00:00-03:00', 'motor_versao': __version__,
              'entradas': entradas or {}, 'fases': {},
              'proxima': {'tipo': 'concluido', 'fase': None, 'o_que_fazer': 'nada'}}
    contratos.gravar(pasta / 'estado.json', estado, 'estado/1')
    return pasta


def _linha(linhas, evento, onde, tipo, arquivo):
    """A unica linha de rastro, com o evento, o onde e o tipo; o primeiro quadro e o do try."""
    assert [x['evento'] for x in linhas] == [evento], linhas
    linha = linhas[0]
    assert (linha['onde'], linha['tipo'], linha['motor']) == (onde, tipo, __version__)
    quadros = linha['quadros']
    assert quadros and all(isinstance(a, str) and isinstance(n, int) and isinstance(f, str) for a, n, f in quadros)
    assert (quadros[0][0], quadros[0][2]) == (arquivo, onde.split(':', 1)[1])
    assert not any(Path(a).is_absolute() for a, _n, _f in quadros)
    return linha


def _sem_sentinela(arquivo):
    arquivo = Path(arquivo)
    assert not arquivo.is_file() or SENTINELA not in arquivo.read_text(encoding='utf-8')


# ------------------------------------------------------------------ entrega/validar.gravar
def test_manifesto_que_nao_grava_deixa_rastro_e_a_entrega_segue(tmp_path, pessoa, monkeypatch):
    _estado(tmp_path)
    original = contratos.gravar

    def gravar(caminho, dados, nome_versao):
        if Path(caminho).name == mod_relatorio.ARQUIVO_MANIFESTO.name:
            raise PermissionError(SENTINELA)
        return original(caminho, dados, nome_versao)
    monkeypatch.setattr(contratos, 'gravar', gravar)
    rel1, anterior1 = aent.entregar(tmp_path, aent.itens_de([aent.limpo(1)]))
    rel2, anterior2 = aent.entregar(tmp_path, aent.itens_de([aent.limpo(2)]))
    raiz = tmp_path / validar.PASTA_ENTREGA
    assert anterior1 is None and anterior2 == raiz / 'anteriores' / rel1['carimbo']
    assert rel2['contagens'] == {'aprovados': 1, 'reprovados': 0}
    assert contratos.ler(raiz / validar.ARQUIVO_RELATORIO, validar.ESQUEMA) == rel2
    assert validar.conferir_pasta(anterior2)['ok'] and validar.conferir_pasta(raiz)['ok']
    assert not (tmp_path / mod_relatorio.ARQUIVO_MANIFESTO).exists()
    assert validar.conferir_entrega(tmp_path)['manifesto'] == 'sem_manifesto'
    linhas = alei.rastro_do_job(tmp_path)
    assert [x['evento'] for x in linhas] == ['manifesto_nao_gravado'] * 2
    _linha(linhas[:1], 'manifesto_nao_gravado', 'vapt.entrega.validar:gravar', 'PermissionError',
           'vapt/entrega/validar.py')
    _sem_sentinela(tmp_path / 'log' / 'eventos.jsonl')


# ------------------------------------------------------------------ entrega/relatorio.manifesto
def _ler_que_falha(monkeypatch, nome_do_arquivo, esquema):
    original = contratos.ler

    def ler(caminho, nome_versao):
        if Path(caminho).name == nome_do_arquivo:
            raise contratos.ErroContrato(esquema, SENTINELA, origem=SENTINELA)
        return original(caminho, nome_versao)
    monkeypatch.setattr(contratos, 'ler', ler)


def _manifesto(pasta):
    return mod_relatorio.manifesto(pasta, '0' * 32, datetime.now().astimezone())


def test_manifesto_com_estado_ilegivel_sai_sem_entradas_e_deixa_rastro(tmp_path, monkeypatch):
    _estado(tmp_path)
    _ler_que_falha(monkeypatch, 'estado.json', 'estado/1')
    man = _manifesto(tmp_path)
    assert man['arquivos'] == []
    _linha(alei.rastro_do_job(tmp_path), 'estado_ilegivel_no_manifesto', 'vapt.entrega.relatorio:manifesto',
           'vapt.contratos.ErroContrato', 'vapt/entrega/relatorio.py')
    _sem_sentinela(tmp_path / 'log' / 'eventos.jsonl')


def test_manifesto_sem_estado_nao_grava_rastro(tmp_path, rastro_sem_job):
    # o arquivo que falta e fluxo esperado (pular_ausente): nem o log do job nem o rastro sem job
    man = _manifesto(tmp_path / 'sem-job')
    assert man['arquivos'] == []
    assert not (tmp_path / 'sem-job' / 'log').exists()
    assert alei.linhas_do_rastro(rastro_sem_job / 'rastro.jsonl') == []


def test_manifesto_com_conferencia_fora_do_contrato_deixa_rastro(tmp_path, monkeypatch):
    sha = hashlib.sha256(b'fonte').hexdigest()
    _estado(tmp_path, {FONTE_DO_CLIENTE: {'sha256': sha, 'bytes': 5, 'congelada_em': '2026-12-04T10:00:00-03:00'}})
    arq_conf = tmp_path / conferencia.ARQUIVO
    arq_conf.parent.mkdir(parents=True)
    arq_conf.write_text('{}', encoding='utf-8')
    _ler_que_falha(monkeypatch, conferencia.ARQUIVO.name, conferencia.ESQUEMA)
    man = _manifesto(tmp_path)
    # a conferencia fica {}: o formato sai da extensao e nenhuma face entra
    assert man['arquivos'] == [{'nome': SENTINELA + '.otf', 'sha256': sha, 'formato': 'otf', 'faces': []}]
    _linha(alei.rastro_do_job(tmp_path), 'conferencia_ilegivel_no_manifesto', 'vapt.entrega.relatorio:manifesto',
           'vapt.contratos.ErroContrato', 'vapt/entrega/relatorio.py')
    _sem_sentinela(tmp_path / 'log' / 'eventos.jsonl')


# ------------------------------------------------------------------ entrega/validar._arquivo_do_master
def test_reencode_do_jpeg_que_falha_reprova_e_deixa_rastro_sem_job(rastro_sem_job, monkeypatch):
    final, ctx = aent.limpo(1, jpeg=True)
    assert final.extensao == 'jpg'
    itens, provado = validar._arquivo_do_master(final, None, ctx)
    assert itens[0]['regra'] is None and provado is not None
    assert alei.linhas_do_rastro(rastro_sem_job / 'rastro.jsonl') == []

    def falha(*_a, **_k):
        raise ValueError(SENTINELA)
    monkeypatch.setattr(codificar, '_jpeg', falha)
    itens, provado = validar._arquivo_do_master(final, None, ctx)
    assert [i['regra'] for i in itens] == ['bytes_diferentes_do_reencode'] and provado is None
    assert itens[0]['situacao'] == 'reprova'
    _linha(alei.linhas_do_rastro(rastro_sem_job / 'rastro.jsonl'), 'reencode_do_jpeg_falhou',
           'vapt.entrega.validar:_arquivo_do_master', 'ValueError', 'vapt/entrega/validar.py')
    _sem_sentinela(rastro_sem_job / 'rastro.jsonl')


# ------------------------------------------------------------------ render/contrato.montar
def _montar_ate_as_confirmacoes(pasta, monkeypatch, confirmacoes):
    """montar() ate a estrutura do documento: o laudo e as fases ficam simulados, e a estrutura falta, entao o
    contrato volta None com os bloqueios. confirmacoes: o que importar.ler_confirmacoes faz."""
    _estado(pasta)
    laudo = pasta / 'laudo' / 'laudo.json'
    laudo.parent.mkdir(parents=True)
    laudo.write_text('{}', encoding='utf-8')
    original = contratos.ler

    def ler(caminho, nome_versao):
        if nome_versao == 'laudo/1':
            return {'origem': {'sha256': None}, 'documento': {'modo': 'RGB', 'bits': 8}, 'recusas': []}
        return original(caminho, nome_versao)
    monkeypatch.setattr(contratos, 'ler', ler)
    monkeypatch.setattr(nucleo, 'conferir_entradas', lambda *_a: [])
    monkeypatch.setattr(nucleo, 'avaliar', lambda *_a: ({}, {}))
    monkeypatch.setattr(digitados, 'ler', lambda *_a: None)
    monkeypatch.setattr(mc, 'estrutura_do_documento', lambda *_a: (None, None))
    monkeypatch.setattr(importar, 'ler_confirmacoes', confirmacoes)
    contrato, bloqueios, confirmar = mc.montar(pasta)
    assert contrato is None and confirmar == []
    return [b['codigo'] for b in bloqueios]


def test_montar_com_confirmacoes_ilegiveis_segue_sem_acoes_e_deixa_rastro(tmp_path, monkeypatch):
    # controle: a acao do modo de teste bloqueia, e e isso que acoes_spec = [] deixa de fora
    assert _montar_ate_as_confirmacoes(tmp_path / 'controle', monkeypatch,
                                       lambda _p: {'acoes': [{'por': vori.ORIGEM_FIXTURE}]}) == \
        ['spec_confirmada_no_modo_de_teste', 'sem_estrutura']

    def falha(_p):
        raise ValueError(SENTINELA)
    pasta = tmp_path / 'job'
    assert _montar_ate_as_confirmacoes(pasta, monkeypatch, falha) == ['sem_estrutura']
    _linha(alei.rastro_do_job(pasta), 'confirmacoes_de_spec_ilegiveis', 'vapt.render.contrato:montar',
           'ValueError', 'vapt/render/contrato.py')
    _sem_sentinela(pasta / 'log' / 'eventos.jsonl')
    assert alei.rastro_do_job(tmp_path / 'controle') == []


def test_montar_com_confirmacoes_que_faltam_nao_grava_rastro(tmp_path, monkeypatch):
    pasta = tmp_path / 'job'
    original = contratos.ler

    def ausente(_p):
        # o ErroContrato de contratos.ler para o arquivo que nao existe (o FileNotFoundError fica no __context__)
        return original(pasta / 'specs' / 'nao-existe.json', importar.ESQUEMA_CONFIRMACOES)
    assert _montar_ate_as_confirmacoes(pasta, monkeypatch, ausente) == ['sem_estrutura']
    assert alei.rastro_do_job(pasta) == []


# ------------------------------------------------------------------ render/derivado._derivacao_confere
@pytest.mark.parametrize('erro, tipo', [
    (mod_formatos.ErroFormatos(SENTINELA), 'vapt.derivacao.formatos.ErroFormatos'),
    (contratos.ErroContrato('derivacao/1', SENTINELA, origem=SENTINELA), 'vapt.contratos.ErroContrato'),
], ids=['ErroFormatos', 'ErroContrato'])
def test_derivacao_que_nao_refaz_da_false_e_deixa_rastro(tmp_path, monkeypatch, erro, tipo):
    _estado(tmp_path)

    def preparar(*_a, **_k):
        raise erro
    monkeypatch.setattr(nd, 'preparar', preparar)
    assert rd._derivacao_confere(tmp_path, 'kv-a', {}) is False
    _linha(alei.rastro_do_job(tmp_path), 'derivacao_nao_refeita', 'vapt.render.derivado:_derivacao_confere',
           tipo, 'vapt/render/derivado.py')
    _sem_sentinela(tmp_path / 'log' / 'eventos.jsonl')


def test_derivacao_com_erro_de_derivacao_da_false_sem_rastro(tmp_path, monkeypatch):
    # ErroDerivacao e estado normal (como fases_desatualizadas): o except dela continua so com return False
    _estado(tmp_path)

    def preparar(*_a, **_k):
        raise nd.ErroDerivacao(SENTINELA, 'briefing_nao_confirmado')
    monkeypatch.setattr(nd, 'preparar', preparar)
    assert rd._derivacao_confere(tmp_path, 'kv-a', {}) is False
    assert alei.rastro_do_job(tmp_path) == []
    assert not (tmp_path / 'log').exists()


# ------------------------------------------------------------------ render/execucao.varrer_pdfs_no_job
def _job_para_varrer(pasta):
    _estado(pasta)
    # o log ja existe: a linha nova vai para um arquivo que a varredura ja conta, e a contagem nao depende da ordem
    (pasta / 'log').mkdir()
    (pasta / 'log' / 'eventos.jsonl').write_text('', encoding='utf-8')
    (pasta / 'saida').mkdir()
    (pasta / 'saida' / 'um.pdf').write_bytes(navegador.ASSINATURA_PDF + b'1.7')
    (pasta / 'saida' / (SENTINELA + '.bin')).write_bytes(navegador.ASSINATURA_PDF + b'1.7')
    (pasta / 'entrada').mkdir()
    (pasta / 'entrada' / 'kv.psd').write_bytes(navegador.ASSINATURA_PDF)
    return pasta


def _read_bytes_que_falha(monkeypatch, cls_erro, numero):
    original = Path.read_bytes

    def read_bytes(self):
        if self.name == SENTINELA + '.bin':
            raise cls_erro(numero, SENTINELA, str(self))
        return original(self)
    monkeypatch.setattr(Path, 'read_bytes', read_bytes)


def test_varredura_com_arquivo_que_nao_abre_conta_e_deixa_rastro(tmp_path, monkeypatch):
    pasta = _job_para_varrer(tmp_path / 'job')
    assert execucao.varrer_pdfs_no_job(pasta) == (2, 4)
    _read_bytes_que_falha(monkeypatch, PermissionError, errno.EACCES)
    assert execucao.varrer_pdfs_no_job(pasta) == (1, 4)
    _linha(alei.rastro_do_job(pasta), 'arquivo_do_job_nao_varrido', 'vapt.render.execucao:varrer_pdfs_no_job',
           'PermissionError', 'vapt/render/execucao.py')
    _sem_sentinela(pasta / 'log' / 'eventos.jsonl')


def test_varredura_com_arquivo_que_sumiu_nao_grava_rastro(tmp_path, monkeypatch):
    pasta = _job_para_varrer(tmp_path / 'job')
    _read_bytes_que_falha(monkeypatch, FileNotFoundError, errno.ENOENT)
    assert execucao.varrer_pdfs_no_job(pasta) == (1, 4)
    assert (pasta / 'log' / 'eventos.jsonl').read_text(encoding='utf-8') == ''
