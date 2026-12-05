# -*- coding: utf-8 -*-
"""O rastro das falhas engolidas em sugestao, specs e fontes (0.23.1).

Cada teste forca a excecao dentro do try de um alvo e confere tres coisas: o retorno e o de antes, a linha de rastro
sai com o evento, o onde e o tipo, e o texto sentinela da mensagem nao chega ao log. Com estado.json na pasta, a linha
vai ao log do job; sem job, ao rastro.jsonl da pasta do fixture rastro_sem_job. Os casos de arquivo ausente
(pular_ausente) nao gravam linha nenhuma.
"""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import vapt
from conftest import linhas_do_rastro, rastro_do_job
from test_sugestao_apoio import camada, laudo
from vapt import contratos, rastro
from vapt.plataforma import Plataforma, ResultadoFilho
from vapt.resultado import Codigo, Resultado

SENTINELA = 'TEXTO-DA-PECA-123'


# ------------------------------------------------------------------ apoio
def _pasta_job(tmp_path, estado=None):
    """Uma pasta com estado.json: o destino do rastro e o log do job. O estado so precisa existir."""
    job = tmp_path / 'job'
    job.mkdir(parents=True, exist_ok=True)
    (job / 'estado.json').write_text(json.dumps(estado if estado is not None else {}), encoding='utf-8')
    return job


def _estado_valido():
    return {'esquema': 'estado/1', 'job_id': '0' * 32, 'criado_em': '2026-10-29T10:00:00-03:00',
            'atualizado_em': '2026-10-29T10:00:00-03:00', 'motor_versao': '0.1.0', 'entradas': {}, 'fases': {},
            'proxima': {'tipo': 'concluido', 'fase': None, 'o_que_fazer': 'nada'}}


def _job_com_laudo(tmp_path):
    """Job falso com estado/1 e laudo/1 validos, no padrao de test_sugestao_pacote."""
    la = laudo([camada(1, 'Fundo Ficticio'), camada(2, 'Titulo Ficticio', tipo='texto', texto='Oferta')])
    job = tmp_path / 'job'
    estado = _estado_valido()
    estado['entradas'] = {'entrada/kv.psd': {'sha256': la['origem']['sha256'], 'bytes': 1234,
                                             'congelada_em': '2026-10-29T10:00:00-03:00'}}
    contratos.gravar(job / 'estado.json', estado, 'estado/1')
    contratos.gravar(job / 'laudo' / 'laudo.json', la, 'laudo/1')
    return job, la


def _texto(arquivo):
    arquivo = Path(arquivo)
    return arquivo.read_text(encoding='utf-8') if arquivo.is_file() else ''


def _linha(linhas, evento, onde, tipo, pacote):
    """A linha unica do evento, com o formato do rastro. pacote: o prefixo dos quadros do motor ('vapt/sugestao/')."""
    achadas = [x for x in linhas if x.get('evento') == evento]
    assert len(achadas) == 1, [x.get('evento') for x in linhas]
    linha = achadas[0]
    assert linha['onde'] == onde
    assert linha['tipo'] == tipo
    assert linha['motor'] == vapt.__version__
    chaves = [k for k in linha if k != 'causa']
    assert chaves == ['quando', 'evento', 'onde', 'tipo', 'quadros', 'motor']
    quadros = linha['quadros']
    assert isinstance(quadros, list) and quadros
    for q in quadros:
        assert isinstance(q, list) and len(q) == 3
        assert isinstance(q[0], str) and isinstance(q[1], int) and isinstance(q[2], str)
        assert not Path(q[0]).is_absolute()
    assert any(q[0].startswith(pacote) for q in quadros)
    return linha


def _limpo(arquivo, linhas, *caminhos):
    """O sentinela fora do arquivo inteiro; nenhum caminho absoluto nas linhas de rastro."""
    assert SENTINELA not in _texto(arquivo)
    bruto = '\n'.join(json.dumps(x, ensure_ascii=False) for x in linhas)
    for c in caminhos:
        assert str(c) not in bruto and json.dumps(str(c))[1:-1] not in bruto


