# -*- coding: utf-8 -*-
"""Briefing importado de teste, "vapt derivar" e o render de um formato derivado (M5), com um job sintetico de
verdade (PSD e fonte gerados na hora, leitura e conferencia nos filhos isolados).

O render so parte de uma pessoa: aqui o console e simulado pelo fixture pessoa (o caminho do Disparo e o de verdade).
"""
import io
import json
import shutil
import subprocess
import sys

import numpy as np
import pytest
from PIL import Image
import argparse

from apoio import derivacao as ap
from apoio import job as ajob
from apoio import derivacao_job as ajder
from apoio import blocos as ablo
from apoio.job import cli as _cli
from vapt import arquivos, contratos
from vapt.briefing import modelo as mb
from vapt.derivacao import nucleo as nd
from vapt.render import contrato as mc
from vapt.render import derivado as mder
from vapt.render import execucao
from vapt.resultado import Codigo

pytestmark = pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')


def test_importar_sem_teste_recusa_e_com_teste_grava_a_origem_fixture(job_der, python):
    job = job_der['job']
    cod, env = ajob.cli(python, 'briefing', 'importar', str(job_der['fixture']), '--job', str(job))
    assert cod == int(Codigo.RECUSADO) and not (job / mb.ARQUIVO).exists()
    cod, env = ajder.importar(job_der, python)
    assert cod == 0, env
    b = mb.ler(job)
    assert b['cabecalho']['origem'] == 'fixture_de_teste' and b['cabecalho']['meio'] == 'importar_teste'
    assert b['cabecalho']['laudo_sha256'] == arquivos.sha256_arquivo(job / 'laudo' / 'laudo.json')
    assert not mb.desatualizado(job, b)


def test_importar_recusa_briefing_com_pendente_e_nao_grava(job_der, python, tmp_path):
    b = json.loads(job_der['fixture'].read_text(encoding='utf-8'))
    b.setdefault('familias', {})['faixa'] = ap.pendente()
    ruim = tmp_path / 'ruim.json'
    ruim.write_text(json.dumps(b), encoding='utf-8')
    arq = job_der['job'] / mb.ARQUIVO
    antes = arq.read_bytes() if arq.exists() else None
    cod, env = ajob.cli(python, 'briefing', 'importar', str(ruim), '--teste', '--job', str(job_der['job']))
    assert cod == int(Codigo.RECUSADO) and env['contagens'].get('pendente_obrigatorio') == 1
    assert (arq.read_bytes() if arq.exists() else None) == antes


def test_entregar_le_a_marca_e_recusa_o_briefing_de_teste(job_der, python):
    ajder.importar(job_der, python)
    pode, motivo = mb.conferir_para_entrega(job_der['job'])
    assert not pode and motivo == 'briefing_de_fixture_de_teste'


def test_importar_nunca_grava_por_cima_do_briefing_do_da(job_der, python, tmp_path):
    job = tmp_path / 'copia'
    shutil.copytree(job_der['job'], job)
    ajder.importar(job_der, python, job)
    dados = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    dados['cabecalho']['origem'], dados['cabecalho']['meio'] = 'da', 'terminal'
    contratos.gravar(job / mb.ARQUIVO, dados, 'briefing/1')
    antes = (job / mb.ARQUIVO).read_bytes()
    cod, env = ajder.importar(job_der, python, job)
    assert cod == int(Codigo.RECUSADO)
    assert (job / mb.ARQUIVO).read_bytes() == antes
    # o portao de entrega nao aceita o arquivo so pela origem: a prova do disparo humano entra com o "briefing
    # confirmar" (M7); aqui so fica que o importar nunca grava por cima


