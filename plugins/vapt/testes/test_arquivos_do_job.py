# -*- coding: utf-8 -*-
"""O dono dos arquivos do job (0.24.0, C7): vapt.caminhos_do_job, vapt.arquivos_do_job e vapt.fontes.faces_do_disco.

Os testes comparam o dono com copias do codigo de antes (HEAD 686cba5, Vapt 0.23.1): as cadeias das fases, o
registrar_evento do nucleo, as cinco buscas do KV e o laco das faces da medida das quebras. As copias ficam aqui de
proposito e nao devem acompanhar o codigo novo.
"""
import ast
import copy
import json
import subprocess
import sys
from pathlib import Path
import threading

import pytest

from apoio import fontes as ap
from apoio.job import PASTA_MOTOR, PASTA_PACOTE
from apoio import job as ajob
from vapt import arquivos
from vapt import arquivos_do_job, caminhos_do_job, contratos, rastro
from vapt.fontes import casamento, faces_do_disco
from vapt.job import fases, nucleo

HORA_FIXA = '2026-12-05T10:00:00-03:00'


# ------------------------------------------------------------------ copias do codigo de antes (0.23.1)
# job/fases.py: (id, entradas, saidas, refeitas, nomes das externas) de cada fase da ESTEIRA. O texto e chave do hash
# gravado no estado.json.
CADEIAS_DAS_FASES = [
    ('ler', ('entrada/kv.*', 'entrada/campanha'), ('laudo/laudo.json',), ('sugestoes/pacote-modelo.json',), ()),
    ('fontes', ('entrada/fontes', 'briefing/texto-como-imagem.json'), ('fontes/conferencia.json',), (), ()),
    ('laudo-fontes', (), ('laudo/laudo-fontes.json',), (), ()),
    ('ds', ('laudo/laudo.json', 'laudo/bruto/*/estrutura.json', 'fontes/conferencia.json', 'parametros/cor.json'),
     ('ds/design-system.json', 'ds/limites.json'), (), ('externa:preparo-silhueta',)),
    ('specs', ('entrada/specs', 'specs/confirmacoes.json', 'sugestoes/mapeamento-specs.json',
               'briefing/formatos-digitados.json'),
     ('specs/rascunho.json', 'specs/formatos-do-job.json'), ('sugestoes/pacote-specs.json',),
     ('externa:biblioteca-specs', 'externa:limites-specs')),
]


def agora():
    from datetime import datetime
    return datetime.now().astimezone().isoformat(timespec='seconds')


