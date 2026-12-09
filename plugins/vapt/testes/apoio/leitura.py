# -*- coding: utf-8 -*-
"""Leitura do que o job, a derivacao e a tela gravaram, e as contas de caixa que os testes repetem."""
import json
from pathlib import Path

from vapt.tela import estado as te
from vapt.tela import rascunho as tr
import hashlib


def familia_de(conteudo, fid):
    """A familia (gid) da tela que tem o formato fid."""
    return next(g for g, f in conteudo['familias'].items() if fid in f['formatos'])


def titulo(conteudo, gid):
    """O id do elemento titulo no palco da familia, sem edicao."""
    base = conteudo['editar']({'familia': gid, 'versao': None, 'edicoes': []})
    return next(e['id'] for e in base['membros'][0]['palco']['elementos'] if e['funcao'] == 'titulo')


def caixas(d):
    """{id do elemento: caixa em float} de um formato derivado."""
    return {e['id']: [float(x) for x in e['caixa']] for e in d['elementos']}


def caixas_da_previa(r):
    """{formato: caixas} de cada membro da previa da tela."""
    return {m['formato']: {e['id']: [float(x) for x in e['caixa']] for e in m['palco']['elementos']}
            for m in r['membros']}


def uniao(cs):
    return [min(c[0] for c in cs), min(c[1] for c in cs), max(c[2] for c in cs), max(c[3] for c in cs)]


def centro(c):
    return ((c[0] + c[2]) / 2.0, (c[1] + c[3]) / 2.0)


def esticar(eid, kx, ky, **extra):
    """A edicao esticar de um elemento."""
    return dict({'elemento': eid, 'acao': 'esticar', 'fator_x': kx, 'fator_y': ky}, **extra)


def rascunho_gravado(job):
    """O rascunho que a tela gravou no job; None sem arquivo."""
    arq = job / tr.ARQUIVO
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else None


def rascunho_relido(job, teto_s=5):  # numero-neutro: segundos de teto da releitura
    """O rascunho gravado ({} sem arquivo), relido quando o servidor da tela esta no meio da troca do arquivo (no
    Windows, o arquivo trocado fica sem leitura por um instante)."""
    import time
    fim = time.monotonic() + teto_s
    while True:
        try:
            return rascunho_gravado(job) or {}
        except (PermissionError, ValueError):
            if time.monotonic() > fim:
                raise
            time.sleep(0.05)  # numero-neutro: intervalo do teste


def linhas_do_rastro(arquivo):
    """As linhas de rastro (as que tem 'quadros') de um JSON Lines; [] sem arquivo."""
    arquivo = Path(arquivo)
    if not arquivo.is_file():
        return []
    linhas = [json.loads(t) for t in arquivo.read_text(encoding='utf-8').splitlines() if t.strip()]
    return [linha for linha in linhas if 'quadros' in linha]


def rastro_do_job(pasta):
    return linhas_do_rastro(Path(pasta) / 'log' / 'eventos.jsonl')


def fotografia(pasta):
    return {str(p.relative_to(pasta)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in Path(pasta).rglob('*') if p.is_file()}


def edicoes(job, gid):
    """As edicoes da familia no rascunho gravado. Le com a releitura, porque os testes esperam por ela com o servidor
    da tela gravando."""
    return (rascunho_relido(job).get('familias', {}).get(gid) or {}).get('edicoes') or []


def briefing_e_linha(job, fid):
    conteudo = te.montar(job)
    linha = next(x for x in te.painel_dos_formatos(job)['formatos'] if x['id'] == fid)
    return conteudo, conteudo['estado']['briefing'], linha
