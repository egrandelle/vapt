# -*- coding: utf-8 -*-
"""Os arquivos da entrega do job e a invalidacao dela, na camada 0.

O job tira a entrega atual de cena quando uma entrada muda, e a entrega, a aprovacao e a tela leem os mesmos nomes. Eles
moram aqui para o job nao importar vapt.entrega. vapt.entrega.validar e vapt.entrega.aprovacao expoem os mesmos objetos
com os nomes que os chamadores usam, e o dono e o unico lugar de 'anteriores' e de 'aprovacao.json'.

O modulo importa so a biblioteca padrao, vapt.arquivos e vapt.caminhos_do_job, e nunca um pacote de feature. Nada e
lido nem gravado no import.
"""
import os
import re
from datetime import datetime
from pathlib import Path

from vapt import arquivos, caminhos_do_job

PASTA_ENTREGA = Path('entrega')
PASTA_ANTERIORES = 'anteriores'
PASTA_PREVIA = PASTA_ENTREGA / 'previa'
ARQUIVO_APROVACAO = Path('briefing') / 'aprovacao.json'
ARQUIVO_RELATORIO = 'relatorio-entrega.json'
APROVADOS, REPROVADOS = 'aprovados', 'reprovados'
# a entrega velha sai nesta ordem (o relatorio primeiro); a nova entra na ordem inversa (o relatorio por ultimo)
ITENS_DA_ENTREGA = (ARQUIVO_RELATORIO, APROVADOS, REPROVADOS)
SUFIXO_INVALIDADA = '-invalidada'
CARIMBO = re.compile(r'^[0-9]{8}T[0-9]{6}[+-][0-9]{4}$')


def pasta_anterior(raiz, carimbo_novo, sufixo=''):
    """entrega/anteriores/<carimbo da entrega que sai><sufixo> (o do relatorio dela; sem relatorio legivel, o desta
    entrega com o sufixo -sem-relatorio), sem sobrescrever uma pasta que ja existe."""
    try:
        velho = arquivos.ler_json(raiz / ARQUIVO_RELATORIO).get('carimbo')
    except (OSError, ValueError, AttributeError):
        velho = None
    nome = (velho if isinstance(velho, str) and CARIMBO.match(velho) else '%s-sem-relatorio' % carimbo_novo) + sufixo
    base = raiz / PASTA_ANTERIORES / nome
    destino_, k = base, 1
    while destino_.exists():
        k += 1
        destino_ = base.with_name('%s-%d' % (nome, k))
    return destino_


def invalidar(pasta):
    """Tira a entrega atual de cena sem apagar nada (uma entrada do job mudou: vapt.job.nucleo.invalidar_render). O
    relatorio (primeiro, entao a entrega deixa de valer antes de sair), aprovados, reprovados e o manifesto-licenca.json
    da raiz vao para entrega/anteriores/<carimbo>-invalidada/, cada um com os.replace; se um falha (arquivo aberto no
    Windows), os passos feitos voltam e o OSError sobe. Devolve a pasta, ou None sem entrega."""
    pasta = Path(pasta)
    raiz = pasta / PASTA_ENTREGA
    itens = [(raiz / n, n) for n in ITENS_DA_ENTREGA if (raiz / n).exists()]
    man = pasta / caminhos_do_job.MANIFESTO_LICENCA
    if man.exists():
        itens.append((man, man.name))
    if not itens:
        return None
    destino_ = pasta_anterior(raiz, datetime.now().astimezone().strftime('%Y%m%dT%H%M%S%z'), SUFIXO_INVALIDADA)
    destino_.mkdir(parents=True)
    movidos = []
    try:
        for de, n in itens:
            os.replace(de, destino_ / n)
            movidos.append((de, n))
    except OSError:
        for de, n in reversed(movidos):
            os.replace(destino_ / n, de)
        for d in (destino_, destino_.parent):
            if not any(d.iterdir()):
                d.rmdir()
        raise
    return destino_


def apagar_previa_e_aprovacao(pasta):
    """Apaga a previa da aprovacao (entrega/previa/) e a aprovacao (briefing/aprovacao.json) da pasta do job, com o
    arquivo somente leitura inclusive. As entregas anteriores ficam. OSError sobe como veio (arquivo aberto no
    Windows)."""
    previa = Path(pasta) / PASTA_PREVIA
    arq = Path(pasta) / ARQUIVO_APROVACAO
    if previa.is_dir():
        for q in sorted(previa.rglob('*'), reverse=True):
            if q.is_dir():
                q.rmdir()
            else:
                arquivos.tornar_gravavel(q)
                q.unlink()
        previa.rmdir()
    if arq.exists():
        arquivos.tornar_gravavel(arq)
        arq.unlink()