def _no_job(job, evento, onde, tipo, pacote):
    linhas = rastro_do_job(job)
    linha = _linha(linhas, evento, onde, tipo, pacote)
    _limpo(job / 'log' / 'eventos.jsonl', linhas, job)
    return linha


def _sem_job(pasta_rastro, evento, onde, tipo, pacote, *caminhos):
    arq = pasta_rastro / rastro.ARQUIVO_SEM_JOB
    linhas = linhas_do_rastro(arq)
    linha = _linha(linhas, evento, onde, tipo, pacote)
    _limpo(arq, linhas, *caminhos)
    return linha


def _quebra(erro):
    def falso(*_a, **_k):
        raise erro
    return falso


class _Isolador(Plataforma):
    """Plataforma falsa: o filho 'grava' o leitura.json dado na pasta de saida e termina ok."""
    nome = 'falsa'

    def __init__(self, conteudo):
        self.conteudo = conteudo

    def executar_isolado(self, comando, orcamento_bytes, tempo_s, pasta_trabalho, *, ambiente=None, entrada=b''):
        if self.conteudo is not None:
            saida = Path(comando[comando.index('-m') + 3])
            (saida / 'leitura.json').write_text(self.conteudo, encoding='utf-8')
        return ResultadoFilho(situacao='ok', codigo=0, pico_bytes=None, stdout_bytes=b'', stderr_resumo='')


# ------------------------------------------------------------------ sugestao/acerto.py
def test_acerto_ao_salvar_com_medida_que_lanca(tmp_path, monkeypatch, capsys):
    from vapt.sugestao import acerto
    job, _la = _job_com_laudo(tmp_path)
    monkeypatch.setattr(acerto, 'referencia_do_briefing', lambda *_a, **_k: {})
    monkeypatch.setattr(acerto, 'quadro_do_briefing', lambda *_a, **_k: None)
    monkeypatch.setattr(acerto, 'medir', _quebra(RuntimeError(SENTINELA)))
    assert acerto.ao_salvar(job, {}) is None
    _no_job(job, 'medida_da_sugestao_falhou', 'vapt.sugestao.acerto:ao_salvar', 'RuntimeError', 'vapt/sugestao/')
    assert capsys.readouterr() == ('', '')


def test_acerto_ao_salvar_sem_laudo_nao_deixa_rastro(tmp_path):
    from vapt.sugestao import acerto
    job = _pasta_job(tmp_path)
    assert acerto.ao_salvar(job, {}) is None
    assert rastro_do_job(job) == []


# ------------------------------------------------------------------ sugestao/envelope.py
def test_miniaturas_do_indice_com_json_ruim(tmp_path):
    from vapt.sugestao import envelope
    from vapt.sugestao import miniaturas as mod_miniaturas
    job = _pasta_job(tmp_path)
    arq = job / mod_miniaturas.ARQUIVO_INDICE
    arq.parent.mkdir(parents=True)
    arq.write_text('{ruim ' + SENTINELA, encoding='utf-8')
    assert envelope.miniaturas_do_indice(job) == []
    _no_job(job, 'indice_das_miniaturas_ilegivel', 'vapt.sugestao.envelope:miniaturas_do_indice',
            'json.decoder.JSONDecodeError', 'vapt/sugestao/')


def test_envelope_montar_com_validacao_que_lanca_da_o_envelope_seguro(tmp_path, monkeypatch, capsys):
    from vapt.sugestao import envelope
    job = _pasta_job(tmp_path)
    resultado = Resultado(comando='sugestao pacote', pasta_job=job,
                          conteudo={'camadas': [{'layer_id': 1, 'nome': SENTINELA, 'tipo': 'pixel', 'textos': []}]})
    original = contratos.validar

    def validar(dados, nome_versao, origem=None):
        if nome_versao == envelope.CONTRATO:
            raise RuntimeError(SENTINELA)
        return original(dados, nome_versao, origem=origem)
    monkeypatch.setattr(contratos, 'validar', validar)
    env = envelope.montar(resultado)
    assert env == envelope.envelope_seguro(resultado)
    assert 'conteudo' not in env
    _no_job(job, 'envelope_quebrou', 'vapt.sugestao.envelope:montar', 'RuntimeError', 'vapt/sugestao/')
    assert capsys.readouterr() == ('', '')


