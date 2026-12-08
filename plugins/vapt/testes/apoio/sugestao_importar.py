# -*- coding: utf-8 -*-
"""O job e as sugestoes do importar."""
import hashlib
import json

from apoio.sugestao import camada
from apoio.sugestao import laudo
from vapt import contratos
from vapt.sugestao import pacote


OFERTA = 'Oferta Ficticia Coral'


NOME_GRUPO = 'Grupo Ficticio Marfim'


def estado_do_job():
    return {'esquema': 'estado/1', 'job_id': '0' * 32, 'criado_em': '2026-10-29T10:00:00-03:00',
            'atualizado_em': '2026-10-29T10:00:00-03:00', 'motor_versao': '0.1.0', 'entradas': {}, 'fases': {},
            'proxima': {'tipo': 'concluido', 'fase': None, 'o_que_fazer': 'nada'}}


def laudo_do_job(segredo=None):
    nome_logo = 'Logo Ficticio' if segredo is None else 'Logo %s' % segredo
    return laudo([camada(10, NOME_GRUPO, tipo='grupo'),
                  camada(11, 'Fundo Ficticio', pai_id=10),
                  camada(12, 'Titulo Ficticio', tipo='texto', texto=OFERTA, pai_id=10),
                  camada(13, nome_logo)])


def job(tmp_path, segredo=None):
    job = tmp_path / 'job'
    la = laudo_do_job(segredo)
    estado = estado_do_job()
    estado['entradas'] = {'entrada/kv.psd': {'sha256': la['origem']['sha256'], 'bytes': 1234,
                                             'congelada_em': '2026-10-29T10:00:00-03:00'}}
    contratos.gravar(job / 'estado.json', estado, 'estado/1')
    contratos.gravar(job / 'laudo' / 'laudo.json', la, 'laudo/1')
    pacote.refazer_pacotes(job)
    return job


def sha_pacote(job):
    return hashlib.sha256((job / 'sugestoes' / 'pacote-modelo.json').read_bytes()).hexdigest()


def sugestoes(job, itens, **extra):
    dados = {'esquema': 'sugestoes/1', 'pacote_sha256': sha_pacote(job), 'sugestoes': itens}
    dados.update(extra)
    return dados


def escrever(job, dados):
    arq = job / 'sugestoes' / 'sugestoes.json'
    arq.parent.mkdir(parents=True, exist_ok=True)
    texto = dados if isinstance(dados, str) else json.dumps(dados, ensure_ascii=False)
    arq.write_text(texto, encoding='utf-8')
    return arq


VALIDAS = [{'layer_id': 10, 'funcao': 'grafismo', 'alternativa': 'estrutura'},
           {'layer_id': 12, 'funcao': 'titulo', 'alternativa': 'texto_de_apoio'},
           {'layer_id': 13, 'funcao': 'logo_principal', 'alternativa': 'selo'}]


ARQ_VALIDADAS = ('sugestoes', 'sugestoes-validadas.json')
