# -*- coding: utf-8 -*-
"""
Chamado j2: o relatório de vendas por categoria, da Bianca.

Soma o valor_total por categoria e sobe para o object storage. Rode:

    make rodar f=chamados/j2.py
"""
import datetime

from liga import nuvem

df = nuvem.ler_parquet(nuvem.CHAMADOS, "entrada/pedidos.parquet")
vendas = (df.groupby("categoria_principal")["valor_total"].sum()
            .round(2).reset_index())

# o painel procura sempre em relatorios/vendas.csv, mas a chave abaixo muda todo
# dia: por isso o arquivo "some" do lugar onde o painel olha.
chave = "relatorios/vendas-%s.csv" % datetime.date.today().isoformat()
nuvem.escrever_csv(vendas, nuvem.CHAMADOS, chave)
print("subi o relatório em", chave)