def test_avisos_de_segredo_com_detector_que_lanca(tmp_path):
    from vapt.sugestao import envelope

    class Detector:
        def achado_em(self, *_a, **_k):
            raise RuntimeError(SENTINELA)
    job = _pasta_job(tmp_path)
    resultado = Resultado(comando='ler', pasta_job=job, o_que_fazer='Siga o job.')
    assert envelope.avisos_de_segredo(resultado, detector=Detector()) == []
    _no_job(job, 'aviso_de_segredo_quebrou', 'vapt.sugestao.envelope:avisos_de_segredo', 'RuntimeError',
            'vapt/sugestao/')


# ------------------------------------------------------------------ sugestao/importar.py
def test_ler_sugestoes_com_leitura_negada(tmp_path, monkeypatch):
    from vapt.sugestao import importar
    job = _pasta_job(tmp_path)
    arq = job / importar.ARQUIVO_SUGESTOES
    arq.parent.mkdir(parents=True)
    arq.write_text('{}', encoding='utf-8')
    original = Path.read_bytes

    def read_bytes(self):
        if self.name == arq.name:
            raise PermissionError(SENTINELA)
        return original(self)
    monkeypatch.setattr(Path, 'read_bytes', read_bytes)
    assert importar._ler_sugestoes(job) == (None, 'sem_sugestoes')  # noqa: SLF001
    _no_job(job, 'sugestoes_nao_lidas_do_disco', 'vapt.sugestao.importar:_ler_sugestoes', 'PermissionError',
            'vapt/sugestao/')


def test_ler_sugestoes_sem_arquivo_nao_deixa_rastro(tmp_path):
    from vapt.sugestao import importar
    job = _pasta_job(tmp_path)
    assert importar._ler_sugestoes(job) == (None, 'sem_sugestoes')  # noqa: SLF001
    assert rastro_do_job(job) == []


def test_ler_sugestoes_apagado_antes_da_leitura_nao_deixa_rastro(tmp_path, monkeypatch):
    """O arquivo some entre a conferencia e a leitura: o FileNotFoundError chega ao except e pular_ausente o cala."""
    from vapt.sugestao import importar
    job = _pasta_job(tmp_path)
    arq = job / importar.ARQUIVO_SUGESTOES
    arq.parent.mkdir(parents=True)
    arq.write_text('{}', encoding='utf-8')
    original = Path.read_bytes

    def read_bytes(self):
        if self.name == arq.name:
            raise FileNotFoundError(SENTINELA)
        return original(self)
    monkeypatch.setattr(Path, 'read_bytes', read_bytes)
    assert importar._ler_sugestoes(job) == (None, 'sem_sugestoes')  # noqa: SLF001
    assert rastro_do_job(job) == []


def test_conferir_pacote_com_sha_certo_e_json_ruim(tmp_path):
    from vapt.sugestao import importar, pacote
    job = _pasta_job(tmp_path)
    bruto = ('{ruim ' + SENTINELA).encode('utf-8')
    arq = job / pacote.ARQUIVO_PACOTE
    arq.parent.mkdir(parents=True)
    arq.write_bytes(bruto)
    (job / 'laudo').mkdir()
    (job / 'laudo' / 'laudo.json').write_text('{}', encoding='utf-8')
    citado = hashlib.sha256(bruto).hexdigest()
    assert importar._conferir_pacote(job, {}, citado) == (None, 'pacote_velho')  # noqa: SLF001
    _no_job(job, 'pacote_citado_ilegivel', 'vapt.sugestao.importar:_conferir_pacote',
            'json.decoder.JSONDecodeError', 'vapt/sugestao/')


