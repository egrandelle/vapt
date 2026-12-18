# -*- coding: utf-8 -*-
"""O erro do job, a leitura do estado e a trava da pasta do job, na camada 0.

O job importa ds e entrega; eles nao podem importar o job de volta. Os tres precisam so da trava, do erro esperado e
do estado, e por isso moram aqui. vapt.job.nucleo reexporta os mesmos objetos: `except nucleo.ErroJob` so pega o
erro levantado aqui porque os dois nomes apontam para a mesma classe.

O modulo importa so a biblioteca padrao, vapt.resultado, vapt.caminhos_do_job e vapt.arquivos_do_job, e nunca um
pacote de feature. Nada e lido nem gravado no import.
"""
import os
from pathlib import Path

from vapt import arquivos_do_job, caminhos_do_job
from vapt.resultado import Codigo


class ErroJob(Exception):
    """Erro esperado, com codigo e o que fazer. A mensagem nunca leva conteudo do job."""

    def __init__(self, mensagem, codigo=Codigo.RECUSADO, o_que_fazer=None, situacao='recusado'):
        super().__init__(mensagem)
        self.codigo = codigo
        self.o_que_fazer = o_que_fazer
        self.situacao = situacao


# ------------------------------------------------------------------ estado e trava
def caminho_estado(pasta):
    return Path(pasta) / caminhos_do_job.ESTADO


def conferir_job(pasta):
    """Erro de uso, com o mesmo o que fazer do job estado, quando a pasta nao e um job do Vapt."""
    if not caminho_estado(pasta).is_file():
        raise ErroJob('A pasta não tem estado.json: ela não é um job do Vapt.',
                      o_que_fazer='Confira a pasta do job ou peça ao Claude para criar o job.')


def ler_estado(pasta):
    conferir_job(pasta)
    return arquivos_do_job.ler_estado(pasta)


class Trava:
    """Impede dois processos do Vapt de mexer no mesmo job ao mesmo tempo."""

    def __init__(self, pasta):
        self.caminho = Path(pasta) / caminhos_do_job.TRAVA

    def __enter__(self):
        conferir_job(self.caminho.parent)
        try:
            fd = os.open(self.caminho, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileNotFoundError:
            conferir_job(self.caminho.parent)
            raise
        except FileExistsError:
            raise ErroJob('Outro processo do Vapt está usando este job.', codigo=Codigo.OCUPADO,
                          o_que_fazer='Espere o outro comando terminar. Se nenhum processo do Vapt estiver rodando, '
                                      'apague o arquivo %s da pasta do job e tente de novo.' % caminhos_do_job.TRAVA,
                          situacao='erro') from None
        with os.fdopen(fd, 'w') as f:
            f.write(str(os.getpid()))
        return self

    def __exit__(self, *exc):
        try:
            self.caminho.unlink()
        except FileNotFoundError:
            pass
        return False


def pid_da_trava(pasta):
    """O PID gravado na trava do job. Levanta OSError sem a trava e ValueError com conteudo que nao e numero."""
    return int((Path(pasta) / caminhos_do_job.TRAVA).read_text(encoding='ascii').strip())
