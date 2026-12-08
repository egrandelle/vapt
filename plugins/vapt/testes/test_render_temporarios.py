# -*- coding: utf-8 -*-
"""Os arquivos temporarios do render: o PDF do texto fora da pasta temporaria, o cache da pilha e a varredura que
falha."""
from PIL import Image
from pathlib import Path
import ctypes
import hashlib
import os
import sys
import threading

import pytest

from apoio import render as rap
from vapt import arquivos
from vapt.chromium import navegador
from vapt.render import execucao

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


def _cabeca_compartilhada(p):
    """Os primeiros bytes de um arquivo que outro processo segura aberto (CreateFileW com compartilhamento total)."""
    from ctypes import wintypes
    k32 = ctypes.WinDLL('kernel32', use_last_error=True)
    k32.CreateFileW.restype = wintypes.HANDLE
    h = k32.CreateFileW(str(p), 0x80000000, 7, None, 3, 0, None)
    if h in (None, wintypes.HANDLE(-1).value):
        return b''
    try:
        buf, n = ctypes.create_string_buffer(16), wintypes.DWORD()
        k32.ReadFile(wintypes.HANDLE(h), buf, 16, ctypes.byref(n), None)
        return buf.raw[:n.value]
    finally:
        k32.CloseHandle(wintypes.HANDLE(h))


def test_pdf_do_texto_nunca_passa_pela_pasta_temporaria(tmp_path, monkeypatch):
    """O Page.printToPDF em stream grava <guid>.tmp na pasta temporaria do Chromium (r2). Vigia a pasta de verdade."""
    from vapt.render import autoteste
    dados = autoteste.gerar_fonte()
    vig = tmp_path / 'tmp'
    vig.mkdir()
    for v in ('TMP', 'TEMP'):
        monkeypatch.setenv(v, str(vig))
    import tempfile
    monkeypatch.setattr(tempfile, 'tempdir', None)
    vistos, parar = set(), [False]

    def vigia():
        while not parar[0]:
            for raiz, _d, arqs in os.walk(vig):
                if navegador.PREFIXO_PERFIL in raiz:
                    continue
                for a in arqs:
                    if _cabeca_compartilhada(Path(raiz) / a).startswith(b'%PDF-'):
                        vistos.add(a)
    t = threading.Thread(target=vigia, daemon=True)
    t.start()
    contrato = autoteste.contrato_de_referencia(arquivos.sha256_bytes(dados))
    try:
        for _ in range(3):
            pdfs, *_ = execucao.texto_no_chromium(contrato, {'f01': (dados, 'font/ttf')}, 'dsd-x')
    finally:
        parar[0] = True
        t.join()
    assert pdfs and all(p.startswith(b'%PDF-') for p in pdfs.values())
    assert vistos == set()


def test_cache_de_pilha_com_asset_alterado_e_refeito(tmp_path, pessoa):
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    rel = execucao.renderizar(job, disparo=pessoa.exigir('render'))
    a = next(x for x in rel['assets'] if x['sha256'])
    p = job / a['arquivo']
    os.chmod(p, 0o666)
    Image.new('RGBA', (5, 5), (255, 0, 255, 255)).save(p)
    rel2 = execucao.renderizar(job, disparo=pessoa.exigir('render'))
    assert rel2['pilhas_do_cache'] < rel['pilhas_do_cache'] + len([x for x in rel['assets'] if x['tipo'] == 'pilha'])
    assert hashlib.sha256(p.read_bytes()).hexdigest() == a['sha256']
    assert rel2['master']['sha256'] == rel['master']['sha256']


def test_varredura_que_falha_nao_deixa_master_nem_trabalho(tmp_path, pessoa, monkeypatch):
    job = rap.job_revisao(tmp_path, rap.psd_render(tmp_path / 'o' / 'kv.psd'))
    monkeypatch.setattr(execucao, 'varrer_pdfs_no_job', lambda pasta: (1, 1))
    with pytest.raises(execucao.ErroRender):
        execucao.renderizar(job, disparo=pessoa.exigir('render'))
    destino = job / 'render' / 'origem'
    assert not (destino / 'master.png').exists() and not (destino / 'render.json').exists()
    assert not (job / 'render' / '.trabalho').exists()
    assert not [p for p in destino.glob('*') if p.name.startswith('.tmp-')]
