# -*- coding: utf-8 -*-
"""
As provas de cada etapa (1 a 5). Cada uma olha o ESTADO do ambiente - os
objetos nos baldes do object storage e a resposta da API - e nunca o que o
aluno digitou. Nenhuma delas muda nada.

    conferir_etapa(n) -> [(ok, texto), ...]     uma linha por item conferido
    conferiu(n)       -> True/False             todos os itens passaram?

A etapa 0 (ambiente) fica em liga/trilha.py, porque depende de coisas de
fora (o estado dos containers) que so o shell enxerga.
"""
import json
import math
import os
import re
import unicodedata

import numpy as np
import requests

from gerador.gerar_dados import N_PEDIDOS, PESSOAIS
from liga import modelo as mod
from liga import nuvem

API_URL = os.getenv("API_URL", "http://api:8000")

# as colunas do dado cru (liga-bruto): com dado pessoal
COLUNAS_BRUTO = ["id_pedido", "id_pessoa", "dt_venda", "nome", "cpf", "email", "telefone",
                 "valor_total", "qtd_itens", "peso_kg", "forma_pagamento", "categoria_principal",
                 "uf_compra", "is_dispositivo_novo", "is_fora_da_area",
                 "qtd_outras_contas_no_dispositivo", "dias_de_cadastro", "qtd_pedidos_total", "is_fraude"]

# ---- a conta de custo (etapa 2): as tarifas e as horas estao no roteiro ----
CUSTO_SEMPRE = 1296.00        # R$ 1,80/h x 720 h (24 h x 30 dias)
CUSTO_SOB_DEMANDA = 120.00    # R$ 3,00/h x 40 h de treino no mes
ECONOMIA = CUSTO_SEMPRE - CUSTO_SOB_DEMANDA

# ---- o plano (etapa 5): os requisitos que a Liga exige ----
ORCAMENTO_LIMITE = 500
ACESSO_MINIMO = {"minimo_necessario", "somente_leitura", "leitura",
                 "menor_privilegio", "principio_do_menor_privilegio",
                 "privilegio_minimo", "minimo_privilegio", "principio_do_privilegio_minimo"}
ACESSO_AMPLO = {"admin", "administrador", "total", "root", "tudo"}

CHAVE_BRUTO = "pedidos.parquet"
CHAVE_TRAB = "pedidos.parquet"
CHAVE_MODELO = "modelo.pkl"
CHAVE_CUSTO = "custo.json"
CHAVE_PLANO = "plano.json"


def _perto(a, b, tol=0.01):
    try:
        return abs(float(a) - float(b)) <= tol
    except (TypeError, ValueError):
        return False


def _norm(texto):
    """«Menor Privilégio» e «menor-privilegio» viram menor_privilegio."""
    sem = "".join(c for c in unicodedata.normalize("NFKD", str(texto).lower()) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "_", sem).strip("_")


def _numero(valor):
    """O numero (tambem se veio como texto), ou None se nao for um numero."""
    if isinstance(valor, bool):
        return None
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return None
    return numero if math.isfinite(numero) else None


# --------------------------------------------------------------- etapa 1
def etapa1():
    r = []
    if not nuvem.existe(nuvem.LIGA_BRUTO, CHAVE_BRUTO):
        r.append((False, "o balde %s ainda não tem %s: suba os dados da sua máquina para o "
                         "object storage (célula «Sua vez» de notebooks/01_dados_no_storage.ipynb)" % (nuvem.LIGA_BRUTO, CHAVE_BRUTO)))
        return r
    df = nuvem.ler_parquet(nuvem.LIGA_BRUTO, CHAVE_BRUTO)
    if len(df) != N_PEDIDOS:
        r.append((False, "%s/%s tem %d linhas; o esperado são %d pedidos (suba o arquivo inteiro)"
                         % (nuvem.LIGA_BRUTO, CHAVE_BRUTO, len(df), N_PEDIDOS)))
        return r
    faltam = [c for c in COLUNAS_BRUTO if c not in df.columns]
    if faltam:
        r.append((False, "faltam colunas no arquivo enviado: %s" % ", ".join(faltam)))
        return r
    r.append((True, "os %d pedidos da Liga estão no object storage: s3://%s/%s"
                    % (N_PEDIDOS, nuvem.LIGA_BRUTO, CHAVE_BRUTO)))
    r.append((True, "o arquivo tem as %d colunas do dado cru (ainda com dado pessoal: isso sai na etapa 3)"
                    % len(COLUNAS_BRUTO)))
    return r


