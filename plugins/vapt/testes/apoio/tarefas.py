# -*- coding: utf-8 -*-
"""O ato longo falso e a tarefa da tela."""
import json
import threading
import time

from apoio import pagina as apag
from apoio import servidor as asrv
from vapt import humano
from vapt.job import nucleo
from vapt.tela import servidor as ts


FORMATOS = ('f1', 'f2')


class Fake:
    """O ato longo de teste: um formato por vez, cada um esperando o teste liberar, o parar ou os 60 s."""

    def __init__(self, ignora_parar=False):
        self.liberar = {f: threading.Event() for f in FORMATOS}
        self.disparos = []
        self.fios = []
        self.ignora_parar = ignora_parar

    def executar(self, disparo, dados, tarefa):
        humano.conferir(disparo, 'render', consumir=True)
        self.disparos.append(disparo)
        self.fios.append(threading.current_thread().ident)
        for f in FORMATOS:
            if tarefa.parar():
                break
            tarefa.progresso('pilhas', f)
            fim = time.monotonic() + 60  # numero-neutro: a tarefa de 60 s simulada do plano
            while not self.liberar[f].is_set() and time.monotonic() < fim:
                if tarefa.parar() and not self.ignora_parar:
                    return {'parou_em': f}
                # o liberar acorda na hora; o intervalo so conta para olhar o parar de novo
                self.liberar[f].wait(0.01)  # numero-neutro: s, intervalo do teste
            tarefa.feito(f)
        return {'feito': True}

    def ato(self):
        return ts.Ato(comando='render', titulo='Renderizar os formatos', texto='Os formatos vão para o render.',
                      sim='Confirmar', nao='Cancelar', executar=self.executar, longo=True,
                      formatos=lambda _d: list(FORMATOS))


def conteudo(job, contas):
    c = asrv.conteudo()

    def atualizar():
        # como estado.montar: sem a trava do job, o passo 3 nao se monta
        contas['atualizar'] += 1
        if (job / nucleo.ARQUIVO_TRAVA).exists():
            e = RuntimeError('ocupado')
            e.motivo = 'job_ocupado'
            raise e
        return None

    def recarregar():
        contas['recarregar'] += 1
        return dict(c['estado'], recarregado=contas['recarregar'])

    c['atualizar'] = atualizar
    c['recarregar'] = recarregar
    c['editar'] = lambda dados, origem: {'previa': True}
    return c


def json_ou_nada(resposta):
    return json.loads(resposta[2]) if resposta[0] == 200 else None


def confirmar(s, biscoito):
    codigo, p = asrv.pedir_ato(s, biscoito, nome='render')
    assert codigo == 200, codigo
    return asrv.escrever(s, '/api/ato/confirmar', {'pedido': p['pedido'], 'resposta': 'confirmar'}, cookie=biscoito)


def tarefa(s, biscoito, ident):
    return json_ou_nada(asrv.pedir(s, '/api/tarefa/%s' % ident, cookie=biscoito))


def iniciar(s, biscoito):
    codigo, _cab, corpo = confirmar(s, biscoito)
    assert codigo == 202, codigo
    ident = json.loads(corpo)['tarefa']
    apag.esperar_ate(lambda: (tarefa(s, biscoito, ident) or {}).get('formato') == 'f1')
    return ident
