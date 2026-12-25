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


def de_teste(registro, chave='origem', sem_origem=None):
    # o registro veio do modo de teste da tela: a origem gravada em registro[chave] nao e a do DA. sem_origem e o que
    # vale quando a chave falta: None conta o registro como de teste, ORIGEM_DA como do DA. Cada lugar escolhe pelo
    # que o seu esquema deixa faltar. O meio nao entra aqui (so em disparo_de_teste)
    return registro.get(chave, sem_origem) != ORIGEM_DA


def disparo_de_teste(por):
    # o registro saiu do modo de teste da tela; o que nao tem a origem gravada conta como do DA
    return por.get('meio') == MEIO_MEDICAO or de_teste(por, sem_origem=ORIGEM_DA)