def test_derivar_grava_cada_formato_e_as_devolucoes(job_der, python):
    ajder.importar(job_der, python)
    cod, env = ajob.cli(python, 'derivar', '--job', str(job_der['job']))
    assert cod == 0, env
    assert env['contagens']['derivados'] == 2 and env['contagens']['devolvidos'] == 1
    assert env['contagens']['motivo_troca_forte_de_orientacao'] == 1
    job = job_der['job']
    for k in ('mesma', 'perto', 'vertical'):
        contratos.ler(job / 'derivacao' / ('%s.json' % k), 'derivacao/1')
    dev = contratos.ler(job / 'derivacao' / 'devolucoes.json', 'devolucoes/1')
    assert [d['formato'] for d in dev['devolucoes']] == ['vertical']
    texto = json.dumps(env)
    for nome in job_der['ids']:
        assert nome not in texto


def test_derivar_recusa_sem_briefing_e_com_briefing_desatualizado(job_der, python, tmp_path):
    job = tmp_path / 'copia'
    shutil.copytree(job_der['job'], job)
    if (job / mb.ARQUIVO).exists():
        arquivos.tornar_gravavel(job / mb.ARQUIVO)
        (job / mb.ARQUIVO).unlink()
    cod, env = ajob.cli(python, 'derivar', '--job', str(job))
    assert cod == int(Codigo.RECUSADO) and env['contagens'] == {'recusa_sem_briefing': 1}
    ajder.importar(job_der, python, job)
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho']['ds_sha256'] = '0' * 64
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    cod, env = ajob.cli(python, 'derivar', '--job', str(job))
    assert cod == int(Codigo.RECUSADO) and env['contagens'] == {'recusa_briefing_desatualizado': 1}


# ------------------------------------------------------------------ render do formato derivado
def _derivado(job_der, python):
    ajder.importar(job_der, python)
    cod, env = ajob.cli(python, 'derivar', '--job', str(job_der['job']))
    assert cod == 0, env


def test_contrato_do_derivado_escala_as_entradas_e_tira_o_fora_da_peca(job_der, python):
    _derivado(job_der, python)
    contrato, bloqueios, _c = mder.montar(job_der['job'], 'perto')
    assert not bloqueios, bloqueios
    assert contrato['formato']['chave'] == 'perto'
    assert (contrato['formato']['largura'], contrato['formato']['altura']) == (400, 240)
    assert contrato['origem']['funcoes'] == 'derivacao'
    solto = job_der['ids']['solto-sintetico']
    assert solto in contrato['fora_da_peca']
    assert all(solto not in e.get('layer_ids', []) and e.get('layer_id') != solto for e in contrato['entradas'])
    pilhas = [e for e in contrato['entradas'] if e['tipo'] == 'pilha']
    assert pilhas and all(e.get('transformacao') for e in pilhas)
    textos = [e for e in contrato['entradas'] if e['tipo'] == 'texto']
    assert len(textos) == 2
    for e in textos:
        x0, y0, x1, y1 = e['regiao']
        assert 0 <= x0 < x1 <= 400 and 0 <= y0 < y1 <= 240
    contratos.validar(contrato, 'composicao/1')


def test_formato_devolvido_ou_sem_derivacao_nao_tem_contrato(job_der, python):
    _derivado(job_der, python)
    _c, bloqueios, _p = mder.montar(job_der['job'], 'vertical')
    assert [b['codigo'] for b in bloqueios] == ['formato_devolvido']
    _c, bloqueios, _p = mder.montar(job_der['job'], 'inexistente')
    assert [b['codigo'] for b in bloqueios] == ['formato_sem_derivacao']


