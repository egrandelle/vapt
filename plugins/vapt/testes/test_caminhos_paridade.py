# -*- coding: utf-8 -*-
"""0.24.0 (C7): cada arquivo do job tem o caminho declarado num lugar so, em vapt.caminhos_do_job, e o leitor e o
gravador com esquema em vapt.arquivos_do_job.

Os testes prendem a troca:
- cada apelido de feature e igual ao valor do dono, e as funcoes apelidadas sao as do dono;
- nenhum .py do motor volta a escrever o nome de um arquivo do job (todo nome de arquivo declarado em caminhos_do_job,
  com a pasta e sem ela) nem um esquema do dono numa chamada de contratos (varredura por ast, sem docstrings);
- os filhos sob o gancho guardam o nome local, e o nome bate com o do dono (conferido pelo texto, sem importar);
- as faces montadas pelas leituras gravadas tem os mesmos ids e os mesmos sha256 da conferencia de fontes.
Os modulos que cada import carrega e os apelidos do job/nucleo ficam em test_arquivos_do_job.py.
"""
import ast
import importlib
from pathlib import Path, PurePosixPath

import pytest

from apoio import fontes as ap
from apoio.job import PASTA_PACOTE
from apoio import job as ajob
from vapt import arquivos_do_job, caminhos_do_job, contratos, plataforma

# ------------------------------------------------------------------ 1. apelidos de feature
# (modulo, atributo, nome em caminhos_do_job)
APELIDOS = (
    ('vapt.rastro', 'ARQUIVO_JOB', 'LOG'),
    ('vapt.job.nucleo', 'ARQUIVO_ESTADO', 'ESTADO'),
    ('vapt.job.nucleo', 'ARQUIVO_TRAVA', 'TRAVA'),
    ('vapt.job.nucleo', 'PASTAS_DO_JOB', 'PASTAS_INICIAIS'),
    ('vapt.job.nucleo', 'PREFIXO_SPECS', 'PREFIXO_SPECS'),
    ('vapt.derivacao.nucleo', 'PASTA', 'PASTA_DERIVACAO'),
    ('vapt.render.execucao', 'PASTA_ENTRADA', 'PREFIXO_ENTRADA'),
    ('vapt.fontes', 'ARQUIVO_LAUDO_FONTES', 'LAUDO_FONTES'),
    ('vapt.fontes.como_imagem', 'ARQUIVO', 'TEXTO_COMO_IMAGEM'),
    ('vapt.fontes.conferencia', 'ARQUIVO', 'CONFERENCIA_FONTES'),
    ('vapt.fontes.conferencia', 'PASTA_ENTRADA', 'PREFIXO_FONTES'),
    ('vapt.ds', 'ARQUIVO_DS', 'DS'),
    ('vapt.ds', 'ARQUIVO_LIMITES', 'LIMITES_DS'),
    ('vapt.ds', 'ARQUIVO_PARAMETROS', 'PARAMETROS_COR'),
    ('vapt.ds', 'ARQUIVO_CONFERENCIA', 'CONFERENCIA_FONTES'),
    ('vapt.ds', 'ARQUIVO_LAUDO', 'LAUDO'),
    ('vapt.briefing.modelo', 'ARQUIVO', 'BRIEFING'),
    ('vapt.briefing.modelo', 'ARQUIVO_FORMATOS', 'FORMATOS_DO_JOB'),
    ('vapt.briefing.modelo', 'ARQUIVO_RASCUNHO_SPECS', 'RASCUNHO_SPECS'),
    ('vapt.briefing.modelo', 'ARQUIVO_DS', 'DS'),
    ('vapt.briefing.modelo', 'ARQUIVO_CONFERENCIA', 'CONFERENCIA_FONTES'),
    ('vapt.briefing.modelo', 'ARQUIVO_LAUDO', 'LAUDO'),
    ('vapt.specs.importar', 'ARQUIVO_RASCUNHO', 'RASCUNHO_SPECS'),
    ('vapt.specs.importar', 'ARQUIVO_FORMATOS', 'FORMATOS_DO_JOB'),
    ('vapt.specs.importar', 'ARQUIVO_CONFIRMACOES', 'CONFIRMACOES_SPECS'),
    ('vapt.specs.importar', 'ARQUIVO_MAPEAMENTO', 'MAPEAMENTO_SPECS'),
    ('vapt.specs.digitados', 'ARQUIVO', 'FORMATOS_DIGITADOS'),
    ('vapt.entrega.relatorio', 'ARQUIVO_MANIFESTO', 'MANIFESTO_LICENCA'),
    ('vapt.entrega.relatorio', 'PASTA_FONTES', 'PREFIXO_FONTES'),
    ('vapt.sugestao.pacote', 'ARQUIVO_PACOTE', 'PACOTE_MODELO'),
    ('vapt.sugestao.pacote', 'ARQUIVO_RASCUNHO_SPECS', 'RASCUNHO_SPECS'),
    ('vapt.sugestao.pacote', 'ARQUIVO_MAPEAMENTO', 'MAPEAMENTO_SPECS'),
    ('vapt.sugestao.importar', 'ARQUIVO_SUGESTOES', 'SUGESTOES'),
    ('vapt.sugestao.importar', 'ARQUIVO_VALIDADAS', 'SUGESTOES_VALIDADAS'),
    ('vapt.sugestao.specs', 'ARQUIVO_PACOTE', 'PACOTE_SPECS'),
    ('vapt.sugestao.miniaturas', 'ORIGEM', 'MINIATURAS_DO_LAUDO'),
    ('vapt.tela.rascunho', 'ARQUIVO_LAUDO', 'LAUDO'),
)

