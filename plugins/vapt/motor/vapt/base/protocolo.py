# -*- coding: utf-8 -*-
"""O protocolo do processo filho: o que o pai e cada filho combinam e que nao muda de um filho para o outro.

So a biblioteca padrao no topo: o render e a cor importam este modulo, e o import dele nao pode puxar contratos nem
jsonschema.

  - CodigoFilho: o codigo de saida do filho. Todo filho usa o mesmo enum, mesmo o que nunca devolve RECUSADO;
  - LINHA_LIBERAR: a linha que o isolador escreve na entrada padrao do filho depois de confinar o processo;
  - ESQUEMA_SAIDA: o esquema da linha JSON que o filho escreve na saida padrao.
"""
import enum


class CodigoFilho(enum.IntEnum):
    OK = 0
    BUG = 1
    ARGUMENTOS = 2
    RECUSADO = 3
    MEMORIA = 4
    AUDITORIA = 5


LINHA_LIBERAR = b'iniciar\n'
ESQUEMA_SAIDA = 'filho/1'
