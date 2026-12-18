# -*- coding: utf-8 -*-
"""
Chamado j3: a exportação dos pedidos para o parceiro, da Bianca.

Serializa os pedidos e sobe para o object storage em export/pedidos.parquet. Rode:

    make rodar f=chamados/j3.py
"""
import pickle

from liga import nuvem

df = nuvem.ler_parquet(nuvem.CHAMADOS, "entrada/pedidos.parquet")

# o nome do objeto termina em .parquet, mas o conteudo esta sendo salvo em
# pickle: o parceiro usa read_parquet e nao consegue abrir.
dados = pickle.dumps(df)
nuvem.escrever_bytes(nuvem.CHAMADOS, "export/pedidos.parquet", dados)
print("subi export/pedidos.parquet")