# --------------------------------------------------------------- etapa 2
def etapa2():
    r = []
    if not nuvem.existe(nuvem.LAB_ENTREGAS, CHAVE_CUSTO):
        r.append((False, "falta a sua entrega s3://%s/%s: calcule o custo dos dois cenários e preencha "
                         "a célula «Sua vez» de notebooks/02_que_servico.ipynb" % (nuvem.LAB_ENTREGAS, CHAVE_CUSTO)))
        return r
    try:
        c = nuvem.ler_json(nuvem.LAB_ENTREGAS, CHAVE_CUSTO)
    except Exception as e:                           # noqa: BLE001
        r.append((False, "não consegui ler o %s como JSON: %s" % (CHAVE_CUSTO, e)))
        return r
    for chave, esperado in (("sempre_ligada", CUSTO_SEMPRE), ("sob_demanda", CUSTO_SOB_DEMANDA),
                            ("economia", ECONOMIA)):
        if chave not in c:
            r.append((False, "falta a chave '%s' no custo.json" % chave))
        elif not _perto(c[chave], esperado):
            r.append((False, "o valor de '%s' (%s) não bate com a conta do roteiro" % (chave, c[chave])))
        else:
            r.append((True, "'%s' confere: R$ %.2f" % (chave, esperado)))
    rec = str(c.get("recomendacao", "")).strip().lower()
    if rec not in ("sob_demanda", "sob demanda"):
        r.append((False, "a 'recomendacao' deve ser o cenário mais barato para este uso ('sempre_ligada' ou "
                         "'sob_demanda'): compare os dois custos"))
    else:
        r.append((True, "a recomendação é sob_demanda, o cenário mais barato"))
    just = str(c.get("justificativa", "")).strip()
    if len(just) < 20:
        r.append((False, "escreva a 'justificativa' (a sua vez): por que esse cenário, em uma ou duas frases"))
    else:
        r.append((True, "a justificativa está preenchida (a sua vez)"))
    return r


# --------------------------------------------------------------- etapa 3
def etapa3():
    r = []
    if not nuvem.existe(nuvem.LIGA_BRUTO, CHAVE_BRUTO):
        r.append((False, "o dado cru (%s/%s) ainda não está no storage: faça a etapa 1 primeiro"
                         % (nuvem.LIGA_BRUTO, CHAVE_BRUTO)))
        return r
    if not nuvem.existe(nuvem.LAB_TRABALHO, CHAVE_TRAB):
        r.append((False, "falta a versão sem dado pessoal em s3://%s/%s (célula «Sua vez» de "
                         "notebooks/03_privacidade.ipynb)"
                         % (nuvem.LAB_TRABALHO, CHAVE_TRAB)))
        return r
    bruto = nuvem.ler_parquet(nuvem.LIGA_BRUTO, CHAVE_BRUTO)
    trab = nuvem.ler_parquet(nuvem.LAB_TRABALHO, CHAVE_TRAB)
    presentes = [c for c in PESSOAIS if c in trab.columns]
    if presentes:
        r.append((False, "o balde de análise ainda tem dado pessoal: %s. Tire essas colunas antes de subir"
                         % ", ".join(presentes)))
    else:
        r.append((True, "nenhum dado pessoal no balde de análise (saíram: %s)" % ", ".join(PESSOAIS)))
    if len(trab) != len(bruto):
        r.append((False, "o balde de análise tem %d linhas e o cru tem %d: não perca nem invente pedidos"
                         % (len(trab), len(bruto))))
    else:
        r.append((True, "os %d pedidos continuam todos lá (só sem o dado pessoal)" % len(trab)))
    # o conteudo util (nao-pessoal) tem que bater com o cru
    for col, nome in (("valor_total", "soma de valor_total"), ("is_fraude", "total de fraudes")):
        if col in trab.columns and _perto(trab[col].sum(), bruto[col].sum(), tol=0.5):
            r.append((True, "%s bate com o dado cru" % nome))
        else:
            r.append((False, "%s não bate com o dado cru: mantenha os valores, só tire quem é a pessoa" % nome))
    return r


# --------------------------------------------------------------- etapa 4
def _api(rota, metodo="get", corpo=None):
    f = requests.get if metodo == "get" else requests.post
    return f("%s%s" % (API_URL, rota), json=corpo, timeout=20)


def etapa4():
    r = []
    if not nuvem.existe(nuvem.LAB_MODELOS, CHAVE_MODELO):
        r.append((False, "falta o modelo publicado em s3://%s/%s: treine e publique "
                         "(célula «Sua vez» de notebooks/04_implantacao.ipynb)"
                         % (nuvem.LAB_MODELOS, CHAVE_MODELO)))
        return r
    r.append((True, "o modelo está publicado no object storage: s3://%s/%s" % (nuvem.LAB_MODELOS, CHAVE_MODELO)))
    try:
        recarga = _api("/recarregar", "post")
        saude = _api("/health").json() if recarga.ok else None
    except Exception as e:                           # noqa: BLE001
        r.append((False, "a API não respondeu em %s: ela está no ar? (make status)" % API_URL))
        return r
    if saude is None:
        r.append((False, "a API não conseguiu carregar o modelo: o %s está vazio ou inválido. Publique de novo "
                         "(célula «Sua vez» de notebooks/04_implantacao.ipynb)" % CHAVE_MODELO))
        return r
    if not saude.get("modelo_carregado"):
        r.append((False, "a API está no ar mas sem modelo: chame POST /recarregar depois de publicar"))
        return r
    r.append((True, "a API está servindo o modelo atrás de um endereço (%s)" % API_URL))

    exemplo = json.load(open(os.path.join(nuvem.RAIZ, "api", "pedido_exemplo.json"), encoding="utf-8"))
    previsao = _api("/prever", "post", exemplo)
    if not previsao.ok:
        r.append((False, "a API carregou o %s, mas ele não é o modelo treinado: publique o que "
                         "liga.modelo.treinar devolve (célula «Sua vez» de notebooks/04_implantacao.ipynb)" % CHAVE_MODELO))
        return r
    resposta = previsao.json()
    probas_api = [n["probabilidade"] for n in resposta["resultados"]]
    # a resposta "do notebook": o mesmo treino, nos mesmos dados do balde de analise
    base = nuvem.ler_parquet(nuvem.LAB_TRABALHO, CHAVE_TRAB) if nuvem.existe(nuvem.LAB_TRABALHO, CHAVE_TRAB) \
        else nuvem.ler_parquet(nuvem.LIGA_BRUTO, CHAVE_BRUTO)
    referencia = mod.prever(mod.treinar(base), exemplo["pedidos"])
    if len(probas_api) == len(referencia) and np.allclose(probas_api, referencia, atol=1e-6):
        r.append((True, "a resposta da API é igual à do notebook (mesma probabilidade, até a 6ª casa)"))
    else:
        r.append((False, "a resposta da API não bate com a do notebook: o modelo publicado tem que ser "
                         "o mesmo que você treinou (liga.modelo.treinar)"))
    return r


