# -*- coding: utf-8 -*-
"""O job com a folha de tipos de arquivo."""
from apoio import lido as alid
from apoio import specs as sap
from vapt.tela import estado as te


SO_MEDIDA = 'Formato\n1080x1920\n300x600\n'


COM_TIPO = 'Formato;Tipos de arquivo\n1080x1920;JPG\n'


def job(tmp_path, texto):
    from vapt.specs import importar
    job = sap.job_com_folhas(tmp_path, {'portal/folha.csv': texto})
    importar.importar(job)
    alid.laudo_de_mentira(job)
    return job


def confirmar_tudo(job):
    """Confirma pela tela, em lote, os valores simples da folha (as medidas)."""
    ids = [x['valor_id'] for x in te.specs_pendentes(job) if x['em_lote']]
    if not ids:
        return
    s = alid.servidor(job)
    try:
        assert alid.ato(s, 'spec_valores', {'valor_ids': ids})[:2] == (200, 200)
    finally:
        s.parar()