def registrar_evento_antigo(pasta, evento, **campos):
    """job/nucleo.registrar_evento da 0.23.1."""
    linha = {'quando': agora(), 'evento': evento}
    linha.update({k: v for k, v in campos.items() if v is not None})
    log = Path(pasta) / 'log'
    log.mkdir(exist_ok=True)
    with open(log / 'eventos.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(linha, ensure_ascii=False) + '\n')


def kv_portao(estado):
    """entrega/portao.kv_atual da 0.23.1, depois da leitura do estado."""
    rel_kv = next((r for r in sorted(estado['entradas']) if r.startswith('entrada/kv')), None)
    return estado['job_id'], (estado['entradas'][rel_kv]['sha256'] if rel_kv else None)


def kv_como_imagem(estado):
    """fontes/como_imagem._kv_sha da 0.23.1, depois da leitura do estado."""
    rel = next((r for r in sorted(estado['entradas']) if r.startswith('entrada/kv')), None)
    return estado['entradas'][rel]['sha256'] if rel else None


def kv_contrato(estado):
    """render/contrato.montar da 0.23.1 (o kv_atual)."""
    rel_kv = next((r for r in sorted(estado['entradas']) if r.startswith('entrada/kv')), None)
    kv_atual = estado['entradas'][rel_kv]['sha256'] if rel_kv else None
    return kv_atual


def kv_execucao(pasta, estado):
    """render/execucao da 0.23.1 (o caminho do KV para compor as pilhas), com o estado ja lido."""
    kv = next((pasta / rel for rel in sorted(estado['entradas'])
               if rel.startswith('entrada/kv')), None)
    return kv


def kv_pacote(estado):
    """sugestao/pacote._kv_do_estado da 0.23.1."""
    for rel, info in (estado.get('entradas') or {}).items():
        if rel.startswith('entrada/kv.') and isinstance(info, dict):
            return info.get('sha256')
    return None


def faces_medida_antigo(pasta, estado):
    """derivacao/medida_quebras._faces da 0.23.1 (conferencia.PASTA_ENTRADA era 'entrada/fontes/')."""
    leituras, por_sha = [], {}
    for rel, reg in sorted(estado['entradas'].items()):
        if not rel.startswith('entrada/fontes/'):
            continue
        arq = Path(pasta) / 'fontes' / 'bruto' / reg['sha256'] / 'leitura.json'
        if arq.is_file():
            leitura = contratos.ler(arq, 'leitura-fonte/1')
            if leitura.get('situacao') == 'lida':
                leituras.append((reg['sha256'], leitura))
                por_sha[reg['sha256']] = rel
    return casamento.montar_faces(leituras), por_sha


# ------------------------------------------------------------------ constantes e apelidos
def test_constantes_com_os_valores_de_hoje():
    c = caminhos_do_job
    assert (c.ESTADO, c.TRAVA, c.LOG, c.PASTAS_INICIAIS) == (
        'estado.json', '.vapt.trava', Path('log') / 'eventos.jsonl', ('entrada', 'laudo', 'log'))
    assert (c.PASTA_ENTRADA, c.PREFIXO_KV, c.GLOB_KV, c.PADRAO_KV, c.CAMPANHA, c.ENTRADA_FONTES, c.PREFIXO_FONTES,
            c.ENTRADA_SPECS) == (Path('entrada'), 'entrada/kv', 'kv.*', 'entrada/kv.*', 'entrada/campanha',
                                 'entrada/fontes', 'entrada/fontes/', 'entrada/specs')
    assert (c.PREFIXO_ENTRADA, c.PREFIXO_CAMPANHA, c.PREFIXO_SPECS) == (
        'entrada/', 'entrada/campanha/', 'entrada/specs/')
    assert (c.PASTA_LAUDO, c.NOME_LAUDO, c.LAUDO, c.LAUDO_FONTES) == (
        Path('laudo'), 'laudo.json', Path('laudo/laudo.json'), Path('laudo/laudo-fontes.json'))
    assert (c.PASTA_BRUTO, c.PASTA_MINIATURAS, c.PASTA_ASSETS, c.NOME_ESTRUTURA) == (
        'bruto', 'miniaturas', 'assets', 'estrutura.json')
    assert (c.MINIATURAS_DO_LAUDO, c.ASSETS_DO_LAUDO, c.PADRAO_ESTRUTURAS) == (
        Path('laudo/miniaturas'), Path('laudo/assets'), 'laudo/bruto/*/estrutura.json')
    assert (c.BRUTO_FONTES, c.NOME_LEITURA_FONTE, c.CONFERENCIA_FONTES) == (
        Path('fontes/bruto'), 'leitura.json', Path('fontes/conferencia.json'))
    assert (c.DS, c.LIMITES_DS, c.PARAMETROS_COR) == (
        Path('ds/design-system.json'), Path('ds/limites.json'), Path('parametros/cor.json'))
    assert (c.RASCUNHO_SPECS, c.FORMATOS_DO_JOB, c.CONFIRMACOES_SPECS) == (
        Path('specs/rascunho.json'), Path('specs/formatos-do-job.json'), Path('specs/confirmacoes.json'))
    assert (c.SUGESTOES, c.SUGESTOES_VALIDADAS, c.MAPEAMENTO_SPECS, c.PACOTE_MODELO, c.PACOTE_SPECS) == (
        Path('sugestoes/sugestoes.json'), Path('sugestoes/sugestoes-validadas.json'),
        Path('sugestoes/mapeamento-specs.json'), Path('sugestoes/pacote-modelo.json'),
        Path('sugestoes/pacote-specs.json'))
    assert (c.PASTA_DERIVACAO, c.PASTA_RENDER, c.NOME_MASTER, c.NOME_RENDER, c.NOME_CONTRATO_RENDER, c.NOME_PARADA) == (
        Path('derivacao'), Path('render'), 'master.png', 'render.json', 'contrato.json', 'parada.json')
    assert (c.BRIEFING, c.TEXTO_COMO_IMAGEM, c.FORMATOS_DIGITADOS, c.MANIFESTO_LICENCA) == (
        Path('briefing/briefing-confirmado.json'), Path('briefing/texto-como-imagem.json'),
        Path('briefing/formatos-digitados.json'), Path('manifesto-licenca.json'))
    assert c.estrutura('ab') == Path('laudo/bruto/ab/estrutura.json')
    assert c.estrutura_no_laudo('ab') == Path('bruto/ab/estrutura.json')
    assert c.leitura_fonte('ab') == Path('fontes/bruto/ab/leitura.json')
    assert c.derivacao('q1080x1080') == Path('derivacao/q1080x1080.json')
    assert c.render_do_formato('origem') == Path('render/origem')
    # o texto gravado no render.json (master.arquivo e derivacao.arquivo) sai igual ao de antes
    assert c.master('q1').as_posix() == 'render/%s/master.png' % 'q1'
    assert c.derivacao('q1').as_posix() == '%s/%s.json' % (Path('derivacao').as_posix(), 'q1')
    assert c.rels_de_fonte({'entrada/kv.psd': 1, 'entrada/fontes/b.ttf': 1, 'entrada/fontes/a.otf': 1,
                            'entrada/fontesx': 1}) == ['entrada/fontes/a.otf', 'entrada/fontes/b.ttf']


def test_esquemas_do_dono():
    from vapt.specs import modelo
    a = arquivos_do_job
    assert (a.ESQUEMA_ESTADO, a.ESQUEMA_LAUDO, a.ESQUEMA_ESTRUTURA, a.ESQUEMA_LEITURA_FONTE,
            a.ESQUEMA_CONFERENCIA_FONTES, a.ESQUEMA_DERIVACAO) == (
        'estado/1', 'laudo/1', 'estrutura/1', 'leitura-fonte/1', 'conferencia-fontes/1', 'derivacao/1')
    assert a.ESQUEMA_RASCUNHO_SPECS == a.ESQUEMA_SPEC == modelo.ESQUEMA == 'spec/1'


def test_ler_derivacao_sem_arquivo_e_fora_do_contrato(tmp_path):
    """Sem o arquivo, None (os leitores com is_file de antes); com exigir, o ErroContrato de contratos.ler."""
    assert arquivos_do_job.ler_derivacao(tmp_path, 'q1') is None
    with pytest.raises(contratos.ErroContrato):
        arquivos_do_job.ler_derivacao(tmp_path, 'q1', exigir=True)
    arq = arquivos_do_job.caminho_derivacao(tmp_path, 'q1')
    assert arq == tmp_path / 'derivacao' / 'q1.json'
    arq.parent.mkdir()
    arq.write_text('{}', encoding='utf-8')
    for exigir in (False, True):
        with pytest.raises(contratos.ErroContrato):
            arquivos_do_job.ler_derivacao(tmp_path, 'q1', exigir=exigir)


def test_apelidos_do_nucleo_e_do_rastro():
    assert (nucleo.ESQUEMA_ESTADO, nucleo.ARQUIVO_ESTADO, nucleo.ARQUIVO_TRAVA, nucleo.PASTAS_DO_JOB) == (
        'estado/1', 'estado.json', '.vapt.trava', ('entrada', 'laudo', 'log'))
    assert nucleo.PREFIXO_SPECS == caminhos_do_job.PREFIXO_SPECS == 'entrada/specs/'
    assert nucleo.agora is arquivos_do_job.agora
    assert nucleo.registrar_evento is arquivos_do_job.registrar_evento
    assert rastro.ARQUIVO_JOB == caminhos_do_job.LOG == Path('log') / 'eventos.jsonl'


def test_cadeias_das_fases_iguais_a_lista_de_hoje():
    atuais = [(f.id, f.entradas, f.saidas, f.refeitas, tuple(n for n, _ in f.externas)) for f in fases.ESTEIRA]
    assert atuais == CADEIAS_DAS_FASES
    for f in fases.ESTEIRA:
        for cadeia in f.entradas + f.saidas + f.refeitas:
            assert type(cadeia) is str, (f.id, cadeia)


# ------------------------------------------------------------------ estado, log e trava
def test_ler_estado_fora_de_um_job(tmp_path):
    with pytest.raises(contratos.ErroContrato, match='arquivo não encontrado'):
        arquivos_do_job.ler_estado(tmp_path)
    with pytest.raises(nucleo.ErroJob, match='não é um job do Vapt') as e:
        nucleo.ler_estado(tmp_path)
    assert e.value.o_que_fazer == 'Confira a pasta do job ou peça ao Claude para criar o job.'


def test_ler_estado_ilegivel(tmp_path):
    (tmp_path / 'estado.json').write_text('{', encoding='utf-8')
    with pytest.raises(contratos.ErroContrato, match='JSON inválido'):
        arquivos_do_job.ler_estado(tmp_path)
    with pytest.raises(contratos.ErroContrato, match='JSON inválido'):
        nucleo.ler_estado(tmp_path)
    (tmp_path / 'estado.json').write_text('{"esquema": "estado/1"}', encoding='utf-8')
    with pytest.raises(contratos.ErroContrato):
        arquivos_do_job.ler_estado(tmp_path)


def test_estado_de_um_job_criado(tmp_path, kv_psd):
    job = tmp_path / 'job'
    nucleo.criar(job, kv_psd)
    estado = nucleo.ler_estado(job)
    assert arquivos_do_job.ler_estado(job) == estado
    assert set(estado['entradas']) == {'entrada/kv.psd'}
    sha = estado['entradas']['entrada/kv.psd']['sha256']
    assert caminhos_do_job.sha_do_kv(estado) == sha
    assert kv_como_imagem(estado) == kv_contrato(estado) == kv_pacote(estado) == sha
    assert kv_portao(estado) == (estado['job_id'], sha)
    assert job / caminhos_do_job.rel_do_kv(estado['entradas']) == kv_execucao(job, estado)
    # o gravador do dono nao carimba a hora; o do nucleo carimba
    estado['atualizado_em'] = '2020-01-01T00:00:00+00:00'
    arquivos_do_job.gravar_estado(job, estado)
    assert arquivos_do_job.ler_estado(job)['atualizado_em'] == '2020-01-01T00:00:00+00:00'
    nucleo.gravar_estado(job, estado)
    assert arquivos_do_job.ler_estado(job)['atualizado_em'] != '2020-01-01T00:00:00+00:00'


def test_registrar_evento_com_os_mesmos_bytes(tmp_path, monkeypatch):
    monkeypatch.setattr(sys.modules[__name__], 'agora', lambda: HORA_FIXA)
    monkeypatch.setattr(arquivos_do_job, 'agora', lambda: HORA_FIXA)
    antigo, novo = tmp_path / 'antigo', tmp_path / 'novo'
    antigo.mkdir()
    novo.mkdir()
    chamadas = [('job_criado', {}), ('fase_concluida', {'fase': 'ler', 'codigo': 0, 'motivo': None}),
                ('entrada_trocada', {'invalidadas': ['ds', 'specs'], 'masters_invalidados': 2}),
                ('acentuação', {'situacao': 'ok_com_bloqueio', 'numeros': {'a': 1.5}})]
    for evento, campos in chamadas:
        registrar_evento_antigo(antigo, evento, **campos)
        nucleo.registrar_evento(novo, evento, **campos)
    a = (antigo / 'log' / 'eventos.jsonl').read_bytes()
    assert a == (novo / caminhos_do_job.LOG).read_bytes()
    assert a.count(b'\n') == len(chamadas)


def test_pid_da_trava(tmp_path):
    with pytest.raises(OSError):
        nucleo.pid_da_trava(tmp_path)
    (tmp_path / caminhos_do_job.TRAVA).write_text(' 4321\n', encoding='ascii')
    assert nucleo.pid_da_trava(tmp_path) == 4321
    (tmp_path / caminhos_do_job.TRAVA).write_text('nao', encoding='ascii')
    with pytest.raises(ValueError):
        nucleo.pid_da_trava(tmp_path)


def test_eh_job(tmp_path):
    assert not caminhos_do_job.eh_job(tmp_path)
    (tmp_path / 'estado.json').mkdir()
    assert not caminhos_do_job.eh_job(tmp_path)
    (tmp_path / 'estado.json').rmdir()
    (tmp_path / 'estado.json').write_text('{}', encoding='utf-8')
    assert caminhos_do_job.eh_job(tmp_path)


# ------------------------------------------------------------------ chamadas a contratos
def test_dono_chama_contratos_pelo_atributo_e_posicional(tmp_path, monkeypatch):
    lidos, gravados = [], []
    monkeypatch.setattr(contratos, 'ler', lambda arq, esq: lidos.append((Path(arq), esq)) or {})
    monkeypatch.setattr(contratos, 'gravar', lambda arq, dados, esq: gravados.append((Path(arq), esq)))
    arquivos_do_job.ler_estado(tmp_path)
    arquivos_do_job.ler_laudo(tmp_path)
    arquivos_do_job.ler_estrutura(tmp_path, 'ab')
    arquivos_do_job.ler_rascunho_specs(tmp_path)
    arquivos_do_job.gravar_estado(tmp_path, {})
    arquivos_do_job.gravar_laudo(tmp_path / 'saida', {})
    arquivos_do_job.gravar_laudo_fontes(tmp_path, {})
    arquivos_do_job.gravar_rascunho_specs(tmp_path, {})
    assert lidos == [(tmp_path / 'estado.json', 'estado/1'), (tmp_path / 'laudo' / 'laudo.json', 'laudo/1'),
                     (tmp_path / 'laudo' / 'bruto' / 'ab' / 'estrutura.json', 'estrutura/1'),
                     (tmp_path / 'specs' / 'rascunho.json', 'spec/1')]
    assert gravados == [(tmp_path / 'estado.json', 'estado/1'), (tmp_path / 'saida' / 'laudo.json', 'laudo/1'),
                        (tmp_path / 'laudo' / 'laudo-fontes.json', 'laudo/1'),
                        (tmp_path / 'specs' / 'rascunho.json', 'spec/1')]
    # sem o arquivo, a leitura da fonte nem chama contratos
    assert arquivos_do_job.ler_leitura_fonte(tmp_path, 'ab') is None
    assert len(lidos) == 4


def test_sha256_do_job(tmp_path):
    assert arquivos_do_job.laudo_sha256(tmp_path) is None
    assert arquivos_do_job.sha256_do_job(tmp_path, 'nada.json') is None
    (tmp_path / 'laudo').mkdir()
    (tmp_path / 'laudo' / 'laudo.json').write_bytes(b'{}')
    esperado = '44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a'
    assert arquivos_do_job.laudo_sha256(tmp_path) == esperado
    assert arquivos_do_job.sha256_do_job(tmp_path, caminhos_do_job.LAUDO) == esperado
    assert arquivos_do_job.caminho_estrutura(tmp_path, 'ab') == tmp_path / 'laudo' / 'bruto' / 'ab' / 'estrutura.json'


# ------------------------------------------------------------------ busca do KV
def _estado(entradas):
    return {'job_id': 'j' * 32, 'entradas': entradas}


def _reg(sha):
    return {'sha256': sha, 'bytes': 1, 'congelada_em': HORA_FIXA}


ESTADOS_ESTRITOS = [
    {'entrada/kv.psd': _reg('a' * 64), 'entrada/fontes/x.ttf': _reg('b' * 64)},
    {'entrada/kv.psb': _reg('c' * 64), 'entrada/campanha/foto.png': _reg('d' * 64)},
    {'entrada/campanha/foto.png': _reg('d' * 64), 'entrada/specs/globo.pdf': _reg('e' * 64)},
    {},
]


@pytest.mark.parametrize('entradas', ESTADOS_ESTRITOS)
def test_busca_do_kv_igual_as_cinco_copias(tmp_path, entradas):
    estado = _estado(entradas)
    sha = caminhos_do_job.sha_do_kv(estado)
    rel = caminhos_do_job.rel_do_kv(estado['entradas'])
    assert kv_portao(estado) == (estado['job_id'], sha)
    assert kv_como_imagem(estado) == kv_contrato(estado) == kv_pacote(estado) == sha
    assert kv_execucao(tmp_path, estado) == (tmp_path / rel if rel else None)


@pytest.mark.parametrize('estado', [
    {'job_id': 'x'},
    {'job_id': 'x', 'entradas': None},
    {'job_id': 'x', 'entradas': {'entrada/kv.psd': 'nao e dict'}},
    {'job_id': 'x', 'entradas': {'entrada/kv.psd': {}}},
    {'job_id': 'x', 'entradas': {'entrada/kv.psb': {'sha256': None}}},
])
def test_busca_do_kv_tolerante_como_o_pacote(estado):
    assert caminhos_do_job.sha_do_kv(estado) == kv_pacote(estado)


# ------------------------------------------------------------------ faces gravadas
@pytest.fixture(scope='module')
def leituras_reais(tmp_path_factory):
    """Duas leituras 'lida' de verdade, gravadas pelo filho isolado da fonte."""
    from vapt.fontes import leitura
    base = tmp_path_factory.mktemp('leituras')
    saida = {}
    for nome, dados in (('a.ttf', ap.fonte(ps='Inventada-Bold')),
                        ('b.ttf', ap.fonte(ps='Outra-Regular', familia='Outra', estilo='Regular', peso=400))):
        arq = ajob.gravar(base / 'origem', nome, dados)
        r = leitura.ler(arq, base / ('saida-' + nome), base / ('trabalho-' + nome))
        assert r['situacao'] == 'lida', r
        saida[nome] = r['leitura']
    return saida


def _gravar_leitura(job, sha, conteudo):
    arq = job / caminhos_do_job.leitura_fonte(sha)
    arq.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(conteudo, (bytes, str)):
        arq.write_bytes(conteudo if isinstance(conteudo, bytes) else conteudo.encode('utf-8'))
    else:
        arq.write_text(json.dumps(conteudo, ensure_ascii=False), encoding='utf-8')


def _job_com_leituras(tmp_path, leituras_reais):
    """Fontes com leitura 'lida' (duas), recusada, ausente e uma entrada que nao e fonte."""
    job = tmp_path / 'job'
    job.mkdir()
    lida_a, lida_b = leituras_reais['a.ttf'], leituras_reais['b.ttf']
    recusada = copy.deepcopy(lida_a)
    recusada['situacao'] = 'recusada'
    recusada['recusa'] = {'tipo': 'malformada', 'motivo': 'sintetica', 'codigo': 4}
    contratos.validar(recusada, 'leitura-fonte/1')
    shas = {'z.ttf': '1' * 64, 'm.ttf': '0' * 64, 'r.ttf': '2' * 64, 'sem.ttf': '3' * 64}
    _gravar_leitura(job, shas['z.ttf'], lida_a)
    _gravar_leitura(job, shas['m.ttf'], lida_b)
    _gravar_leitura(job, shas['r.ttf'], recusada)
    entradas = {'entrada/fontes/' + n: _reg(s) for n, s in shas.items()}
    entradas['entrada/kv.psd'] = _reg('9' * 64)
    _gravar_leitura(job, '9' * 64, lida_a)
    return job, entradas


def test_faces_gravadas_iguais_ao_laco_antigo(tmp_path, leituras_reais):
    job, entradas = _job_com_leituras(tmp_path, leituras_reais)
    estado = _estado(entradas)
    faces, por_sha = faces_do_disco.faces_gravadas(job, estado['entradas'])
    assert (faces, por_sha) == faces_medida_antigo(job, estado)
    assert sorted(por_sha) == ['0' * 64, '1' * 64]
    assert [f['id'] for f in faces] == ['f%02d' % k for k in range(1, len(faces) + 1)]
    leituras, por_sha_l = faces_do_disco.leituras_gravadas(job, estado.get('entradas') or {})
    assert por_sha_l == por_sha
    assert casamento.montar_faces(leituras) == faces
    assert faces_do_disco.leituras_gravadas(job, {}) == ([], {})


@pytest.mark.parametrize('conteudo', ['{', {'esquema': 'leitura-fonte/1'}])
def test_leitura_fora_do_contrato_levanta_nos_dois(tmp_path, leituras_reais, conteudo):
    job, entradas = _job_com_leituras(tmp_path, leituras_reais)
    _gravar_leitura(job, '3' * 64, conteudo)
    estado = _estado(entradas)
    with pytest.raises(contratos.ErroContrato):
        faces_medida_antigo(job, estado)
    with pytest.raises(contratos.ErroContrato):
        faces_do_disco.faces_gravadas(job, estado['entradas'])
    with pytest.raises(contratos.ErroContrato):
        arquivos_do_job.ler_leitura_fonte(job, '3' * 64)


def test_prefixo_do_job():
    assert faces_do_disco.prefixo_do_job('0123456789abcdef') == 'dsd-01234567'
    job_id = 'fedcba9876543210' * 2
    assert faces_do_disco.prefixo_do_job(job_id) == 'dsd-%s' % job_id[:8]


# ------------------------------------------------------------------ modulos carregados
SONDA_DE_MODULOS = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
import importlib
importlib.import_module(sys.argv[2])
print(json.dumps(sorted(n for n in sys.modules if n == 'vapt' or n.startswith(('vapt.', 'jsonschema')))))
'''


def _modulos_de(nome):
    r = subprocess.run([sys.executable, '-I', '-c', SONDA_DE_MODULOS, str(PASTA_MOTOR), nome],
                       capture_output=True, text=True, encoding='utf-8', timeout=120)
    assert r.returncode == 0, r.stderr
    return set(json.loads(r.stdout.strip().splitlines()[-1]))


def test_caminhos_do_job_carrega_so_a_biblioteca_padrao():
    assert _modulos_de('vapt.caminhos_do_job') == {'vapt', 'vapt.caminhos_do_job'}


def test_arquivos_do_job_carrega_so_o_nucleo_dos_contratos():
    vapt = {n for n in _modulos_de('vapt.arquivos_do_job') if n == 'vapt' or n.startswith('vapt.')}
    assert vapt == {'vapt', 'vapt.rastro', 'vapt.arquivos', 'vapt.contratos', 'vapt.caminhos_do_job',
                    'vapt.arquivos_do_job'}


@pytest.mark.parametrize('pacote', ['vapt.render', 'vapt.cor'])
def test_pacotes_dos_filhos_sem_contratos(pacote):
    """O import do pacote vapt.render e do vapt.cor fica leve: sem contratos, sem o dono e sem jsonschema. A regra e
    pelo custo do import do pacote. Os filhos do render e da cor carregam contratos e jsonschema (por vapt.leitor e
    por cor/filho.importar_bibliotecas), e com eles arquivos_do_job, sempre antes do gancho e sem ler nada."""
    carregados = _modulos_de(pacote)
    assert not {'vapt.contratos', 'vapt.arquivos_do_job'} & carregados
    assert not any(n == 'jsonschema' or n.startswith('jsonschema.') for n in carregados)


# ------------------------------------------------------------------ colisao de nomes
NOMES_DOS_MODULOS = {'caminhos_do_job': 'vapt', 'arquivos_do_job': 'vapt', 'faces_do_disco': 'vapt.fontes'}


def _colisoes(fonte, rel):
    """(arquivo, linha, nome) de cada nome local, parametro ou alvo de atribuicao com o nome de um modulo do dono.
    O import do proprio modulo (from vapt import caminhos_do_job, dentro da funcao) fica de fora."""
    achados = []
    for no in ast.walk(ast.parse(fonte)):
        if isinstance(no, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            a = no.args
            for arg in a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]:
                if arg.arg in NOMES_DOS_MODULOS:
                    achados.append((rel, arg.lineno, arg.arg))
        elif isinstance(no, ast.Name) and isinstance(no.ctx, (ast.Store, ast.Del)) and no.id in NOMES_DOS_MODULOS:
            achados.append((rel, no.lineno, no.id))
        elif isinstance(no, ast.ExceptHandler) and no.name in NOMES_DOS_MODULOS:
            achados.append((rel, no.lineno, no.name))
        elif isinstance(no, ast.ImportFrom):
            for alias in no.names:
                nome = alias.asname or alias.name
                if nome in NOMES_DOS_MODULOS and (alias.name != nome or no.module != NOMES_DOS_MODULOS[nome]):
                    achados.append((rel, no.lineno, nome))
        elif isinstance(no, ast.Import):
            for alias in no.names:
                if alias.asname in NOMES_DOS_MODULOS and alias.name != '%s.%s' % (NOMES_DOS_MODULOS[alias.asname],
                                                                                   alias.asname):
                    achados.append((rel, no.lineno, alias.asname))
    return achados


def test_nenhum_nome_local_com_o_nome_dos_modulos_do_dono():
    achados = []
    for p in sorted(PASTA_PACOTE.rglob('*.py')):
        if '__pycache__' in p.parts:
            continue
        achados += _colisoes(p.read_text(encoding='utf-8'), p.relative_to(PASTA_PACOTE).as_posix())
    assert achados == []


@pytest.mark.parametrize('fonte', [
    'def f(caminhos_do_job):\n    pass\n',
    'def f():\n    arquivos_do_job = 1\n',
    'def f():\n    for faces_do_disco in []:\n        pass\n',
    'def f():\n    try:\n        pass\n    except Exception as caminhos_do_job:\n        pass\n',
    'def f():\n    from vapt.fontes import casamento as faces_do_disco\n',
    'g = lambda *, arquivos_do_job: 0\n',
])
def test_o_ast_pega_a_colisao(fonte):
    assert _colisoes(fonte, 'x.py')


def test_o_ast_aceita_o_import_do_proprio_modulo():
    fonte = ('def f():\n    from vapt import caminhos_do_job, arquivos_do_job\n'
             '    from vapt.fontes import faces_do_disco\n    import vapt.caminhos_do_job as caminhos_do_job\n')
    assert _colisoes(fonte, 'x.py') == []


@pytest.mark.skipif(sys.platform != 'win32', reason='so o Windows recusa trocar o arquivo aberto')
def test_gravacao_atomica_espera_o_leitor_soltar_o_arquivo(tmp_path, monkeypatch):
    arq = tmp_path / 'rascunho.json'
    arq.write_bytes(b'antes')
    leitor = open(arq, 'rb')
    recusada = threading.Event()
    trocar = arquivos.os.replace

    def trocar_e_avisar(origem, destino):
        try:
            return trocar(origem, destino)
        except PermissionError:
            recusada.set()
            raise
    monkeypatch.setattr(arquivos.os, 'replace', trocar_e_avisar)

    def soltar():
        # o leitor solta o arquivo depois da primeira troca recusada
        recusada.wait(30)  # numero-neutro: segundos de teto do teste
        leitor.close()
    t = threading.Thread(target=soltar)
    t.start()
    try:
        arquivos.gravar_bytes_atomico(arq, b'depois')
    finally:
        t.join()
        leitor.close()
    assert arq.read_bytes() == b'depois'
    assert not [p for p in tmp_path.iterdir() if p.name.startswith(arquivos.PREFIXO_TEMPORARIO)]