# --------------------------------------------------------------- etapa 5
def etapa5():
    r = []
    if not nuvem.existe(nuvem.LAB_ENTREGAS, CHAVE_PLANO):
        r.append((False, "falta a sua entrega s3://%s/%s: preencha o plano na célula «Sua vez» "
                         "de notebooks/05_a_escolha.ipynb"
                         % (nuvem.LAB_ENTREGAS, CHAVE_PLANO)))
        return r
    try:
        p = nuvem.ler_json(nuvem.LAB_ENTREGAS, CHAVE_PLANO)
    except Exception as e:                           # noqa: BLE001
        r.append((False, "não consegui ler o %s como JSON: %s" % (CHAVE_PLANO, e)))
        return r
    for chave in ("armazenamento", "criptografia_repouso", "criptografia_transito",
                  "acesso", "orcamento_mensal", "retencao_dias", "justificativa"):
        if chave not in p:
            r.append((False, "falta a chave '%s' no plano.json" % chave))
        elif p[chave] is None or str(p[chave]).strip() == "":
            r.append((False, "a chave '%s' do plano.json está vazia: preencha na célula «Sua vez» de "
                             "notebooks/05_a_escolha.ipynb" % chave))
    if any(not ok for ok, _ in r):
        return r
    if p["criptografia_repouso"] is True and p["criptografia_transito"] is True:
        r.append((True, "criptografia em repouso e em trânsito: atendido"))
    else:
        r.append((False, "o requisito de segurança pede criptografia em repouso E em trânsito (as duas true)"))
    onde = _norm(p["armazenamento"]).split("_")
    if {"s3", "minio", "objeto", "objetos", "object", "bucket", "balde"} & set(onde):
        r.append((True, "o armazenamento é de objetos (S3): atendido"))
    else:
        r.append((False, "o 'armazenamento' não é o que a Liga exige: releia o requisito de armazenamento"))
    dias = _numero(p["retencao_dias"])
    if dias is not None and dias > 0 and dias.is_integer():
        r.append((True, "a retenção (%d dias) está definida" % dias))
    else:
        r.append((False, "a 'retencao_dias' tem que ser um número inteiro de dias, maior que zero"))
    acesso = _norm(p["acesso"])
    if acesso in ACESSO_AMPLO:
        r.append((False, "o acesso '%s' dá poder demais: a Liga pede o mínimo necessário" % acesso))
    elif acesso in ACESSO_MINIMO:
        r.append((True, "o acesso segue o mínimo necessário (menor privilégio): atendido"))
    else:
        r.append((False, "descreva o 'acesso' com o nome do princípio que o requisito de segurança pede"))
    orc = _numero(p["orcamento_mensal"])
    if orc is None or orc <= 0:
        r.append((False, "o 'orcamento_mensal' tem que ser um número maior que zero"))
    elif orc <= ORCAMENTO_LIMITE:
        r.append((True, "o orçamento (R$ %.2f) cabe no teto de R$ %d: atendido" % (orc, ORCAMENTO_LIMITE)))
    else:
        r.append((False, "o orçamento (R$ %.2f) passa do teto de R$ %d" % (orc, ORCAMENTO_LIMITE)))
    just = str(p.get("justificativa", "")).strip()
    if len(just) < 20:
        r.append((False, "escreva a 'justificativa' (a sua vez): por que esse plano, em uma ou duas frases"))
    else:
        r.append((True, "a justificativa está preenchida (a sua vez)"))
    return r


_ETAPAS = {1: etapa1, 2: etapa2, 3: etapa3, 4: etapa4, 5: etapa5}


def conferir_etapa(n):
    return _ETAPAS[n]()


def conferiu(n):
    """True se a etapa n esta completa (sem pendencias). Silencioso."""
    try:
        return all(ok for ok, _ in conferir_etapa(n))
    except Exception:                                # noqa: BLE001
        return False