# (modulo, atributo, nome em arquivos_do_job): o esquema da feature e o do dono
ESQUEMAS_APELIDADOS = (
    ('vapt.derivacao.nucleo', 'ESQUEMA', 'ESQUEMA_DERIVACAO'),
    ('vapt.fontes.leitura', 'ESQUEMA', 'ESQUEMA_LEITURA_FONTE'),
    ('vapt.fontes.conferencia', 'ESQUEMA', 'ESQUEMA_CONFERENCIA_FONTES'),
    ('vapt.ds', 'ESQUEMA_CONFERENCIA', 'ESQUEMA_CONFERENCIA_FONTES'),
    ('vapt.specs.modelo', 'ESQUEMA', 'ESQUEMA_SPEC'),
)

# (modulo, atributo, nome em arquivos_do_job): a feature usa a funcao do dono, sem copia
FUNCOES_DO_DONO = (
    ('vapt.tela.rascunho', 'laudo_sha256', 'laudo_sha256'),
    ('vapt.briefing.modelo', '_sha', 'sha256_do_job'),
    ('vapt.fontes.como_imagem', '_laudo_sha', 'laudo_sha256'),
)


def _ids(lista):
    return ['%s.%s' % (m, a) for m, a, _n in lista]


@pytest.mark.parametrize('modulo, atributo, nome', APELIDOS, ids=_ids(APELIDOS))
def test_apelido_de_feature_e_o_valor_do_dono(modulo, atributo, nome):
    valor = getattr(importlib.import_module(modulo), atributo)
    esperado = getattr(caminhos_do_job, nome)
    # o tipo conta: Path('x') e 'x' montam caminhos diferentes quando somados a outro texto
    assert type(valor) is type(esperado) and valor == esperado


@pytest.mark.parametrize('modulo, atributo, nome', ESQUEMAS_APELIDADOS, ids=_ids(ESQUEMAS_APELIDADOS))
def test_esquema_de_feature_e_o_do_dono(modulo, atributo, nome):
    assert getattr(importlib.import_module(modulo), atributo) == getattr(arquivos_do_job, nome)


@pytest.mark.parametrize('modulo, atributo, nome', FUNCOES_DO_DONO, ids=_ids(FUNCOES_DO_DONO))
def test_funcao_apelidada_e_a_do_dono(modulo, atributo, nome):
    assert getattr(importlib.import_module(modulo), atributo) is getattr(arquivos_do_job, nome)


def test_escritos_do_claude_sao_os_do_dono():
    from vapt.sugestao import pacote
    assert pacote.ESCRITOS_DO_CLAUDE == (caminhos_do_job.SUGESTOES, caminhos_do_job.SUGESTOES_VALIDADAS,
                                         caminhos_do_job.MAPEAMENTO_SPECS)


def test_regressao_varre_os_mesmos_arquivos_do_job():
    from vapt.regressao import executar
    assert executar.ARQUIVOS_DO_JOB_VARRIDOS == ('estado.json', 'log/eventos.jsonl', 'sugestoes/pacote-modelo.json',
                                                 'sugestoes/pacote-specs.json')