# ------------------------------------------------------------------ sugestao/pacote.py
def test_gravar_pacote_com_copia_das_miniaturas_que_falha(tmp_path, monkeypatch):
    from vapt.sugestao import miniaturas as mod_miniaturas
    from vapt.sugestao import pacote
    job, _la = _job_com_laudo(tmp_path)
    monkeypatch.setattr(mod_miniaturas, 'gravar_miniaturas', _quebra(mod_miniaturas.ErroMiniatura(SENTINELA)))
    destino, n = pacote.gravar_pacote(job)
    assert destino == job / pacote.ARQUIVO_PACOTE and n == 0
    assert contratos.ler(destino, pacote.CONTRATO)['miniaturas'] == []
    _no_job(job, 'miniaturas_nao_copiadas', 'vapt.sugestao.pacote:gravar_pacote',
            'vapt.sugestao.miniaturas.ErroMiniatura', 'vapt/sugestao/')


def test_curar_specs_com_conta_que_lanca(tmp_path, monkeypatch):
    from vapt.sugestao import pacote
    job = _pasta_job(tmp_path)
    monkeypatch.setattr(pacote, '_specs_so_pelo_mapeamento', _quebra(RuntimeError(SENTINELA)))
    assert pacote.curar_specs(job) is False
    _no_job(job, 'cura_das_specs_falhou', 'vapt.sugestao.pacote:curar_specs', 'RuntimeError', 'vapt/sugestao/')


def test_conferir_pacotes_com_refazer_e_fechar_que_lancam(tmp_path, monkeypatch):
    from vapt.sugestao import pacote
    job, _la = _job_com_laudo(tmp_path)
    monkeypatch.setattr(pacote, '_precisa_refazer', lambda *_a, **_k: 'conteudo')
    monkeypatch.setattr(pacote, 'refazer_pacotes', _quebra(RuntimeError(SENTINELA)))
    monkeypatch.setattr(pacote, 'fechar', _quebra(OSError(SENTINELA)))
    assert pacote.conferir_pacotes(job) is True
    _no_job(job, 'pacotes_nao_refeitos', 'vapt.sugestao.pacote:conferir_pacotes', 'RuntimeError', 'vapt/sugestao/')
    fechar = _no_job(job, 'pacotes_nao_fechados', 'vapt.sugestao.pacote:conferir_pacotes', 'OSError',
                     'vapt/sugestao/')
    # a falha do fechar nasce dentro do except da primeira: a causa e o tipo da primeira
    assert fechar['causa'] == 'RuntimeError'


# ------------------------------------------------------------------ sugestao/segredos.py
def test_gravar_bloqueios_com_arquivo_anterior_fora_do_contrato(tmp_path):
    from vapt.sugestao import segredos
    job = _pasta_job(tmp_path)
    arq = job / segredos.ARQUIVO_BLOQUEIOS
    arq.parent.mkdir(parents=True)
    arq.write_text(json.dumps({'esquema': segredos.CONTRATO_BLOQUEIOS, 'nome': SENTINELA}), encoding='utf-8')
    achado = segredos.Achado(origem='camada', layer_id=1, campos={'nome'}, padroes={'padrao ficticio'})
    assert segredos.gravar_bloqueios(job, [achado], comando='ler') == arq
    gravado = contratos.ler(arq, segredos.CONTRATO_BLOQUEIOS)
    assert gravado['total'] == 1 and gravado['bloqueios'][0]['layer_id'] == 1
    _no_job(job, 'bloqueios_anteriores_ilegiveis', 'vapt.sugestao.segredos:gravar_bloqueios',
            'vapt.contratos.ErroContrato', 'vapt/sugestao/')


# ------------------------------------------------------------------ sugestao/__init__.py
def test_sugestao_pacote_com_refazer_que_lanca_da_erro_interno(tmp_path, monkeypatch, capsys):
    from vapt import sugestao
    from vapt.sugestao import pacote
    job, _la = _job_com_laudo(tmp_path)
    monkeypatch.setattr(pacote, 'refazer_pacotes', _quebra(RuntimeError(SENTINELA)))
    r = sugestao._pacote(SimpleNamespace(job=str(job)))  # noqa: SLF001
    assert r.codigo == int(Codigo.ERRO_INTERNO) and r.situacao == 'erro'
    assert r.comando == sugestao.COMANDO_PACOTE
    assert r.o_que_fazer.startswith('Os pacotes do job não puderam ser refeitos e foram apagados.')
    assert r.linhas_humanas == ['Os pacotes não puderam ser refeitos.']
    _no_job(job, 'pacotes_nao_refeitos', 'vapt.sugestao:_pacote', 'RuntimeError', 'vapt/sugestao/')
    assert capsys.readouterr() == ('', '')