def test_render_do_derivado_grava_o_master_no_tamanho_do_formato(job_der, python, pessoa):
    _derivado(job_der, python)
    job = job_der['job']
    rel = execucao.renderizar(job, disparo=pessoa.exigir('render'), formato='perto')
    master = (job / 'render' / 'perto' / 'master.png').read_bytes()
    img = np.asarray(Image.open(io.BytesIO(master)).convert('RGBA'))
    assert img.shape[:2] == (240, 400)
    assert rel['formato']['chave'] == 'perto' and rel['cdp']['confere'] == rel['cdp']['trechos'] > 0
    d = contratos.ler(job / 'derivacao' / 'perto.json', 'derivacao/1')
    logo = next(e for e in d['elementos'] if e['funcao'] == 'logo_principal')
    x0, y0, x1, y1 = (int(round(v)) for v in logo['caixa'])
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    assert tuple(img[cy, cx, :3]) == (0, 120, 60)
    assert tuple(img[2, 2, :3]) == (240, 236, 220)
    # o quadrado fora da peca (220, 0, 0) nao aparece; o vermelho do texto e outro (204, 25, 25)
    assert not ((img[..., 0] > 210) & (img[..., 1] < 10) & (img[..., 2] < 10)).any()
    # o texto sai escuro dentro da caixa do titulo derivado
    tit = next(e for e in d['elementos'] if e['funcao'] == 'titulo')
    tx0, ty0, tx1, ty1 = (int(round(v)) for v in tit['caixa'])
    assert img[ty0:ty1, tx0:tx1, :3].min() < 90
    assert rel['derivacao']['briefing_origem'] == 'fixture_de_teste'
    # a origem continua renderizando como antes
    rel_o = execucao.renderizar(job, disparo=pessoa.exigir('render'))
    assert rel_o['formato']['chave'] == 'origem' and rel_o['formato']['largura'] == 320


def test_render_recusa_formato_devolvido(job_der, python, pessoa):
    _derivado(job_der, python)
    with pytest.raises(execucao.ErroRender) as e:
        execucao.renderizar(job_der['job'], disparo=pessoa.exigir('render'), formato='vertical')
    assert e.value.motivo == 'bloqueio'
    assert not (job_der['job'] / 'render' / 'vertical' / 'master.png').exists()


def test_render_de_formato_derivado_tambem_recusa_sem_terminal(job_der, python):
    _derivado(job_der, python)
    r = subprocess.run([python, '-m', 'vapt', 'render', '--job', str(job_der['job']), '--formato', 'perto'],
                       capture_output=True, stdin=subprocess.PIPE, timeout=120)
    assert r.returncode == int(Codigo.RECUSADO)


def test_contrato_da_origem_nao_mudou(job_der):
    contrato, bloqueios, _c = mc.montar(job_der['job'])
    assert contrato['formato']['chave'] == 'origem' and contrato['origem']['funcoes'] == 'identidade'


def _copia(job_der, tmp_path, nome='copia'):
    import shutil
    job = tmp_path / nome
    shutil.copytree(job_der['job'], job)
    return job


def _psd_partido(destino):
    """PSD 320 x 160: fundo creme, imagem azul, logo verde, luz em tela sobre a imagem (acima do logo na pilha)."""
    from PIL import Image
    from psd_tools import PSDImage
    from psd_tools.constants import BlendMode

    from apoio import render as rap
    p = PSDImage.new('RGB', (320, 160), color=(255, 255, 255))
    p.create_pixel_layer(Image.new('RGBA', (320, 160), (240, 236, 220, 255)), name='fundo-sintetico')
    p.create_pixel_layer(Image.new('RGBA', (100, 100), (20, 40, 160, 255)), name='imagem-sintetica', top=30, left=190)
    p.create_pixel_layer(Image.new('RGBA', (40, 40), (0, 120, 60, 255)), name='logo-sintetico', top=110, left=10)
    luz = p.create_pixel_layer(Image.new('RGBA', (90, 60), (200, 200, 200, 255)), name='luz-sintetica', top=40, left=195)
    luz.blend_mode = BlendMode.SCREEN
    return rap.salvar_psd(p, destino)


def test_b1_rascunho_nunca_tem_origem_da_e_o_portao_e_o_derivar_recusam(job_der, tmp_path):
    job = _copia(job_der, tmp_path)
    dados, _c = mb.rascunho(job)
    assert dados['cabecalho']['origem'] == 'rascunho'
    contratos.gravar(job / mb.ARQUIVO, dados, 'briefing/1')
    assert mb.conferir_para_entrega(job) == (False, 'briefing_rascunho')
    with pytest.raises(nd.ErroDerivacao) as e:
        nd.derivar(job)
    assert e.value.motivo == 'briefing_rascunho'