# ------------------------------------------------------------------ 2. varredura do motor
def _nomes_do_job():
    """Cada arquivo declarado em caminhos_do_job (o valor tem extensao): o caminho inteiro e o nome sem a pasta."""
    nomes = set()
    for atributo, valor in vars(caminhos_do_job).items():
        if atributo.isupper() and isinstance(valor, (str, Path)):
            caminho = PurePosixPath(valor.as_posix() if isinstance(valor, Path) else valor)
            if caminho.suffix:
                nomes.update((caminho.as_posix(), caminho.name))
    return frozenset(nomes)


NOMES_DO_JOB = _nomes_do_job()
ESQUEMAS_DO_DONO = frozenset(v for k, v in vars(arquivos_do_job).items() if k.startswith('ESQUEMA_'))

FILHOS_SOB_O_GANCHO = ('leitor/filho.py', 'leitor/pixels.py', 'render/filho.py', 'render/filho_pilhas.py',
                       'cor/filho.py', 'specs/filho.py', 'fontes/filho.py', 'ds/silhueta_filho.py')
FORA_DA_VARREDURA = {
    'caminhos_do_job.py': 'o dono declara os nomes aqui',
    'arquivos_do_job.py': 'o dono le e grava com o esquema aqui',
    **{f: 'roda sob o gancho de auditoria e guarda o nome local; o nome e conferido contra o dono no item 3'
       for f in FILHOS_SOB_O_GANCHO},
}
# (arquivo, texto) que pode aparecer, e quantas vezes: outro arquivo com o mesmo nome, de dono unico na feature, ou o
# texto de referencia gravado num arquivo de saida, que e dado e nao monta caminho
GRAVADO = 'texto de referencia gravado no arquivo de saida; e dado e nao monta caminho'
NOMES_DE_OUTRO_ARQUIVO = {
    ('tela/rascunho.py', 'rascunho.json'): (1, "briefing/rascunho.json, o rascunho da tela, outro arquivo; o dono e "
                                               "vapt.tela.rascunho"),
    ('specs/leitura.py', 'leitura.json'): (2, 'specs/bruto/<sha>/leitura.json, a leitura da folha, outro arquivo; o '
                                              'dono e vapt.specs.leitura'),
    ('render/autoteste.py', 'contrato.json'): (1, 'o contrato do autoteste do doctor, numa pasta temporaria fora do '
                                                  'job'),
    ('derivacao/solver.py', 'briefing/briefing-confirmado.json'): (1, GRAVADO + ' (FONTE_DA)'),
    ('laudo/fontes.py', 'briefing/texto-como-imagem.json'): (1, GRAVADO + ' (FONTE_COMO_IMAGEM)'),
    ('laudo/fontes.py', 'fontes/conferencia.json'): (1, GRAVADO + " (conferencia_fontes do laudo)"),
    ('ds/tokens.py', 'fontes/conferencia.json'): (1, GRAVADO + ' (metricas_origem)'),
    ('entrega/validar.py', 'briefing/texto-como-imagem.json'): (1, GRAVADO + ' (FONTE_TEXTO_COMO_IMAGEM)'),
    ('entrega/validar.py', 'specs/formatos-do-job.json'): (2, GRAVADO + ' (FONTE_FOLHA e FONTE_BORDA)'),
    ('entrega/relatorio.py', 'specs/formatos-do-job.json'): (2, GRAVADO + ' (as fontes dos campos do relatorio)'),
    ('entrega/relatorio.py', 'render.json'): (1, GRAVADO + ' (o tipo da fonte de ambiente.render.versoes)'),
}


def _arquivos_do_motor():
    for arq in sorted(PASTA_PACOTE.rglob('*.py')):
        rel = arq.relative_to(PASTA_PACOTE).as_posix()
        if rel not in FORA_DA_VARREDURA:
            yield rel, ast.parse(arq.read_text(encoding='utf-8'), filename=str(arq))


def _docstrings(arvore):
    docs = set()
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and no.body:
            primeiro = no.body[0]
            if (isinstance(primeiro, ast.Expr) and isinstance(primeiro.value, ast.Constant)
                    and isinstance(primeiro.value.value, str)):
                docs.add(id(primeiro.value))
    return docs


def _chamada_de_contratos(no):
    return (isinstance(no, ast.Call) and isinstance(no.func, ast.Attribute) and no.func.attr in ('ler', 'gravar')
            and isinstance(no.func.value, ast.Name) and no.func.value.id == 'contratos')


def test_fora_da_varredura_existe():
    for rel in FORA_DA_VARREDURA:
        assert (PASTA_PACOTE / rel).is_file(), rel
    for rel, _texto in NOMES_DE_OUTRO_ARQUIVO:
        assert (PASTA_PACOTE / rel).is_file(), rel