def test_referencia_do_acerto_com_briefing_fora_do_contrato(tmp_path):
    from vapt import sugestao
    from vapt.briefing import modelo as mb
    job, la = _job_com_laudo(tmp_path)
    arq = job / mb.ARQUIVO
    arq.parent.mkdir(parents=True)
    arq.write_text(json.dumps({'esquema': mb.ESQUEMA, 'nome': SENTINELA}), encoding='utf-8')
    with pytest.raises(sugestao._SemReferencia):  # noqa: SLF001
        sugestao._referencia_do_acerto(job, la, SimpleNamespace(gabarito=None, corpus=None))  # noqa: SLF001
    _no_job(job, 'briefing_fora_do_contrato_no_acerto', 'vapt.sugestao:_referencia_do_acerto',
            'vapt.contratos.ErroContrato', 'vapt/sugestao/')


# ------------------------------------------------------------------ specs
def test_pendencias_gravadas_com_rascunho_ilegivel(tmp_path):
    from vapt.specs import confirmar
    job = _pasta_job(tmp_path)
    arq = job / 'specs' / 'rascunho.json'
    arq.parent.mkdir(parents=True)
    arq.write_text('{ruim ' + SENTINELA, encoding='utf-8')
    assert confirmar.pendencias_gravadas(job) == []
    _no_job(job, 'rascunho_de_spec_ilegivel', 'vapt.specs.confirmar:pendencias_gravadas',
            'vapt.contratos.ErroContrato', 'vapt/specs/')


def test_job_id_dos_digitados_com_estado_fora_do_contrato(tmp_path):
    from vapt.specs import digitados
    job = _pasta_job(tmp_path, {'job_id': SENTINELA})
    assert digitados._job_id(job) is None  # noqa: SLF001
    _no_job(job, 'estado_ilegivel_nos_digitados', 'vapt.specs.digitados:_job_id', 'vapt.contratos.ErroContrato',
            'vapt/specs/')


def test_job_id_dos_digitados_sem_estado_nao_deixa_rastro(tmp_path, rastro_sem_job):
    from vapt.specs import digitados
    assert digitados._job_id(tmp_path / 'sem-job') is None  # noqa: SLF001
    assert linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB) == []


def test_rascunho_gravado_dos_digitados_fora_do_contrato(tmp_path):
    from vapt.specs import digitados, importar
    job = _pasta_job(tmp_path)
    arq = job / importar.ARQUIVO_RASCUNHO
    arq.parent.mkdir(parents=True)
    arq.write_text(json.dumps({'esquema': importar.ESQUEMA, 'nome': SENTINELA}), encoding='utf-8')
    assert digitados.rascunho_gravado(job) is None
    _no_job(job, 'rascunho_de_spec_ilegivel', 'vapt.specs.digitados:rascunho_gravado',
            'vapt.contratos.ErroContrato', 'vapt/specs/')


def test_importar_montar_com_rascunho_anterior_fora_do_contrato(tmp_path, kv_psd):
    from vapt.job import nucleo
    from vapt.specs import importar
    job = tmp_path / 'job'
    nucleo.criar(job, kv_psd)
    agora, job_id = '2026-12-04T10:00:00-03:00', '0' * 32
    antes = importar.montar(job, agora=agora, job_id=job_id)
    arq = job / importar.ARQUIVO_RASCUNHO
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps({'esquema': importar.ESQUEMA, 'nome': SENTINELA}), encoding='utf-8')
    assert importar.montar(job, agora=agora, job_id=job_id) == antes
    _no_job(job, 'rascunho_anterior_fora_do_contrato', 'vapt.specs.importar:montar', 'vapt.contratos.ErroContrato',
            'vapt/specs/')


