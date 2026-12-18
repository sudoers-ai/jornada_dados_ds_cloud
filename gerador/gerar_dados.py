# -*- coding: utf-8 -*-
"""
O gerador dos dados da Liga: os pedidos do e-commerce, com o cliente e o
rotulo de fraude. Tudo SINTETICO - nenhum dado e de pessoa de verdade.

Os dados saem IGUAIS em qualquer maquina:
  - semente fixa (SEMENTE), nada de aleatorio sem semente;
  - data de referencia fixa (REFERENCIA), nada de now() nem today();
  - nenhum download: o Faker gera os nomes, os CPFs e os e-mails offline.

    python -m gerador.gerar_dados          escreve dados/pedidos.parquet
    from gerador.gerar_dados import gerar   devolve o DataFrame

Rode duas vezes em maquinas diferentes: o arquivo e byte a byte o mesmo.
"""
import datetime
import hashlib
import os

import numpy as np
import pandas as pd
from faker import Faker

SEMENTE = 42
REFERENCIA = datetime.datetime(2026, 9, 1, 0, 0, 0)  # a "data de hoje" dos dados, FIXA
N_PEDIDOS = 4000
N_PESSOAS = 500

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DESTINO = os.path.join(RAIZ, "dados", "pedidos.parquet")

# A Liga entrega em SP, MG e RJ.
UFS = ["SP", "MG", "RJ"]
CATEGORIAS = ["Eletronicos", "Livros", "Moda", "Casa", "Beleza", "Mercado"]
PAGAMENTOS = ["pix", "cartao_credito", "cartao_debito", "boleto"]

# as colunas de dado pessoal (dado que identifica a pessoa): saem na etapa 3
PESSOAIS = ["nome", "cpf", "email", "telefone"]


def _pessoas(fake, rng):
    """Um cadastro por pessoa: dado pessoal + ha quanto tempo e cliente."""
    linhas = []
    for pid in range(1, N_PESSOAS + 1):
        nome = fake.name()
        usuario = (nome.split()[0] + "." + nome.split()[-1]).lower()
        usuario = usuario.encode("ascii", "ignore").decode("ascii")
        linhas.append({
            "id_pessoa": pid,
            "nome": nome,
            "cpf": fake.cpf(),
            "email": "%s%d@exemplo.com.br" % (usuario, pid),
            "telefone": fake.msisdn()[-11:],
            "uf_cadastro": UFS[int(rng.integers(0, len(UFS)))],
            "dias_de_cadastro": int(rng.integers(5, 1200)),
        })
    return pd.DataFrame(linhas).set_index("id_pessoa")


def gerar():
    """Devolve o DataFrame dos pedidos, sempre igual (semente e data fixas)."""
    fake = Faker("pt_BR")
    Faker.seed(SEMENTE)
    rng = np.random.default_rng(SEMENTE)
    pessoas = _pessoas(fake, rng)

    linhas = []
    for pedido in range(1, N_PEDIDOS + 1):
        pid = int(rng.integers(1, N_PESSOAS + 1))
        p = pessoas.loc[pid]
        dias_atras = int(rng.integers(0, 180))
        hora = int(rng.integers(0, 24))
        dt = REFERENCIA - datetime.timedelta(days=dias_atras, hours=hora)

        qtd_itens = int(rng.integers(1, 9))
        valor_total = round(float(rng.gamma(2.0, 180.0)) + 20.0, 2)
        peso_kg = round(float(rng.gamma(2.0, 1.2)), 2)
        # de vez em quando a balanca nao informa o peso (vira nulo)
        if rng.random() < 0.08:
            peso_kg = None
        uf_compra = UFS[int(rng.integers(0, len(UFS)))]
        is_fora_da_area = uf_compra not in UFS[:0] and rng.random() < 0.05
        is_uf_diferente = uf_compra != p["uf_cadastro"]
        is_dispositivo_novo = bool(rng.random() < 0.18)
        outras_contas = int(rng.integers(0, 2)) if not is_dispositivo_novo else int(rng.integers(0, 5))
        forma = PAGAMENTOS[int(rng.integers(0, len(PAGAMENTOS)))]
        categoria = CATEGORIAS[int(rng.integers(0, len(CATEGORIAS)))]
        qtd_pedidos_total = int(rng.integers(1, 40))

        # a regra da fraude (sintetica): valor alto, aparelho novo, madrugada,
        # muitas contas no mesmo aparelho e UF diferente do cadastro pesam mais.
        risco = (-3.2
                 + 1.1 * (valor_total > 900)
                 + 1.3 * is_dispositivo_novo
                 + 0.9 * (hora < 6)
                 + 0.5 * outras_contas
                 + 0.8 * is_uf_diferente
                 + 0.7 * (forma == "cartao_credito"))
        prob = 1.0 / (1.0 + np.exp(-risco))
        is_fraude = int(rng.random() < prob)

        linhas.append({
            "id_pedido": pedido,
            "id_pessoa": pid,
            "dt_venda": dt,
            "nome": p["nome"],
            "cpf": p["cpf"],
            "email": p["email"],
            "telefone": p["telefone"],
            "valor_total": valor_total,
            "qtd_itens": qtd_itens,
            "peso_kg": peso_kg,
            "forma_pagamento": forma,
            "categoria_principal": categoria,
            "uf_compra": uf_compra,
            "is_dispositivo_novo": is_dispositivo_novo,
            "is_fora_da_area": bool(is_fora_da_area),
            "qtd_outras_contas_no_dispositivo": outras_contas,
            "dias_de_cadastro": int(p["dias_de_cadastro"]),
            "qtd_pedidos_total": qtd_pedidos_total,
            "is_fraude": is_fraude,
        })
    df = pd.DataFrame(linhas)
    # ordem de colunas e de linhas estaveis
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
    df = gerar()
    os.makedirs(os.path.dirname(DESTINO), exist_ok=True)
    df.to_parquet(DESTINO, index=False)
    r = resumo(df)
    print("  escrito: dados/pedidos.parquet  (%d pedidos, %d pessoas, %d fraudes)"
          % (r["linhas"], r["pessoas"], r["fraudes"]))
    print("  soma valor_total: %.2f   sha256(csv): %s" % (r["soma_valor_total"], r["sha256_csv"][:16]))


if __name__ == "__main__":
    main()
