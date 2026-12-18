# -*- coding: utf-8 -*-
"""A trilha: numero da etapa, nome e pasta do roteiro/notebook."""

ETAPAS = [
    (1, "O notebook fora da máquina", "01_dados_no_storage"),
    (2, "Que serviço usar",           "02_que_servico"),
    (3, "Privacidade",                "03_privacidade"),
    (4, "Implantação básica",         "04_implantacao"),
    (5, "A escolha",                  "05_a_escolha"),
]

# nome curto para a coluna do make status
CURTO = {0: "ambiente", 1: "dados no storage", 2: "que serviço",
         3: "privacidade", 4: "implantação", 5: "a escolha"}


def pasta(n):
    return "trilha/%s" % ETAPAS[n - 1][2]


def notebook(n):
    return "notebooks/%s.ipynb" % ETAPAS[n - 1][2]
