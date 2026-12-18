# -*- coding: utf-8 -*-
"""
A conversa com o armazenamento de objetos (o object storage).

Aqui dentro roda o MinIO, mas o codigo e o MESMO que falaria com o Amazon S3:
a biblioteca `boto3`, um endereco (`endpoint`), uma chave de acesso e uma
chave secreta. Trocar o MinIO por um balde de verdade na AWS seria so trocar
essas quatro coisas - nenhuma linha de logica muda. E essa a ideia da nuvem
compativel com S3.

Nos notebooks:

    from liga import nuvem
    nuvem.escrever_parquet(df, "lab-trabalho", "pedidos.parquet")
    df = nuvem.ler_parquet("liga-bruto", "pedidos.parquet")
    nuvem.listar("lab-trabalho")
"""
import io
import json
import os

import boto3
import pandas as pd
from botocore.client import Config
from botocore.exceptions import ClientError

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, A, R, C, N, F = "\033[92m", "\033[93m", "\033[91m", "\033[90m", "\033[1m", "\033[0m"

# o endereco interno ao Docker; no .env o aluno nunca mexe nisto
ENDPOINT = os.getenv("AWS_ENDPOINT_URL", "http://minio:9000")

# os baldes (buckets) da disciplina
LIGA_BRUTO = "liga-bruto"      # o dado cru, como veio: ainda com dado pessoal
LAB_TRABALHO = "lab-trabalho"  # o balde de analise: so o que o time pode usar
LAB_MODELOS = "lab-modelos"    # os modelos treinados, prontos para servir
LAB_ENTREGAS = "lab-entregas"  # as entregas de decisao (custo, plano)
CHAMADOS = "chamados"          # os chamados do dia a dia
BUCKETS = [LIGA_BRUTO, LAB_TRABALHO, LAB_MODELOS, LAB_ENTREGAS, CHAMADOS]

_CLIENTE = None


def cliente():
    """O cliente S3 (o mesmo objeto boto3 que falaria com a AWS)."""
    global _CLIENTE
    if _CLIENTE is None:
        _CLIENTE = boto3.client(
            "s3",
            endpoint_url=ENDPOINT,
            aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "sudoers"),
            aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "sudoers-liga-123"),
            region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
            config=Config(signature_version="s3v4", retries={"max_attempts": 2}),
        )
    return _CLIENTE


def criar_buckets():
    """Cria os baldes da disciplina (se ja existem, nao faz nada)."""
    s3 = cliente()
    existentes = {b["Name"] for b in s3.list_buckets().get("Buckets", [])}
    for b in BUCKETS:
        if b not in existentes:
            s3.create_bucket(Bucket=b)


def existe(bucket, chave):
    try:
        cliente().head_object(Bucket=bucket, Key=chave)
        return True
    except ClientError:
        return False


def tamanho(bucket, chave):
    """O tamanho do objeto em bytes, ou None se ele nao existe."""
    try:
        return cliente().head_object(Bucket=bucket, Key=chave)["ContentLength"]
    except ClientError:
        return None


def listar(bucket, prefixo=""):
    """As chaves do balde (com o prefixo, se dado)."""
    paginador = cliente().get_paginator("list_objects_v2")
    chaves = []
    for pagina in paginador.paginate(Bucket=bucket, Prefix=prefixo):
        chaves += [o["Key"] for o in pagina.get("Contents", [])]
    return chaves


def ler_bytes(bucket, chave):
    return cliente().get_object(Bucket=bucket, Key=chave)["Body"].read()


def escrever_bytes(bucket, chave, dados):
    cliente().put_object(Bucket=bucket, Key=chave, Body=dados)


def ler_parquet(bucket, chave):
    return pd.read_parquet(io.BytesIO(ler_bytes(bucket, chave)))


def escrever_parquet(df, bucket, chave):
    buf = io.BytesIO()
    df.to_parquet(buf, index=False)
    # o seek(0) e o detalhe que muita gente esquece: sem ele, o objeto sobe vazio
    buf.seek(0)
    escrever_bytes(bucket, chave, buf.getvalue())


def ler_csv(bucket, chave):
    return pd.read_csv(io.BytesIO(ler_bytes(bucket, chave)))


def escrever_csv(df, bucket, chave):
    escrever_bytes(bucket, chave, df.to_csv(index=False).encode("utf-8"))


def ler_json(bucket, chave):
    return json.loads(ler_bytes(bucket, chave).decode("utf-8"))


def escrever_json(obj, bucket, chave):
    escrever_bytes(bucket, chave, (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def apagar(bucket, chave):
    cliente().delete_object(Bucket=bucket, Key=chave)


def apagar_tudo(bucket, prefixo=""):
    """Esvazia um balde (ou um prefixo). Usado pelo desfazer dos chamados."""
    chaves = listar(bucket, prefixo)
    for c in chaves:
        cliente().delete_object(Bucket=bucket, Key=c)
    return len(chaves)
