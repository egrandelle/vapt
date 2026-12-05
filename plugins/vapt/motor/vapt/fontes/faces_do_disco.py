# -*- coding: utf-8 -*-
"""As faces do job montadas pelas leituras que a fase fontes gravou em fontes/bruto/<sha256>/leitura.json (0.24.0, C7).

A medida das quebras, o contrato do render e a tela montavam as faces com o mesmo laco, e os ids (f01, f02...)
precisam bater entre eles. O laco mora aqui. O processo principal nao abre o arquivo de fonte.

Quem passa as entradas decide o rigor: a medida e o render passam estado['entradas'], a tela passa
estado_job.get('entradas') or {}. A conferencia (vapt.fontes.conferencia) produz os ids e monta as faces pelo retorno
de leitura.ler, que pode devolver recusa com 'lida' no disco; por isso ela fica com o laco dela.
"""
from vapt import caminhos_do_job, arquivos_do_job
from vapt.fontes import casamento


def leituras_gravadas(pasta, entradas):
    """(leituras, por_sha): as leituras 'lida' das fontes do job, em ordem de caminho, e o caminho de cada sha256.

    Leitura ausente fica de fora. Leitura fora do contrato levanta ErroContrato."""
    leituras, por_sha = [], {}
    for rel, reg in sorted(entradas.items()):
        if not rel.startswith(caminhos_do_job.PREFIXO_FONTES):
            continue
        leitura = arquivos_do_job.ler_leitura_fonte(pasta, reg['sha256'])
        if leitura is not None and leitura.get('situacao') == 'lida':
            leituras.append((reg['sha256'], leitura))
            por_sha[reg['sha256']] = rel
    return leituras, por_sha


def faces_gravadas(pasta, entradas):
    """(faces, por_sha): as faces de casamento.montar_faces, com os mesmos ids da conferencia."""
    leituras, por_sha = leituras_gravadas(pasta, entradas)
    return casamento.montar_faces(leituras), por_sha


def prefixo_do_job(job_id):
    """O prefixo das familias CSS do job."""
    return 'dsd-%s' % job_id[:8]  # numero-neutro: prefixo curto do job no nome da familia
