# -*- coding: utf-8 -*-
# Dono dos tipos de arquivo da entrega (decisão 232).
#
# Importe com o apelido fixo: from vapt.vocabulario import tipos_de_arquivo as vtip.
# A ordem de TIPOS decide a ordem gravada.
JPG = 'jpg'
PNG = 'png'
TIPOS = (JPG, PNG)

MIME = {JPG: 'image/jpeg', PNG: 'image/png'}
# o nome na tela e nas confirmações
NA_TELA = {JPG: 'JPEG', PNG: 'PNG'}
# o nome no texto gravado do valor de spec que vem da tela; entra na impressão da confirmação e por isso não muda
NA_FOLHA = {JPG: 'JPG', PNG: 'PNG'}
# as escolhas que a tela oferece, na ordem dos botões
COMBINACOES = ((JPG,), (PNG,), (JPG, PNG))
