# -*- coding: utf-8 -*-
"""O espiao da medida das quebras."""

from vapt.chromium import navegador
from vapt.derivacao import medida_quebras as mm
from vapt.fontes import medicao


def espiao(monkeypatch):
    """Conta as aberturas do Chromium da medida e os textos de cada pagina de medida (o real continua medindo)."""
    real_conferir, real_montar = navegador.conferir, medicao.montar
    visto = {'chromium': 0, 'textos': []}

    def conferir(*a, **k):
        visto['chromium'] += 1
        return real_conferir(*a, **k)

    def montar(textos, *a, **k):
        visto['textos'].append(len(textos))
        return real_montar(textos, *a, **k)
    monkeypatch.setattr(mm.navegador, 'conferir', conferir)
    monkeypatch.setattr(mm.medicao, 'montar', montar)
    mm.limpar_cache()
    yield visto
    mm.limpar_cache()
