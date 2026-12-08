# -*- coding: utf-8 -*-
"""Caminhos do plugin e montagem de pasta de job para os testes."""
import json
import shutil
import subprocess
from pathlib import Path
import sinteticos
from vapt import arquivos
from vapt import contratos
from vapt.job import nucleo
from vapt.tela import rascunho as tr

RAIZ_PLUGIN = Path(__file__).resolve().parents[2]
PASTA_MOTOR = RAIZ_PLUGIN / 'motor'
PASTA_PACOTE = PASTA_MOTOR / 'vapt'


def gravar(pasta, nome, dados):
    caminho = Path(pasta) / nome
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(dados)
    return caminho


def cli(python, *args):
    """A CLI do motor com envelope: (codigo de saida, envelope da ultima linha)."""
    r = subprocess.run([python, '-m', 'vapt', '--envelope', *args], capture_output=True, timeout=300)
    return r.returncode, json.loads(r.stdout.decode('utf-8').strip().splitlines()[-1])


def copiar_job(modelo, pasta, nome='job'):
    """Copia o job modelo (a pasta, ou o 'job' do dict de uma fixture) para pasta/nome."""
    destino = Path(pasta) / nome
    shutil.copytree(modelo['job'] if isinstance(modelo, dict) else modelo, destino)
    return destino


def pasta_de_job(pasta, *, estado=False):
    """Pasta de job minima: so o laudo que a tela le (a tela so faz o hash dele) e, com estado, o estado.json vazio."""
    j = Path(pasta) / 'job'
    (j / 'laudo').mkdir(parents=True)
    (j / 'laudo' / 'laudo.json').write_text('{"laudo": "sintetico"}', encoding='utf-8')
    if estado:
        (j / 'estado.json').write_text('{}', encoding='utf-8')
    return j


PASTA_TELA = RAIZ_PLUGIN / 'tela'


def limpar_rascunho(job):
    arq = job / tr.ARQUIVO
    if arq.exists():
        arq.unlink()


PACOTE = 'sugestoes/pacote-modelo.json'


PACOTE_SPECS = 'sugestoes/pacote-specs.json'


def pacote_specs_como_no_modo_c(job):
    ps = contratos.ler(job / PACOTE_SPECS, 'pacote-specs/1')
    ps.update(modo_dados='c', exposto={'textos': False}, folhas=[], alvos=[], trechos=[])
    contratos.gravar(job / PACOTE_SPECS, ps, 'pacote-specs/1')


def pacote_modelo_como_no_modo_c(job):
    p = contratos.ler(job / PACOTE, 'pacote-modelo/2')
    p.pop('fontes_usadas', None)
    p['documento'].pop('quadros', None)
    p['camadas'] = [{k: c[k] for k in ('layer_id', 'pai_id', 'tipo', 'situacao', 'regras', 'segredo_bloqueado')
                     if k in c} for c in p['camadas']]
    p.update(modo_dados='c', exposto={'metadados': False, 'textos': False, 'miniaturas': False}, miniaturas=[])
    p['contagens']['miniaturas'] = 0
    contratos.gravar(job / PACOTE, p, 'pacote-modelo/2')


def envelhecer_para_o_modo_c(job):
    """O job como a 0.22 o deixava no modo c: o estado com o modo e o teto, a escolha do DA em
    briefing/modo-dados.json, os dois pacotes fechados e sem a pasta das miniaturas."""
    estado = nucleo.ler_estado(job)
    nucleo.gravar_estado(job, dict(estado, modo_dados='c', teto_modo_dados='c'))
    arquivos.gravar_json_atomico(job / 'briefing' / 'modo-dados.json', {'origem': 'da', 'valor': 'c'})
    pacote_modelo_como_no_modo_c(job)
    pacote_specs_como_no_modo_c(job)
    shutil.rmtree(job / 'sugestoes' / 'miniaturas', ignore_errors=True)
    assert sinteticos.TEXTO_SINTETICO.encode('utf-8') not in (job / PACOTE).read_bytes()


# Limites que o plugin pediu ao integrador (pendencia). Enquanto nao estiverem em motor/fontes-de-limites.json,
# os testes usam uma copia do registro com eles; depois de aplicados, a fixture nao muda nada.
LIMITES_PROPOSTOS = [
    {'id': 'ambiente.python_versoes_aceitas', 'valor': ['3.14'], 'unidade': 'versão maior.menor do CPython',
     'fonte': {'arquivo': 'pesquisa/wf_ec5e3b89-c45-resultado.json',
               'secao': 'A24, dependências do extra composite; ambiente da pesquisa com Python 3.14.2'},
     'situacao': 'medido', 'efeito': 'reprova',
     'nota': 'Só o 3.14 foi testado e o lock só tem hashes cp314. As rodas do 3.12 e do 3.13 existem no PyPI, mas '
             'entram só com hashes no lock e regressão nessa versão.'},
    {'id': 'ambiente.trava_preparo_max_s', 'valor': 900, 'unidade': 'segundos de idade da trava do preparo',
     'fonte': {'arquivo': 'arquitetura-v1.md', 'secao': '3.6'}, 'situacao': 'a_calibrar', 'efeito': 'registra',
     'nota': 'Trava mais velha que 900 s é de um preparo que morreu. A skill doctor roda o preparo com o timeout '
             'de 600000 ms (600 s) da ferramenta Bash; os 300 s a mais cobrem o python que segue vivo depois do '
             'corte da ferramenta.'},
]


def pasta_com_estado(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / 'estado.json').write_text('{}', encoding='utf-8')
    return pasta
