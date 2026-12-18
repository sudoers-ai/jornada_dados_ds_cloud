# -*- coding: utf-8 -*-
"""
Chamado p2: a limpeza do histórico, da Elisa.

Mantém os retratos mais recentes e apaga os mais antigos. Rode:

    make rodar f=chamados/p2.py
"""
from liga import nuvem

PREFIXO = "historico/"
MANTER = 7

datas = sorted({k[len(PREFIXO):].split("/")[0]
                for k in nuvem.listar(nuvem.CHAMADOS, PREFIXO)})

# BUG: fica com os 7 PRIMEIROS da lista ordenada - que sao os mais ANTIGOS.
# Assim apaga os retratos recentes e deixa os velhos (a conta nao cai).
manter = datas[:MANTER]
remover = [d for d in datas if d not in manter]
for d in remover:
    nuvem.apagar(nuvem.CHAMADOS, "%s%s/dados.parquet" % (PREFIXO, d))

nuvem.escrever_json({"mantidos": manter, "removidos": len(remover)},
                    nuvem.CHAMADOS, "relatorio/retencao.json")
print("mantidos:", manter, "removidos:", len(remover))
