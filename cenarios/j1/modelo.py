# -*- coding: utf-8 -*-
"""
Chamado j1: a análise de pedidos por estado, da Bianca.

Conta os pedidos por estado (uf_compra) e grava o resultado no object storage,
em saida/por_uf.json (balde chamados). Rode:

    make rodar f=chamados/j1.py
"""
import json

import pandas as pd

from liga import nuvem

# o arquivo so existe na maquina da Bianca: por isso o script quebra em qualquer
# outra maquina. Os dados ja estao no object storage, em entrada/pedidos.parquet.
caminho = "/home/bianca/Downloads/pedidos.parquet"
df = pd.read_parquet(caminho)

por_uf = df.groupby("uf_compra")["id_pedido"].count()
resultado = {uf: int(n) for uf, n in por_uf.items()}

nuvem.escrever_bytes(nuvem.CHAMADOS, "saida/por_uf.json",
                     json.dumps(resultado, ensure_ascii=False).encode("utf-8"))
print("gravei saida/por_uf.json:", resultado)
