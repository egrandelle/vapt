# -*- coding: utf-8 -*-
"""Leitores e gravadores dos arquivos do job com esquema (0.24.0, C7). Os caminhos vem de vapt.caminhos_do_job.

Regras:
  - o leitor so le e levanta o erro de hoje (ErroContrato, OSError). O try, o rastro e o valor padrao ficam no
    chamador, e por isso o 'onde' do rastro continua no chamador;
  - contratos.ler e contratos.gravar sao chamados pelo atributo do modulo e com os argumentos posicionais, porque os
    testes trocam contratos.ler (alguns por lambda arq, esq);
  - nada e lido nem gravado no import. O modulo importa so json, datetime, pathlib, vapt.arquivos, vapt.contratos e
    vapt.caminhos_do_job, e nunca um pacote de feature.
"""
import json
from datetime import datetime
from pathlib import Path

from vapt import arquivos, contratos, caminhos_do_job

ESQUEMA_ESTADO = 'estado/1'
ESQUEMA_LAUDO = 'laudo/1'
ESQUEMA_ESTRUTURA = 'estrutura/1'
ESQUEMA_LEITURA_FONTE = 'leitura-fonte/1'
ESQUEMA_CONFERENCIA_FONTES = 'conferencia-fontes/1'
# o mesmo de vapt.specs.modelo.ESQUEMA (um teste prende a igualdade); vale para o rascunho e para os formatos do job
ESQUEMA_SPEC = 'spec/1'
ESQUEMA_RASCUNHO_SPECS = ESQUEMA_SPEC
ESQUEMA_DERIVACAO = 'derivacao/1'


def agora():
    return datetime.now().astimezone().isoformat(timespec='seconds')


# ------------------------------------------------------------------ estado e log
def ler_estado(pasta):
    """O estado.json no contrato. Nao confere se a pasta e um job: vapt.job.nucleo.ler_estado faz isso."""
    return contratos.ler(Path(pasta) / caminhos_do_job.ESTADO, ESQUEMA_ESTADO)


def gravar_estado(pasta, estado):
    """Grava o estado.json de forma atomica. Nao carimba atualizado_em: vapt.job.nucleo.gravar_estado carimba."""
    contratos.gravar(Path(pasta) / caminhos_do_job.ESTADO, estado, ESQUEMA_ESTADO)


def registrar_evento(pasta, evento, **campos):
    """Acrescenta uma linha a log/eventos.jsonl. So eventos, codigos e numeros; nunca texto de peca."""
    linha = {'quando': agora(), 'evento': evento}
    linha.update({k: v for k, v in campos.items() if v is not None})
    destino = Path(pasta) / caminhos_do_job.LOG
    destino.parent.mkdir(exist_ok=True)
    with open(destino, 'a', encoding='utf-8') as f:
        f.write(json.dumps(linha, ensure_ascii=False) + '\n')


# ------------------------------------------------------------------ laudo
def ler_laudo(pasta):
    return contratos.ler(Path(pasta) / caminhos_do_job.LAUDO, ESQUEMA_LAUDO)


def gravar_laudo(pasta_laudo, laudo):
    """Recebe a pasta do laudo: a do job (laudo/) ou a pasta de saida de "vapt ler --saida"."""
    contratos.gravar(Path(pasta_laudo) / caminhos_do_job.NOME_LAUDO, laudo, ESQUEMA_LAUDO)


def gravar_laudo_fontes(pasta, laudo):
    contratos.gravar(Path(pasta) / caminhos_do_job.LAUDO_FONTES, laudo, ESQUEMA_LAUDO)


def sha256_do_job(pasta, rel):
    """O sha256 do arquivo do job, ou None sem o arquivo."""
    arq = Path(pasta) / rel
    return arquivos.sha256_arquivo(arq) if arq.is_file() else None


def laudo_sha256(pasta):
    """O sha256 do laudo do job agora, ou None quando o job ainda nao tem laudo."""
    return sha256_do_job(pasta, caminhos_do_job.LAUDO)


def caminho_estrutura(pasta, sha):
    return Path(pasta) / caminhos_do_job.estrutura(sha)


def ler_estrutura(pasta, sha):
    return contratos.ler(caminho_estrutura(pasta, sha), ESQUEMA_ESTRUTURA)


# ------------------------------------------------------------------ fontes
def ler_leitura_fonte(pasta, sha):
    """A leitura gravada pela fase fontes, ou None sem o arquivo. Fora do contrato, levanta ErroContrato."""
    arq = Path(pasta) / caminhos_do_job.leitura_fonte(sha)
    if not arq.is_file():
        return None
    return contratos.ler(arq, ESQUEMA_LEITURA_FONTE)


# ------------------------------------------------------------------ specs
def ler_rascunho_specs(pasta):
    return contratos.ler(Path(pasta) / caminhos_do_job.RASCUNHO_SPECS, ESQUEMA_RASCUNHO_SPECS)


def gravar_rascunho_specs(pasta, rascunho):
    contratos.gravar(Path(pasta) / caminhos_do_job.RASCUNHO_SPECS, rascunho, ESQUEMA_RASCUNHO_SPECS)


# ------------------------------------------------------------------ derivacao
def caminho_derivacao(pasta, formato):
    return Path(pasta) / caminhos_do_job.derivacao(formato)


def ler_derivacao(pasta, formato, exigir=False):
    """A derivacao gravada do formato. Sem o arquivo, None; com exigir, o ErroContrato de contratos.ler."""
    arq = caminho_derivacao(pasta, formato)
    if not exigir and not arq.is_file():
        return None
    return contratos.ler(arq, ESQUEMA_DERIVACAO)


def gravar_derivacao(pasta, formato, d):
    contratos.gravar(caminho_derivacao(pasta, formato), d, ESQUEMA_DERIVACAO)