def test_nenhum_modulo_escreve_o_nome_de_um_arquivo_do_job():
    """A comparacao e com o texto inteiro. As mensagens ao DA citam estado.json dentro de uma frase e ficam."""
    achados, contagem = [], {}
    for rel, arvore in _arquivos_do_motor():
        docs = _docstrings(arvore)
        for no in ast.walk(arvore):
            if (isinstance(no, ast.Constant) and isinstance(no.value, str) and id(no) not in docs
                    and no.value in NOMES_DO_JOB):
                chave = (rel, no.value)
                if chave in NOMES_DE_OUTRO_ARQUIVO:
                    contagem[chave] = contagem.get(chave, 0) + 1
                else:
                    achados.append('%s:%d %r' % (rel, no.lineno, no.value))
    assert not achados, 'use vapt.caminhos_do_job:\n' + '\n'.join(achados)
    # a excecao vale so para o uso de hoje: um segundo uso no mesmo arquivo tambem falha
    assert contagem == {k: n for k, (n, _motivo) in NOMES_DE_OUTRO_ARQUIVO.items()}


def test_nenhuma_chamada_de_contratos_escreve_o_esquema_do_estado_ou_do_laudo():
    achados = []
    for rel, arvore in _arquivos_do_motor():
        for no in ast.walk(arvore):
            if not _chamada_de_contratos(no):
                continue
            for arg in list(no.args) + [k.value for k in no.keywords]:
                if isinstance(arg, ast.Constant) and arg.value in ESQUEMAS_DO_DONO:
                    achados.append('%s:%d contratos.%s(%r)' % (rel, no.lineno, no.func.attr, arg.value))
    assert not achados, 'use vapt.arquivos_do_job:\n' + '\n'.join(achados)


def test_a_varredura_pega_o_que_procura():
    """Controle positivo: o mesmo laco acha os nomes e os esquemas num texto que os tem."""
    arvore = ast.parse('"""estado.json"""\n'
                       'def f():\n    """laudo.json"""\n'
                       'a = "estado.json"\n'
                       'b = "Abra o estado.json"\n'
                       'c = "specs/rascunho.json"\n'
                       'd = "conferencia.json"\n'
                       'e = "master.png"\n'
                       'contratos.ler(p, "laudo/1")\n'
                       'contratos.gravar(p, d, esquema="estado/1")\n'
                       'contratos.ler(p, "derivacao/1")\n')
    docs = _docstrings(arvore)
    nomes = [no.value for no in ast.walk(arvore)
             if isinstance(no, ast.Constant) and id(no) not in docs and no.value in NOMES_DO_JOB]
    esquemas = [a.value for no in ast.walk(arvore) if _chamada_de_contratos(no)
                for a in list(no.args) + [k.value for k in no.keywords]
                if isinstance(a, ast.Constant) and a.value in ESQUEMAS_DO_DONO]
    assert nomes == ['estado.json', 'specs/rascunho.json', 'conferencia.json', 'master.png']
    assert sorted(esquemas) == ['derivacao/1', 'estado/1', 'laudo/1']


def test_os_nomes_do_job_cobrem_cada_arquivo_do_dono():
    for nome in ('estado.json', '.vapt.trava', 'log/eventos.jsonl', 'eventos.jsonl', 'laudo/laudo.json',
                 'laudo.json', 'laudo/laudo-fontes.json', 'estrutura.json', 'leitura.json', 'fontes/conferencia.json',
                 'ds/design-system.json', 'ds/limites.json', 'parametros/cor.json', 'specs/rascunho.json',
                 'specs/formatos-do-job.json', 'specs/confirmacoes.json', 'sugestoes/sugestoes.json',
                 'sugestoes/sugestoes-validadas.json', 'sugestoes/mapeamento-specs.json',
                 'sugestoes/pacote-modelo.json', 'sugestoes/pacote-specs.json', 'briefing/briefing-confirmado.json',
                 'briefing/texto-como-imagem.json', 'briefing/formatos-digitados.json', 'manifesto-licenca.json',
                 'master.png', 'render.json', 'contrato.json', 'parada.json'):
        assert nome in NOMES_DO_JOB, nome
    # as pastas ficam fora: 'laudo', 'entrada' e 'render' sao chaves de dict em todo o motor
    assert not {'laudo', 'entrada', 'render', 'derivacao', 'entrada/campanha'} & NOMES_DO_JOB


