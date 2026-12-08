# -*- coding: utf-8 -*-
"""Fixtures dos roteiros de ponta a ponta."""
import pytest


@pytest.fixture
def medida_limpa():
    """O cache da medida da quebra (por processo) vazio na entrada e na saida: o roteiro mede do zero e nao deixa a
    medida dele pronta para o teste seguinte (a previa de test_quebra_na_tela espera ver a remedicao)."""
    from vapt.derivacao import medida_quebras
    medida_quebras.limpar_cache()
    yield
    medida_quebras.limpar_cache()
