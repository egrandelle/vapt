# -*- coding: utf-8 -*-
# Dono das regras de escala (decisão 232): id, rótulo curto e o texto que explica a regra ao DA.
#
# Importe com o apelido fixo: from vapt.vocabulario import regras_de_escala as vreg.
from typing import NamedTuple


class Regra(NamedTuple):
    id: str
    rotulo: str  # o nome curto, nos botões e nas frases do histórico de mudanças
    texto: str  # o que a regra faz, em palavras de designer


REGRAS = (
    Regra('largura', 'pela largura', 'Acompanha a largura. Fica pequeno nos formatos estreitos e grande nos largos.'),
    Regra('altura', 'pela altura', 'Acompanha a altura. Fica pequeno nos formatos baixos e grande nos altos.'),
    Regra('lado_curto', 'pelo lado menor',
          'Acompanha o lado menor. Nos formatos compridos, deitados ou em pé, não cresce demais.'),
    Regra('lado_longo', 'pelo lado maior',
          'Acompanha o lado maior. Nos formatos compridos, deitados ou em pé, cresce junto.'),
    Regra('raiz_area', 'pela área',
          'Acompanha o tamanho geral da peça. Cresce nas peças maiores e diminui nas menores.'),
    Regra('constante', 'tamanho fixo', 'Fica do mesmo tamanho do KV.'),
    Regra('contain', 'cabe inteiro na peça',
          'Muda de tamanho como se o KV inteiro coubesse na peça. '
          'Quanto mais a proporção da peça muda em relação à do KV, menor ele fica.'),
    Regra('cover', 'cobre a peça inteira',
          'Muda de tamanho como se o KV inteiro cobrisse a peça. '
          'Quanto mais a proporção da peça muda em relação à do KV, maior ele fica. '
          'Só o que encosta na borda do KV passa da borda.'),
)

IDS = tuple(r.id for r in REGRAS)
ROTULO = {r.id: r.rotulo for r in REGRAS}
TEXTO = {r.id: r.texto for r in REGRAS}
