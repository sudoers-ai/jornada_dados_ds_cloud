# -*- coding: utf-8 -*-
"""
O modelo de antifraude da disciplina: simples e FIXO. O foco do curso nao e
achar o melhor modelo, e sim coloca-lo na nuvem - guardar no object storage e
servir atras de um endereco (a API).

A MESMA funcao de tipos (`arrumar`) e o MESMO treino valem no notebook, na
hora de treinar, e na API, na hora de prever. E isso que garante que "a
resposta da API e igual a do notebook".
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROTULO = "is_fraude"
NUMERICAS = ["valor_total", "qtd_itens", "peso_kg", "qtd_outras_contas_no_dispositivo",
             "dias_de_cadastro", "qtd_pedidos_total"]
BOOLEANAS = ["is_dispositivo_novo", "is_fora_da_area"]
CATEGORICAS = ["forma_pagamento", "categoria_principal", "uf_compra"]
COLUNAS = NUMERICAS + BOOLEANAS + CATEGORICAS

SEMENTE = 0  # o treino e deterministico: duas vezes, o mesmo modelo


def arrumar(df):
    """Deixa os tipos como o scikit-learn espera (numeros float, textos com NaN)."""
    df = df.reindex(columns=COLUNAS).copy()
    for c in NUMERICAS + BOOLEANAS:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(float)
    for c in CATEGORICAS:
        df[c] = df[c].astype(object).where(df[c].notna(), np.nan)
    return df


def novo_modelo():
    return make_pipeline(
        ColumnTransformer([
            ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()),
             NUMERICAS + BOOLEANAS),
            ("cat", make_pipeline(SimpleImputer(strategy="constant", fill_value="desconhecido"),
                                  OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
             CATEGORICAS),
        ]),
        LogisticRegression(max_iter=2000, random_state=SEMENTE),
    )


def treinar(df):
    """Treina o modelo nos pedidos (com a coluna is_fraude). Deterministico."""
    X = arrumar(df)
    y = df[ROTULO].astype(int).to_numpy()
    return novo_modelo().fit(X, y)


def prever(modelo, pedidos):
    """A probabilidade de fraude de cada pedido (lista de dicts ou DataFrame)."""
    df = pd.DataFrame(pedidos) if not isinstance(pedidos, pd.DataFrame) else pedidos
    return modelo.predict_proba(arrumar(df))[:, 1]
