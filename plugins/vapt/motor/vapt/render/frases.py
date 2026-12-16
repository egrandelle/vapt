# -*- coding: utf-8 -*-
"""As frases dos formatos que ficam sem arte porque a familia deles nao esta confirmada.

Elas dizem o que o render fez. O comando render (vapt.render) e a tela (vapt.tela.tarefas) dizem o mesmo texto: a
tela reexpoe estes nomes. Os textos sao do motor, para o DA, sem comando nem nome de arquivo.

Este modulo so importa a biblioteca padrao."""
import re

# 03/12 (decisao do Duda): o render pula o formato de familia sem confirmacao (vapt.render.execucao.
# sem_familia_confirmada) e diz quais ficam sem arte e por que, na janela antes do render e no fim dele. A familia
# confirmada so chega a derivacao no "Salvar e seguir" (o "Confirmar família" grava so o rascunho), e a frase diz isso
# 0.38.0 (decisoes-v1.md, n 248 (5)): a frase em duas partes, o fato e o pedido. O fim do render com formato que
# mudou poe os fatos primeiro e o pedido uma vez so, no fim. SEM_ARTE (a janela antes do render, o comando e o fim
# do lote) e as duas juntas, como antes
SEM_ARTE_FATO = ('O formato {formatos} fica sem arte porque a família dele não está confirmada.',
                 'Os formatos {formatos} ficam sem arte porque não estão numa família confirmada.')
SEM_ARTE_PEDIDO = ('Confirme a família, clique em Salvar e seguir e peça o render de novo.',
                   'Confirme as famílias deles, clique em Salvar e seguir e peça o render de novo.')
SEM_ARTE = tuple('%s %s' % par for par in zip(SEM_ARTE_FATO, SEM_ARTE_PEDIDO))
# 0.38.0 (n 248 (6)) e 0.40.0 (n 250 (1) e (2)): a frase dos sem arte sem o pedido de render. E a forma que
# pedido_uma_vez monta quando outra frase depois dela pede o render, na parada e no Cancelar. Quando ela e o unico
# pedido da mensagem, fica inteira (SEM_ARTE): no problema geral, que so diz quem pede render, e no Cancelar so com o
# formato do meio. O motor nao usa esta constante; ela fica como referencia dos testes, que travam que a forma
# montada e igual a ela
SEM_ARTE_SEM_RENDER = ('Confirme a família e clique em Salvar e seguir.',
                       'Confirme as famílias deles e clique em Salvar e seguir.')
PEDE_O_RENDER = 'peça o render de novo'
# 0.40.0 (decisoes-v1.md, n 250 (2)): o pedido no fim de uma frase que diz o que fazer antes dele ("Volte à família,
# ajuste o texto e peça o render de novo.", "Confirme a família, clique em Salvar e seguir e peça o render de novo.").
# Sem o pedido, a frase fica com o que fazer: "Volte à família e ajuste o texto.", "Confirme a família e clique em
# Salvar e seguir."
PEDIDO_NO_FIM_DA_FRASE = re.compile(r', ([^,.]+) e %s\.' % PEDE_O_RENDER)
NADA_RENDERIZADO = 'Nada foi renderizado.'


def texto_sem_arte(nomes, partes=SEM_ARTE):
    """A frase dos formatos que ficam sem arte por estarem em familia sem confirmacao, ou None sem formato. partes:
    o par (um formato, varios) da frase, SEM_ARTE inteira ou uma das partes (0.38.0)."""
    nomes = [str(n) for n in nomes or []]
    if not nomes:
        return None
    return partes[0 if len(nomes) == 1 else 1].format(formatos=lista_de_nomes(nomes))


def pedido_uma_vez(texto):
    """0.40.0 (n 250 (2)): o pedido de render sai uma vez so na mensagem, na ultima frase que o traz. As frases de
    antes ficam so com o que ajustar (PEDIDO_NO_FIM_DA_FRASE). As que dizem quem "pede render de novo" sao afirmacao
    e nao mudam."""
    ultimo = texto.lower().rfind(PEDE_O_RENDER)
    return PEDIDO_NO_FIM_DA_FRASE.sub(lambda m: m.group(0) if m.end() > ultimo else ' e %s.' % m.group(1), texto)


def lista_de_nomes(nomes):
    """Os nomes numa frase: a, a e b, a, b e c."""
    return nomes[0] if len(nomes) == 1 else '%s e %s' % (', '.join(nomes[:-1]), nomes[-1])