def test_formato_da_folha_com_abertura_negada(tmp_path, monkeypatch, rastro_sem_job):
    from vapt.specs import leitura
    folha = tmp_path / 'folha.pdf'
    folha.write_bytes(b'%PDF-1.4 ' + SENTINELA.encode('utf-8'))

    def abrir(*_a, **_k):
        raise PermissionError(SENTINELA)
    monkeypatch.setattr(leitura, 'open', abrir, raising=False)
    assert leitura.formato_da_folha(folha) is None
    _sem_job(rastro_sem_job, 'folha_nao_abriu', 'vapt.specs.leitura:formato_da_folha', 'PermissionError',
             'vapt/specs/', folha)


def test_formato_da_folha_que_nao_existe_nao_deixa_rastro(tmp_path, rastro_sem_job):
    from vapt.specs import leitura
    assert leitura.formato_da_folha(tmp_path / 'nao-existe.pdf') is None
    assert linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB) == []


def test_leitura_da_folha_fora_do_contrato(tmp_path, rastro_sem_job):
    from vapt.specs import leitura
    folha = tmp_path / 'folha.pdf'
    folha.write_bytes(b'%PDF-1.4 folha sintetica')
    sem_leitura = leitura.ler(folha, tmp_path / 'a' / 's', tmp_path / 'a' / 't', plat=_Isolador(None),
                              reaproveitar=False)
    assert linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB) == []
    ruim = json.dumps({'esquema': leitura.ESQUEMA, 'nome': SENTINELA})
    r = leitura.ler(folha, tmp_path / 'b' / 's', tmp_path / 'b' / 't', plat=_Isolador(ruim), reaproveitar=False)
    assert r == sem_leitura and r['recusa']['tipo'] == 'bug'
    _sem_job(rastro_sem_job, 'leitura_da_folha_fora_do_contrato', 'vapt.specs.leitura:ler',
             'vapt.contratos.ErroContrato', 'vapt/specs/', folha, tmp_path)


# ------------------------------------------------------------------ fontes/como_imagem.py
def test_como_imagem_ler_com_declaracao_ilegivel(tmp_path):
    from vapt.fontes import como_imagem
    job = _pasta_job(tmp_path)
    arq = job / como_imagem.ARQUIVO
    arq.parent.mkdir(parents=True)
    arq.write_text('{ruim ' + SENTINELA, encoding='utf-8')
    assert como_imagem.ler(job) is None
    _no_job(job, 'declaracao_ilegivel', 'vapt.fontes.como_imagem:ler', 'vapt.contratos.ErroContrato', 'vapt/fontes/')


def test_como_imagem_kv_sha_com_estado_fora_do_contrato(tmp_path):
    from vapt.fontes import como_imagem
    job = _pasta_job(tmp_path, {'job_id': SENTINELA})
    assert como_imagem._kv_sha(job) is None  # noqa: SLF001
    _no_job(job, 'estado_ilegivel', 'vapt.fontes.como_imagem:_kv_sha', 'vapt.contratos.ErroContrato',
            'vapt/fontes/')


def test_como_imagem_kv_sha_sem_estado_nao_deixa_rastro(tmp_path, rastro_sem_job):
    from vapt.fontes import como_imagem
    assert como_imagem._kv_sha(tmp_path / 'sem-job') is None  # noqa: SLF001
    assert linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB) == []


def test_como_imagem_conferencia_ilegivel(tmp_path):
    from vapt.fontes import como_imagem, conferencia
    job = _pasta_job(tmp_path)
    arq = job / conferencia.ARQUIVO
    arq.parent.mkdir(parents=True)
    arq.write_text(json.dumps({'esquema': conferencia.ESQUEMA, 'nome': SENTINELA}), encoding='utf-8')
    assert como_imagem._conferencia(job) is None  # noqa: SLF001
    _no_job(job, 'conferencia_ilegivel', 'vapt.fontes.como_imagem:_conferencia', 'vapt.contratos.ErroContrato',
            'vapt/fontes/')