# ------------------------------------------------------------------ 3. nomes locais dos filhos
def _constantes(rel):
    arvore = ast.parse((PASTA_PACOTE / rel).read_text(encoding='utf-8'))
    return arvore, [no.value for no in ast.walk(arvore) if isinstance(no, ast.Constant) and isinstance(no.value, str)]


def _atribuido(rel, nome):
    """Os valores literais atribuidos a nome no topo do modulo, lidos pelo texto, sem importar o filho."""
    arvore, _ = _constantes(rel)
    return [no.value.value for no in arvore.body
            if isinstance(no, ast.Assign) and any(isinstance(t, ast.Name) and t.id == nome for t in no.targets)
            and isinstance(no.value, ast.Constant)]


@pytest.mark.parametrize('rel, nome, esperado', [
    ('fontes/filho.py', 'ARQUIVO_LEITURA', caminhos_do_job.NOME_LEITURA_FONTE),
    ('fontes/filho.py', 'ESQUEMA_LEITURA', arquivos_do_job.ESQUEMA_LEITURA_FONTE),
    ('render/filho.py', 'ARQUIVO_MASTER', caminhos_do_job.NOME_MASTER),
])
def test_nome_local_do_filho_e_o_do_dono(rel, nome, esperado):
    assert _atribuido(rel, nome) == [esperado]


def test_filho_do_leitor_grava_a_estrutura_com_o_nome_do_dono():
    _, textos = _constantes('leitor/filho.py')
    assert caminhos_do_job.NOME_ESTRUTURA in textos


@pytest.mark.parametrize('nome', ['PASTA_MINIATURAS', 'PASTA_ASSETS'])
def test_pixels_do_leitor_gravam_nas_pastas_do_dono(nome):
    """leitor/pixels.py grava 'miniaturas/<camada>.png' e pasta_saida / 'assets' / '<sha>.png'."""
    _, textos = _constantes('leitor/pixels.py')
    pasta = getattr(caminhos_do_job, nome)
    assert any(t == pasta or t.startswith(pasta + '/') for t in textos), pasta


# ------------------------------------------------------------------ 4. paridade das faces
C = 24.0


def _fontes():
    return {
        'inventada-bold.ttf': ap.fonte(),
        'inventada-regular.ttf': ap.fonte(ps='Inventada-Regular', estilo='Regular', peso=400, avanco=480),
        'colecao.ttc': ap.colecao(
            ap.fonte(ps='Colecao-Light', familia='Colecao', estilo='Light', peso=300, avanco=400),
            ap.fonte(ps='Colecao-Bold', familia='Colecao', estilo='Bold', peso=700, avanco=530)),
    }


def test_faces_do_disco_tem_os_ids_e_os_shas_da_conferencia(tmp_path):
    if plataforma.obter().nome in ('sem-suporte', 'mac'):
        pytest.skip('sem isolador neste sistema')
    from vapt.fontes import conferencia, faces_do_disco
    from vapt.job import nucleo
    from vapt.job.fases import FASES_M1

    camadas = [([('Abc', 'Inventada-Bold', C, 0)], ap.largura('Abc', C)),
               ([('Abc', 'Colecao-Bold', C, 0)], ap.largura('Abc', C, 530))]
    psd = ap.psd_textos(tmp_path / 'origem' / 'kv.psd', camadas)
    pasta_fontes = tmp_path / 'origem' / 'fontes'
    for nome, dados in _fontes().items():
        ajob.gravar(pasta_fontes, nome, dados)
    job = tmp_path / 'job'
    nucleo.criar(job, psd, fontes=[pasta_fontes])
    nucleo.proxima(job, fases=FASES_M1)
    assert (job / caminhos_do_job.LAUDO).is_file()

    conferencia.conferir(job, usar_chromium=False)
    conf = contratos.ler(job / caminhos_do_job.CONFERENCIA_FONTES, 'conferencia-fontes/1')
    estado = arquivos_do_job.ler_estado(job)
    faces, por_sha = faces_do_disco.faces_gravadas(job, estado['entradas'])

    def chaves(lista):
        return [(f['id'], f['sha256'], f['indice']) for f in lista]

    # duas faces soltas e duas de dentro da colecao: o caso em que um sha256 tem mais de um id
    assert len(conf['faces']) == 4
    assert chaves(faces) == chaves(conf['faces'])
    assert set(por_sha) == {f['sha256'] for f in conf['faces']}
    for sha, rel in por_sha.items():
        assert rel.startswith(caminhos_do_job.PREFIXO_FONTES) and estado['entradas'][rel]['sha256'] == sha