def test_b1_rascunho_saida_recusa_os_arquivos_do_job_e_grava_fora_deles(job_der, tmp_path):
    import _winapi
    from vapt import briefing as cli_b
    job = _copia(job_der, tmp_path)
    for rel in ('specs/confirmacoes.json', 'render/origem/render.json', 'derivacao/perto.json', 'briefing/x.json'):
        (job / rel).parent.mkdir(parents=True, exist_ok=True)
        (job / rel).write_text('{"do_da": true}', encoding='utf-8')
    juncao = tmp_path / 'juncao'
    _winapi.CreateJunction(str(job / 'briefing'), str(juncao))
    alvos = [job / 'briefing' / 'briefing-confirmado.json', job / 'specs' / 'confirmacoes.json',
             job / 'render' / 'origem' / 'render.json', job / 'derivacao' / 'perto.json',
             job / 'laudo' / '..' / 'briefing' / 'x.json', juncao / 'briefing-confirmado.json', job / 'estado.json']
    for alvo in alvos:
        antes = alvo.read_bytes() if alvo.exists() else None
        r = cli_b._rascunho(argparse.Namespace(job=str(job), saida=str(alvo)))
        assert r.codigo == int(Codigo.RECUSADO), alvo
        assert (alvo.read_bytes() if alvo.exists() else None) == antes, alvo
    r = cli_b._rascunho(argparse.Namespace(job=str(job), saida=None))
    assert r.codigo == 0
    padrao = job / 'rotulagem' / 'briefing-rascunho.json'
    assert json.loads(padrao.read_text(encoding='utf-8'))['cabecalho']['origem'] == 'rascunho'
    fora = tmp_path / 'fora' / 'r.json'
    assert cli_b._rascunho(argparse.Namespace(job=str(job), saida=str(fora))).codigo == 0 and fora.is_file()


def test_b1_importar_teste_grava_por_cima_do_rascunho(job_der, python, tmp_path):
    job = _copia(job_der, tmp_path)
    dados, _c = mb.rascunho(job)
    contratos.gravar(job / mb.ARQUIVO, dados, 'briefing/1')
    cod, env = ajder.importar(job_der, python, job)
    assert cod == 0, env


def test_a1_portao_de_entrega_confere_o_conteudo_do_briefing(job_der, python, tmp_path):
    job = _copia(job_der, tmp_path)
    ajder.importar(job_der, python, job)
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    b['cabecalho']['origem'], b['cabecalho']['meio'] = 'da', 'terminal'
    b.setdefault('familias', {})['faixa'] = ap.pendente()
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    assert mb.conferir_para_entrega(job) == (False, 'briefing_com_problema')


def test_a2_render_refaz_a_derivacao_e_recusa_arquivo_mexido(job_der, python, tmp_path):
    from vapt.render import derivado as mder
    job = _copia(job_der, tmp_path)
    ajder.importar(job_der, python, job)
    assert _cli(python, 'derivar', '--job', str(job))[0] == 0
    _c, bloqueios, _p = mder.montar(job, 'perto')
    assert not bloqueios
    # o formato devolvido vira "derivado" a mao
    perto = json.loads((job / 'derivacao' / 'perto.json').read_text(encoding='utf-8'))
    vert = json.loads((job / 'derivacao' / 'vertical.json').read_text(encoding='utf-8'))
    vert.update(situacao='derivado', devolucao=None, caminho='solver', elementos=perto['elementos'])
    arquivos.gravar_json_atomico(job / 'derivacao' / 'vertical.json', vert)
    _c, bloqueios, _p = mder.montar(job, 'vertical')
    assert [b['codigo'] for b in bloqueios] == ['derivacao_desatualizada']
    # parametro do job mudado depois do derivar
    (job / 'parametros').mkdir(exist_ok=True)
    arquivos.gravar_json_atomico(job / 'parametros' / 'derivacao.json', {'faixa': 9.0})
    _c, bloqueios, _p = mder.montar(job, 'perto')
    assert [b['codigo'] for b in bloqueios] == ['derivacao_desatualizada']


