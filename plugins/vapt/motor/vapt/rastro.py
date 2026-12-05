# -*- coding: utf-8 -*-
"""Rastro das falhas que o motor engole: uma linha por falha, sem mudar o que o motor faz.

Destino: com job (a pasta tem estado.json, vapt.caminhos_do_job.eh_job), <job>/log/eventos.jsonl
(vapt.caminhos_do_job.LOG), o mesmo arquivo de vapt.arquivos_do_job.registrar_evento. O rastro tem o gravador
proprio do log, porque arquivos_do_job importa contratos, que importa arquivos, que importa o rastro. Sem job,
rastro.jsonl na pasta da variavel VAPT_RASTRO_SEM_JOB; com o valor 'desligado' nada grava; vazia ou ausente, vale a
pasta de dados do plugin, e fora dela nada grava. O rastro.jsonl para de crescer em LIMITE_BYTES_SEM_JOB.

Formato: um objeto JSON por linha, com as chaves quando, evento, onde (modulo:funcao do try), tipo, causa
(so quando ha), quadros ([arquivo relativo, linha, funcao] do traceback, sem ler o codigo-fonte) e motor.
A linha nunca leva a mensagem da excecao, os argumentos, atributos, variaveis locais nem caminho absoluto:
so eventos, codigos e numeros, nunca texto de peca.

O registro nunca lanca e devolve sempre None. Se gravar falhar, a falha fica engolida aqui, e so aqui.
Sob o gancho de auditoria do processo filho, desligar() deixa o rastro mudo.
"""
import json
import os
import sys
import threading
import traceback
from datetime import datetime
from pathlib import Path

from vapt import PASTA_MOTOR, __version__, caminhos_do_job

ARQUIVO_JOB = caminhos_do_job.LOG
ARQUIVO_SEM_JOB = 'rastro.jsonl'
VARIAVEL_SEM_JOB = 'VAPT_RASTRO_SEM_JOB'
DESLIGADO = 'desligado'
NOME_INTERPRETADOR = 'interpretador.json'
LIMITE_QUADROS = 20  # numero-neutro: teto do log, os quadros mais perto da falha bastam
LIMITE_POR_CHAVE = 20  # numero-neutro: teto do log, a mesma falha repetida no processo nao enche o arquivo
LIMITE_BYTES_SEM_JOB = 5 * 1024 * 1024  # numero-neutro: teto do log sem job, 5 MiB

_desligado = False
_gravadas_por_chave = {}
_trava = threading.Lock()


def desligar():
    """Daqui em diante nada grava neste processo. So o gancho de auditoria chama."""
    global _desligado
    _desligado = True


def _eh_ausente(erro):
    if isinstance(erro, FileNotFoundError):
        return True
    for ligada in (getattr(erro, '__cause__', None), getattr(erro, '__context__', None)):
        if isinstance(ligada, FileNotFoundError):
            return True
    return False


def _pasta_de_dados():
    """A mesma regra de chromium.pasta_dados_do_plugin, sem importar chromium."""
    if sys.prefix == sys.base_prefix:
        return None
    candidata = Path(sys.prefix).parent
    return candidata if (candidata / NOME_INTERPRETADOR).is_file() else None


def _destino(pasta):
    if pasta is not None and caminhos_do_job.eh_job(pasta):
        destino = Path(pasta) / ARQUIVO_JOB
        destino.parent.mkdir(exist_ok=True)
        return destino
    v = os.environ.get(VARIAVEL_SEM_JOB)
    if v == DESLIGADO:
        return None
    if v:
        destino = Path(v) / ARQUIVO_SEM_JOB
    else:
        dados = _pasta_de_dados()
        if dados is None:
            return None
        destino = dados / ARQUIVO_SEM_JOB
    if destino.is_file() and destino.stat().st_size >= LIMITE_BYTES_SEM_JOB:
        return None
    return destino


def _tipo(cls):
    modulo = getattr(cls, '__module__', None)
    nome = getattr(cls, '__qualname__', None) or getattr(cls, '__name__', '?')
    return nome if modulo in (None, 'builtins') else modulo + '.' + nome


def _modulo(quadro):
    g = quadro.f_globals
    return getattr(g.get('__spec__'), 'name', None) or g.get('__name__')


def _arquivo(nome):
    if not nome or nome.startswith('<'):
        return nome
    p = Path(os.path.abspath(nome))
    if p.is_relative_to(PASTA_MOTOR):
        return p.relative_to(PASTA_MOTOR).as_posix()
    melhor = None
    for entrada in sys.path:
        if not isinstance(entrada, str) or not entrada:
            continue
        raiz = Path(os.path.abspath(entrada))
        if p.is_relative_to(raiz) and (melhor is None or len(raiz.parts) > len(melhor.parts)):
            melhor = raiz
    if melhor is not None and p != melhor:
        return p.relative_to(melhor).as_posix()
    return p.name


def registrar(evento, erro, pasta=None, *, pular_ausente=False):
    """Grava uma linha de rastro da falha engolida. Nunca lanca; devolve None."""
    try:
        if _desligado:
            return
        if pular_ausente and _eh_ausente(erro):
            return
        destino = _destino(pasta)
        if destino is None:
            return

        tb = getattr(erro, '__traceback__', None)
        passos = list(traceback.walk_tb(tb)) if tb is not None else []
        quadro = passos[0][0] if passos else sys._getframe(1)
        onde = '%s:%s' % (_modulo(quadro), quadro.f_code.co_qualname)
        tipo = _tipo(type(erro))
        ligada = getattr(erro, '__cause__', None)
        if ligada is None and not getattr(erro, '__suppress_context__', False):
            ligada = getattr(erro, '__context__', None)
        quadros = [[_arquivo(f.f_code.co_filename), linha, f.f_code.co_qualname]
                   for f, linha in passos[-LIMITE_QUADROS:]]

        linha = {'quando': datetime.now().astimezone().isoformat(timespec='seconds'), 'evento': evento,
                 'onde': onde, 'tipo': tipo}
        if ligada is not None:
            linha['causa'] = _tipo(type(ligada))
        linha['quadros'] = quadros
        linha['motor'] = __version__

        chave = (str(destino), evento, onde, tipo)
        with _trava:
            if _gravadas_por_chave.get(chave, 0) >= LIMITE_POR_CHAVE:
                return
            with open(destino, 'a', encoding='utf-8') as f:
                f.write(json.dumps(linha, ensure_ascii=False) + '\n')
            _gravadas_por_chave[chave] = _gravadas_por_chave.get(chave, 0) + 1
    except Exception:
        pass
