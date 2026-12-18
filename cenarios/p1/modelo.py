# -*- coding: utf-8 -*-
"""
Chamado p1: a conta das horas da máquina sob demanda, da Teresa.

Soma as horas de uso a partir do registro de sessões e grava o custo. Rode:

    make rodar f=chamados/p1.py
"""
import pandas as pd

from liga import nuvem

TARIFA = 3.00

df = nuvem.ler_csv(nuvem.CHAMADOS, "uso/sessoes.csv")
inicio = pd.to_datetime(df["inicio"])
fim = pd.to_datetime(df["fim"])

# conta a duracao de cada sessao... mas so quando comeca e termina no mesmo dia.
# as sessoes que viram o dia caem fora - e e justo a mais cara.
mesmo_dia = inicio.dt.date == fim.dt.date
horas = float((fim[mesmo_dia] - inicio[mesmo_dia]).dt.total_seconds().sum() / 3600.0)

resultado = {"total_horas": round(horas, 2), "custo_total": round(horas * TARIFA, 2)}
nuvem.escrever_json(resultado, nuvem.CHAMADOS, "relatorio/custo_maquina.json")
print("custo do mes:", resultado)