def test_m5_derivar_um_formato_mantem_as_outras_devolucoes(job_der, python, tmp_path):
    job = _copia(job_der, tmp_path)
    ajder.importar(job_der, python, job)
    assert _cli(python, 'derivar', '--job', str(job))[0] == 0
    assert _cli(python, 'derivar', '--job', str(job), '--formato', 'perto')[0] == 0
    dev = contratos.ler(job / 'derivacao' / 'devolucoes.json', 'devolucoes/1')
    assert [d['formato'] for d in dev['devolucoes']] == ['vertical']
    assert dev['inventario']['formatos'] == 2


def test_baixo_importar_sobre_briefing_invalido_e_mensagem_tratada(job_der, tmp_path):
    job = _copia(job_der, tmp_path)
    (job / 'briefing').mkdir(exist_ok=True)
    (job / mb.ARQUIVO).write_text('{"esquema": "briefing/1"}', encoding='utf-8')
    with pytest.raises(mb.ErroBriefing):
        mb.importar_teste(job, job_der['fixture'])


def test_baixo_validacao_rele_o_briefing_gravado_depois_do_layout(job_der, python, tmp_path):
    job = _copia(job_der, tmp_path)
    ajder.importar(job_der, python, job)
    assert _cli(python, 'derivar', '--job', str(job))[0] == 0
    assert nd.conferir_layout(job, 'perto') == []
    b = contratos.ler(job / mb.ARQUIVO, 'briefing/1')
    apoio = job_der['ids']['texto-apoio']
    for f in b['funcoes']:
        if f['layer_id'] == apoio:
            f['funcao']['valor'] = 'texto_legal'
    b['regras_escala'].append({'funcao': 'texto_legal', 'regra': ap.decisao('constante')})
    contratos.gravar(job / mb.ARQUIVO, b, 'briefing/1')
    ruins = nd.conferir_layout(job, 'perto')
    assert [v['elementos'] for v in ruins] == [['el%d' % apoio]] and ruins[0]['nome'] == 'regra_por_funcao'


@pytest.mark.skipif(sys.platform != 'win32', reason='o isolador dos filhos roda no Windows')
def test_a1_render_de_bloco_partido_por_outro_elemento_nao_compoe_pedaco_sozinho(tmp_path, python):
    import json as _json

    from apoio import fontes as fap
    from apoio import render as rap
    from vapt import contratos
    from vapt.job import nucleo
    from vapt.render import derivado as mder
    fontes = tmp_path / 'origem-fontes'
    ajob.gravar(fontes, 'inventada.ttf', fap.fonte(ps=rap.FONTE))
    job = tmp_path / 'job'
    nucleo.criar(job, _psd_partido(tmp_path / 'origem' / 'kv.psd'), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    ids = {c['nome']: c['identidade']['layer_id'] for c in laudo['camadas']}
    funcoes = {ids['fundo-sintetico']: 'fundo', ids['imagem-sintetica']: 'imagem', ids['logo-sintetico']: 'logo_principal',
               ids['luz-sintetica']: 'imagem'}
    b = ablo.briefing(funcoes, formatos=[ap.formato('perto', 400, 240)], regras_bloco={ids['fundo-sintetico']: 'cover'})
    b.pop('cabecalho')
    b.pop('job_id')
    arq = tmp_path / 'fixture.json'
    arq.write_text(_json.dumps(b), encoding='utf-8')
    cod, env = ajob.cli(python, 'briefing', 'importar', str(arq), '--teste', '--job', str(job))
    assert cod == 0, env
    cod, env = ajob.cli(python, 'derivar', '--job', str(job))
    contrato, bloqueios, confirmar = mder.montar(job, 'perto')
    assert contrato is None and [x['codigo'] for x in bloqueios] == ['formato_devolvido']
    assert bloqueios[0]['medidas']['motivo'] == 'bloco_partido_na_pilha'
