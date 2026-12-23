# -*- coding: utf-8 -*-
"""
Cada etapa tem a sua celula «Sua vez» em branco. Roda sem Docker e sem
bibliotecas:

    python3 tests/test_sua_vez.py   (ou pytest)
"""
import ast
import glob
import json
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA = "# Sua vez"
EM_BRANCO = {2: ["sempre_ligada", "sob_demanda", "economia", "recomendacao", "justificativa"],
             3: ["sem_pii"], 5: ["plano"]}
SO_COMENTARIO = (1, 4)     # etapas em que o aluno escreve o codigo inteiro


def codigo(n):
    caminho, = glob.glob(os.path.join(RAIZ, "notebooks", "%02d_*.ipynb" % n))
    with open(caminho, encoding="utf-8") as fh:
        return ["".join(c["source"]) for c in json.load(fh)["cells"] if c["cell_type"] == "code"]


def vazio(no):
    if isinstance(no, ast.Dict):
        return all(vazio(v) for v in no.values)
    return isinstance(no, ast.Constant) and no.value in (None, "")


def test_toda_etapa_vem_em_branco():
    for n in range(1, 6):
        celulas = [f for f in codigo(n) if f.startswith(MARCA)]
        assert len(celulas) == 1, "etapa %d: esperava uma celula «Sua vez»" % n
        arvore = ast.parse(celulas[0])
        if n in SO_COMENTARIO:
            assert not arvore.body, "etapa %d: a «Sua vez» ja vem com codigo" % n
            assert not any("nuvem.escrever" in f for f in codigo(n)), "etapa %d: o notebook ja grava" % n
            continue
        valores = {a.targets[0].id: a.value for a in arvore.body
                   if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Name)}
        for nome in EM_BRANCO[n]:
            assert vazio(valores[nome]), "etapa %d: %s ja vem preenchido" % (n, nome)


if __name__ == "__main__":
    try:
        test_toda_etapa_vem_em_branco()
    except AssertionError as e:
        print("❌ %s" % e)
        sys.exit(1)
    print("✅ as 5 etapas vêm em branco")
