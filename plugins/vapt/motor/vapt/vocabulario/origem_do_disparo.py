# -*- coding: utf-8 -*-
# Dono da origem e do meio do Disparo (decisão 232): quem disparou um ato e por onde.
#
# Importe com o apelido fixo (from vapt.vocabulario import origem_do_disparo as vori) ou as constantes pelo nome.
ORIGEM_DA = 'da'
ORIGEM_FIXTURE = 'fixture_de_teste'
ORIGENS = (ORIGEM_DA, ORIGEM_FIXTURE)

MEIO_TERMINAL = 'terminal'
MEIO_TELA = 'tela'
MEIO_MEDICAO = 'medicao'
MEIO_IMPORTAR_TESTE = 'importar_teste'


def disparo_de_teste(por):
    # o registro saiu do modo de teste da tela; o de antes da origem gravada conta como do DA
    return por.get('meio') == MEIO_MEDICAO or por.get('origem', ORIGEM_DA) != ORIGEM_DA
