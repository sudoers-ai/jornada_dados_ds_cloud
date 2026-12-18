# -*- coding: utf-8 -*-
"""
O gerador dos dados da disciplina de Cloud para Data Science e IA.

A partir da familia 2027.1, os dados NAO sao mais inventados aqui: eles vem
do MOMENTO da Liga Sudoers (universo v1, semente 42), o MESMO universo de
todas as disciplinas. A FRAUDE, em especial, vem pronta do momento: cada
pedido ja traz `fraude` e `motivo_fraude` (os aneis de fraude do nucleo, a
troca de dispositivo e a geolocalizacao). O curso nao inventa mais a fraude.

  - liga_sudoers_gen.py    o gerador canonico (copia fiel, md5 c3dfeabc...).
                           Entrega pessoas, produtos, dispositivos, aneis e os
                           pedidos ja rotulados.
  - extensao_ds_cloud.py   le o universo e monta a VISAO ACHATADA desta
                           disciplina (uma linha por pedido, com os atributos
                           do antifraude). So peso_kg e forma_pagamento sao
                           sorteados aqui (nao existem no universo), com
                           semente propria. Nao altera nenhuma linha do momento.

Os dados saem IGUAIS em qualquer maquina (semente fixa), para a conferencia
ser a mesma para todos.

    python -m gerador.gerar_dados            escreve dados/pedidos.parquet
    python gerador/gerar_dados.py --saida X  escreve em X/pedidos.parquet
    from gerador.gerar_dados import gerar     devolve o DataFrame
"""
import argparse
import hashlib
import json
import os
import sys

import pandas as pd

_AQUI = os.path.dirname(os.path.abspath(__file__))
if _AQUI not in sys.path:
    sys.path.insert(0, _AQUI)

from liga_sudoers_gen import gerar_universo          # noqa: E402
from extensao_ds_cloud import estender, PESSOAIS      # noqa: E402

MOMENTO = "v1-padrao-2026-09"
SEMENTE = 42
N_PESSOAS = 500
N_PEDIDOS = 5000          # os 5.000 pedidos do momento v1

RAIZ = os.path.dirname(_AQUI)
DESTINO = os.path.join(RAIZ, "dados", "pedidos.parquet")

# a ordem das colunas da visao achatada (o dado cru, ainda com dado pessoal)
COLUNAS = ["id_pedido", "id_pessoa", "dt_venda", "nome", "cpf", "email", "telefone",
           "valor_total", "qtd_itens", "peso_kg", "forma_pagamento", "categoria_principal",
           "uf_compra", "is_dispositivo_novo", "is_fora_da_area",
           "qtd_outras_contas_no_dispositivo", "dias_de_cadastro", "qtd_pedidos_total",
           "is_fraude"]


def gerar():
    """Devolve o DataFrame dos pedidos, sempre igual (momento fixo, semente 42)."""
    universo = gerar_universo()                       # semente 42, 500 / 200 / 5000
    linhas = estender(universo)
    df = pd.DataFrame(linhas, columns=COLUNAS)
    df["dt_venda"] = pd.to_datetime(df["dt_venda"])
    return df.sort_values("id_pedido").reset_index(drop=True)


def resumo(df):
    """Contagens e somas que servem de prova de 'dados iguais em toda maquina'."""
    return {
        "linhas": int(len(df)),
        "pessoas": int(df["id_pessoa"].nunique()),
        "soma_valor_total": round(float(df["valor_total"].sum()), 2),
        "fraudes": int(df["is_fraude"].sum()),
        "sha256_csv": hashlib.sha256(
            df.to_csv(index=False).encode("utf-8")).hexdigest(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=os.path.join(RAIZ, "dados"))
    args = ap.parse_args()
    os.makedirs(args.saida, exist_ok=True)

    df = gerar()
    destino = os.path.join(args.saida, "pedidos.parquet")
    df.to_parquet(destino, index=False)

    with open(os.path.join(args.saida, "MOMENTO.json"), "w", encoding="utf-8") as f:
        json.dump({"momento": MOMENTO}, f, ensure_ascii=False, indent=2)
        f.write("\n")

    r = resumo(df)
    print("  escrito: %s  (momento %s: %d pedidos, %d pessoas, %d fraudes)"
          % (destino, MOMENTO, r["linhas"], r["pessoas"], r["fraudes"]))
    print("  soma valor_total: %.2f   sha256(csv): %s" % (r["soma_valor_total"], r["sha256_csv"][:16]))


if __name__ == "__main__":
    main()
