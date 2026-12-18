# -*- coding: utf-8 -*-
"""
Extensao do universo Liga Sudoers para a disciplina de Cloud para Data Science
e IA (ds_cloud).

O momento (universo v1, semente 42) entrega pessoas, produtos, dispositivos,
aneis de fraude e os pedidos JA ROTULADOS: cada pedido traz `fraude` e
`motivo_fraude` (dispositivo_compartilhado, troca_dispositivo, geolocalizacao).
A disciplina de Cloud nao inventa mais a fraude: ela VEM do momento.

Esta extensao monta a VISAO ACHATADA que o curso usa (uma linha por pedido,
com os atributos do antifraude), derivando tudo do momento de forma
deterministica. So duas colunas nao existem no universo e sao sorteadas aqui,
com semente propria (derivada de 42 e do nome da disciplina):

    peso_kg          peso informado pela balanca (as vezes nulo)
    forma_pagamento  pix, cartao_credito, cartao_debito ou boleto

Nenhuma linha do momento e alterada: tudo e lido e derivado.

Entrega a lista de pedidos com as colunas (a MESMA visao de sempre):

    id_pedido, id_pessoa, dt_venda, nome, cpf, email, telefone,
    valor_total, qtd_itens, peso_kg, forma_pagamento, categoria_principal,
    uf_compra, is_dispositivo_novo, is_fora_da_area,
    qtd_outras_contas_no_dispositivo, dias_de_cadastro, qtd_pedidos_total,
    is_fraude
"""
from __future__ import annotations

import random
from datetime import date

# semente propria: derivada da semente do universo (42) e do nome da disciplina
SEMENTE_EXTENSAO = 42 * 1000 + 303

HOJE = date(2026, 9, 1)                 # o "hoje" fixo do universo v1

# A Liga entrega em SP, MG e RJ; qualquer outra UF e "fora da area".
UFS_LEGITIMAS = ("SP", "MG", "RJ")

FORMAS = ["pix", "cartao_credito", "cartao_debito", "boleto"]
PESO_FORMA = [0.42, 0.30, 0.18, 0.10]
TAXA_SEM_PESO = 0.08                     # ~8% dos pedidos sem peso (balanca muda)

# as colunas de dado pessoal (dado que identifica a pessoa): saem na etapa 3
PESSOAIS = ["nome", "cpf", "email", "telefone"]


def _dias_de_cadastro(created_at_iso: str) -> int:
    d = date.fromisoformat(created_at_iso[:10])
    return (HOJE - d).days


def _categoria_dominante(itens) -> str:
    """A categoria do item de maior valor no pedido (empate: menor id_produto)."""
    melhor = max(itens, key=lambda it: (it["valor_total"], -it["id_produto"]))
    return melhor["categoria"]


def estender(u):
    """Recebe o Universo canonico e devolve a lista de pedidos achatados."""
    rng = random.Random(SEMENTE_EXTENSAO)

    pessoas = {p["id"]: p for p in u.pessoas}
    donos = {d["device_id"]: d["qtd_donos"] for d in u.dispositivos}

    # quantos pedidos cada pessoa fez no total (atributo do pedido)
    total_por_pessoa = {}
    for ped in u.pedidos:
        total_por_pessoa[ped["id_pessoa"]] = total_por_pessoa.get(ped["id_pessoa"], 0) + 1

    linhas = []
    for ped in sorted(u.pedidos, key=lambda p: p["id"]):
        p = pessoas[ped["id_pessoa"]]
        aud = ped["auditoria"]
        device_ped = aud["device_id"]
        uf = aud["uf"]

        # peso e forma: nao existem no universo, a extensao sorteia (semente propria)
        peso = None if rng.random() < TAXA_SEM_PESO else round(rng.gammavariate(2.0, 1.2), 2)
        forma = rng.choices(FORMAS, weights=PESO_FORMA, k=1)[0]

        # quantas OUTRAS contas usam o mesmo aparelho (anel de fraude -> varias)
        qtd_outras = max(int(donos.get(device_ped, 1)) - 1, 0)

        linhas.append({
            "id_pedido": ped["id"],
            "id_pessoa": ped["id_pessoa"],
            "dt_venda": ped["dt_venda"],
            "nome": p["nome"],
            "cpf": p["cpf"],
            "email": p["email"],
            "telefone": p["telefone"],
            "valor_total": round(float(ped["valor_total"]), 2),
            "qtd_itens": sum(int(it["qtde"]) for it in ped["itens"]),
            "peso_kg": peso,
            "forma_pagamento": forma,
            "categoria_principal": _categoria_dominante(ped["itens"]),
            "uf_compra": uf,
            "is_dispositivo_novo": bool(device_ped != p["device_id"]),
            "is_fora_da_area": bool(uf not in UFS_LEGITIMAS),
            "qtd_outras_contas_no_dispositivo": int(qtd_outras),
            "dias_de_cadastro": _dias_de_cadastro(p["created_at"]),
            "qtd_pedidos_total": int(total_por_pessoa[ped["id_pessoa"]]),
            "is_fraude": int(bool(ped["fraude"])),
        })
    return linhas
