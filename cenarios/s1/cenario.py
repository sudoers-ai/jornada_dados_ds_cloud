# -*- coding: utf-8 -*-
"""s1: alguem copiou dado pessoal (CPF etc.) para varios objetos da pasta do time."""
import os
import re

import pandas as pd

from liga import nuvem
from liga.cenarios import Recusa

PREFIXO = "time/"
PARQUET = "time/analise/pedidos.parquet"
CLIENTES = "time/exports/clientes.csv"
NOTA = "time/notas/amostra.json"
CATEGORIA = "time/analise/por_categoria.csv"
LEIAME = "time/leiame.txt"
PESSOAIS = ["nome", "cpf", "email", "telefone"]
CPF = re.compile(r"\d{3}\.\d{3}\.\d{3}-\d{2}")


def _dados():
    local = os.path.join(nuvem.RAIZ, "dados", "pedidos.parquet")
    if not os.path.isfile(local):
        raise Recusa("os dados da Liga não foram gerados: rode no terminal: make carregar")
    return pd.read_parquet(local)


def abrir():
    nuvem.criar_buckets()
    df = _dados()
    # 1) o parquet de analise, ainda com as colunas pessoais
    nuvem.escrever_parquet(df, nuvem.CHAMADOS, PARQUET)
    # 2) uma lista de clientes com CPF, mais colunas que o time usa (sem ser pessoa)
    cli = (df[["id_pessoa", "cpf", "dias_de_cadastro"]]
           .drop_duplicates("id_pessoa").sort_values("id_pessoa").reset_index(drop=True))
    nuvem.escrever_csv(cli, nuvem.CHAMADOS, CLIENTES)
    # 3) uma nota com CPF embutido num campo
    nota = {"titulo": "amostra para revisao", "responsavel_cpf": str(df["cpf"].iloc[0]),
            "total_pedidos": int(len(df))}
    nuvem.escrever_json(nota, nuvem.CHAMADOS, NOTA)
    # objetos SEM dado pessoal, que tem que continuar como estao
    cat = df.groupby("categoria_principal")["valor_total"].sum().round(2).reset_index()
    nuvem.escrever_csv(cat, nuvem.CHAMADOS, CATEGORIA)
    nuvem.escrever_bytes(nuvem.CHAMADOS, LEIAME,
                         "Pasta de trabalho do time. Nao guardar dado pessoal aqui.\n".encode("utf-8"))


def desfazer():
    nuvem.apagar_tudo(nuvem.CHAMADOS)


def conferir(aberto_em):
    r = []
    if not nuvem.existe(nuvem.CHAMADOS, CATEGORIA):
        raise Recusa("a pasta do time sumiu do balde chamados: abra o chamado de novo (make cenario c=s1)")
    df = _dados()
    # 1) o parquet de analise: sem coluna pessoal, mesmas linhas e valores
    if not nuvem.existe(nuvem.CHAMADOS, PARQUET):
        r.append((False, "time/analise/pedidos.parquet sumiu: o conteúdo de trabalho tinha que continuar"))
    else:
        try:
            p = nuvem.ler_parquet(nuvem.CHAMADOS, PARQUET)
            achou = [c for c in PESSOAIS if c in p.columns]
            if achou:
                r.append((False, "time/analise/pedidos.parquet ainda tem dado pessoal: coluna(s) %s"
                                 % ", ".join(achou)))
            elif len(p) != len(df):
                r.append((False, "time/analise/pedidos.parquet tem %d linhas; o esperado são %d (não perca pedidos)"
                                 % (len(p), len(df))))
            elif abs(float(p["valor_total"].sum()) - float(df["valor_total"].sum())) > 0.5:
                r.append((False, "time/analise/pedidos.parquet perdeu valor: a soma de valor_total não bate"))
            else:
                r.append((True, "time/analise/pedidos.parquet: sem dado pessoal, com todos os pedidos e valores"))
        except Exception:                            # noqa: BLE001
            r.append((False, "time/analise/pedidos.parquet não abre como parquet"))
    # 2) a lista de clientes: sem CPF, com id_pessoa e dias_de_cadastro
    if not nuvem.existe(nuvem.CHAMADOS, CLIENTES):
        r.append((False, "time/exports/clientes.csv sumiu: o conteúdo não-pessoal "
                         "(id_pessoa, dias_de_cadastro) tinha que continuar"))
    else:
        cli = nuvem.ler_csv(nuvem.CHAMADOS, CLIENTES)
        achou = [c for c in PESSOAIS if c in cli.columns]
        if achou:
            r.append((False, "time/exports/clientes.csv ainda tem dado pessoal: coluna(s) %s" % ", ".join(achou)))
        elif "id_pessoa" not in cli.columns or "dias_de_cadastro" not in cli.columns:
            r.append((False, "time/exports/clientes.csv perdeu colunas de trabalho (id_pessoa, dias_de_cadastro)"))
        elif cli["id_pessoa"].nunique() != df["id_pessoa"].nunique():
            r.append((False, "time/exports/clientes.csv perdeu clientes: esperados %d id_pessoa"
                             % df["id_pessoa"].nunique()))
        else:
            r.append((True, "time/exports/clientes.csv: sem CPF, com id_pessoa e dias_de_cadastro"))
    # 3) a nota: sem CPF, com o resto
    if not nuvem.existe(nuvem.CHAMADOS, NOTA):
        r.append((False, "time/notas/amostra.json sumiu: o conteúdo não-pessoal tinha que continuar"))
    else:
        try:
            nota = nuvem.ler_json(nuvem.CHAMADOS, NOTA)
        except Exception:                            # noqa: BLE001
            nota = {}
        if CPF.search(str(nota)):
            r.append((False, "time/notas/amostra.json ainda tem um CPF num campo"))
        elif nota.get("total_pedidos") != int(len(df)):
            r.append((False, "time/notas/amostra.json perdeu o conteúdo (total_pedidos)"))
        else:
            r.append((True, "time/notas/amostra.json: sem CPF, com o resto da nota"))
    # 4) a prova: varrer TODA a pasta do time atras de CPF
    vazou = []
    chaves = nuvem.listar(nuvem.CHAMADOS, PREFIXO)
    for k in chaves:
        try:
            texto = nuvem.ler_bytes(nuvem.CHAMADOS, k).decode("latin-1", "ignore")
        except Exception:                            # noqa: BLE001
            continue
        if CPF.search(texto):
            vazou.append(k)
    if vazou:
        r.append((False, "a varredura ainda acha CPF em: %s" % ", ".join(sorted(vazou))))
    else:
        r.append((True, "varri os %d objetos de time/: nenhuma cópia de CPF sobrou" % len(chaves)))
    return r
