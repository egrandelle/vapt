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
    Regra('largura', 'pela largura', 'Acompanha a largura da peça.'),
    Regra('altura', 'pela altura', 'Acompanha a altura da peça.'),
    Regra('lado_curto', 'pelo lado menor', 'Acompanha o lado menor da peça.'),
    Regra('lado_longo', 'pelo lado maior', 'Acompanha o lado maior da peça.'),
    Regra('raiz_area', 'pela área', 'Acompanha a área da peça.'),
    Regra('constante', 'tamanho fixo', 'Fica sempre do mesmo tamanho.'),
    Regra('contain', 'cabe inteiro na peça', 'Cabe inteiro na peça, sem corte.'),
    Regra('cover', 'cobre a peça inteira', 'Cobre a peça inteira e pode ser cortado.'),
)

IDS = tuple(r.id for r in REGRAS)
ROTULO = {r.id: r.rotulo for r in REGRAS}
TEXTO = {r.id: r.texto for r in REGRAS}