def test_como_imagem_pixels_com_estrutura_ilegivel(tmp_path):
    from vapt.fontes import como_imagem
    job = _pasta_job(tmp_path)
    sha = 'ab' * 32
    est = job / 'laudo' / 'bruto' / sha / 'estrutura.json'
    est.parent.mkdir(parents=True)
    est.write_text('{ruim ' + SENTINELA, encoding='utf-8')
    assert como_imagem._pixels_por_camada(job, {'origem': {'sha256': sha}}) == {}  # noqa: SLF001
    _no_job(job, 'estrutura_ilegivel', 'vapt.fontes.como_imagem:_pixels_por_camada',
            'json.decoder.JSONDecodeError', 'vapt/fontes/')


def test_como_imagem_declaraveis_com_laudo_fora_do_contrato(tmp_path, monkeypatch):
    from vapt import arquivos
    from vapt.fontes import como_imagem
    job = _pasta_job(tmp_path)
    arq = job / 'laudo' / 'laudo.json'
    arq.parent.mkdir(parents=True)
    arq.write_text(json.dumps({'esquema': 'laudo/1', 'nome': SENTINELA}), encoding='utf-8')
    sha = arquivos.sha256_arquivo(arq)
    monkeypatch.setattr(como_imagem, '_conferencia', lambda _p: {'laudo_sha256': sha, 'camadas': []})
    assert como_imagem.declaraveis(job) == []
    _no_job(job, 'laudo_ilegivel', 'vapt.fontes.como_imagem:declaraveis', 'vapt.contratos.ErroContrato',
            'vapt/fontes/')


def test_como_imagem_declaraveis_sem_laudo_nao_deixa_rastro(tmp_path, monkeypatch):
    from vapt.fontes import como_imagem
    job = _pasta_job(tmp_path)
    # sem laudo, o sha do laudo e None e a conferencia falsa tambem: a leitura chega ao arquivo que falta
    monkeypatch.setattr(como_imagem, '_conferencia', lambda _p: {'laudo_sha256': None, 'camadas': []})
    assert como_imagem.declaraveis(job) == []
    assert rastro_do_job(job) == []


def test_como_imagem_reaplicar_com_ds_que_lanca(tmp_path, monkeypatch):
    import vapt.ds as mod_ds
    from vapt.fontes import como_imagem
    job = _pasta_job(tmp_path)
    novo = {'conferencia': 'sintetica'}
    monkeypatch.setattr(como_imagem, '_conferencia', lambda _p: {'laudo_sha256': None})
    monkeypatch.setattr(como_imagem, 'vigente', lambda _p: None)
    monkeypatch.setattr(como_imagem, 'aplicar', lambda _c, _d: novo)
    monkeypatch.setattr(contratos, 'gravar', lambda *_a, **_k: None)
    monkeypatch.setattr(mod_ds, 'executar_montar', _quebra(RuntimeError(SENTINELA)))
    assert como_imagem.reaplicar(job, {'ds': True}) is novo
    _no_job(job, 'ds_nao_renovado', 'vapt.fontes.como_imagem:reaplicar', 'RuntimeError', 'vapt/fontes/')


# ------------------------------------------------------------------ fontes/leitura.py
def test_leitura_da_fonte_fora_do_contrato(tmp_path, rastro_sem_job):
    from vapt.fontes import leitura
    fonte = tmp_path / 'fonte.otf'
    fonte.write_bytes(b'OTTO fonte sintetica')
    sem_leitura = leitura.ler(fonte, tmp_path / 'a' / 's', tmp_path / 'a' / 't', plat=_Isolador(None))
    assert linhas_do_rastro(rastro_sem_job / rastro.ARQUIVO_SEM_JOB) == []
    ruim = json.dumps({'esquema': leitura.ESQUEMA, 'nome': SENTINELA})
    r = leitura.ler(fonte, tmp_path / 'b' / 's', tmp_path / 'b' / 't', plat=_Isolador(ruim))
    assert r == sem_leitura and r['recusa']['tipo'] == 'bug'
    _sem_job(rastro_sem_job, 'leitura_da_fonte_fora_do_contrato', 'vapt.fontes.leitura:ler',
             'vapt.contratos.ErroContrato', 'vapt/fontes/', fonte, tmp_path)
