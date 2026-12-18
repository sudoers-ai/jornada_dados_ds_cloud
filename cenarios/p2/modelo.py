# -*- coding: utf-8 -*-
"""
Chamado p2: a lista de retencao do historico, da Bianca.

Monta mantidos (os recentes) e remover (os antigos). Rode:

    make rodar f=chamados/p2.py
"""
from liga import nuvem

PREFIXO = "historico/"
MANTER = 7

datas = sorted({k[len(PREFIXO):].split("/")[0]
                for k in nuvem.listar(nuvem.CHAMADOS, PREFIXO)})

# BUG: fica com os 7 PRIMEIROS da lista ordenada - que sao os mais ANTIGOS.
# A limpeza entao guarda os velhos e remove os recentes, e a conta nao cai.
mantidos = datas[:MANTER]
remover = [d for d in datas if d not in mantidos]

nuvem.escrever_json({"mantidos": mantidos, "remover": remover},
                    nuvem.CHAMADOS, "relatorio/retencao.json")
print("mantidos:", mantidos, "remover:", remover)
