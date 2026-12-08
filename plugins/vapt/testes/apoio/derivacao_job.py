# -*- coding: utf-8 -*-
"""O job de derivacao do PSD sintetico."""
import json


from apoio import derivacao as ap
from apoio import fontes as fap
from apoio import job as ajob
from apoio import render as rap
from vapt import contratos
from vapt.job import nucleo


FORMATOS = [ap.formato('mesma', 640, 320), ap.formato('perto', 400, 240), ap.formato('vertical', 160, 320)]


def job_der(tmp_path_factory):
    base = tmp_path_factory.mktemp('derivacao')
    fontes = base / 'origem-fontes'
    ajob.gravar(fontes, 'inventada.ttf', fap.fonte(ps=rap.FONTE))
    job = base / 'job'
    nucleo.criar(job, ap.psd_derivacao(base / 'origem' / 'kv.psd'), fontes=[fontes])
    r = nucleo.proxima(job, todas=True)
    assert r.codigo == 0, (r.situacao, r.linhas_humanas)
    laudo = contratos.ler(job / 'laudo' / 'laudo.json', 'laudo/1')
    b, ids = ap.briefing_do_job(laudo, FORMATOS)
    arq = base / 'fixture-m5.json'
    arq.write_text(json.dumps(b), encoding='utf-8')
    return {'job': job, 'base': base, 'fixture': arq, 'ids': ids}


def importar(job_der, python, job=None):
    return ajob.cli(python, 'briefing', 'importar', str(job_der['fixture']), '--teste', '--job',
                    str(job or job_der['job']))
