# -*- coding: utf-8 -*-
"""
Chamado p3: o monitor de orçamento, da Rafaela.

Projeta o gasto do mês e acende o alerta se passar do teto. Rode:

    make rodar f=chamados/p3.py
"""
from liga import nuvem

DIAS_NO_MES = 30
ORCAMENTO = 500.0

df = nuvem.ler_csv(nuvem.CHAMADOS, "consumo/diario.csv")
gasto = round(float(df["gasto"].sum()), 2)

# BUG: divide o gasto pelos 30 dias do mes, mas so temos dados de parte do mes.
# A media diaria sai baixa demais e a projecao nunca chega ao teto.
media_diaria = gasto / DIAS_NO_MES
projecao = round(media_diaria * DIAS_NO_MES, 2)

resultado = {"gasto_ate_agora": gasto, "projecao_mensal": projecao,
             "estoura_orcamento": projecao > ORCAMENTO}
nuvem.escrever_json(resultado, nuvem.CHAMADOS, "relatorio/projecao.json")
print("projecao:", resultado)
