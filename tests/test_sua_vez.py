# -*- coding: utf-8 -*-
"""
Cada etapa tem a sua celula «Sua vez» em branco. Roda sem Docker e sem
bibliotecas:

    python3 tests/test_sua_vez.py   (ou pytest)
"""
import ast
import contextlib
import glob
import importlib
import importlib.util
import io
import json
import os
import re
import sys
import types
from unittest import mock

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



def ler(*partes):
    with open(os.path.join(RAIZ, *partes), encoding="utf-8") as fh:
        return fh.read()


def conferencia():
    """liga.conferir sem bibliotecas e sem storage (tudo de mentira)."""
    pacote = types.ModuleType("liga")
    pacote.__path__ = [os.path.join(RAIZ, "liga")]
    nuvem, falso = mock.MagicMock(RAIZ=RAIZ), mock.MagicMock()
    pacote.nuvem, pacote.modelo = nuvem, falso
    modulos = {"liga": pacote, "liga.nuvem": nuvem, "liga.modelo": falso, "numpy": falso,
               "requests": falso, "gerador": falso, "gerador.gerar_dados": falso}
    with mock.patch.dict(sys.modules, modulos):
        sys.modules.pop("liga.conferir", None)
        return importlib.import_module("liga.conferir"), nuvem


PLANO = {"armazenamento": "objeto_s3", "criptografia_repouso": True, "criptografia_transito": True,
         "acesso": "minimo_necessario", "orcamento_mensal": 180, "retencao_dias": 365,
         "justificativa": "porque atende os tres eixos pedidos"}


def passa(**troca):
    conferir, nuvem = conferencia()
    nuvem.ler_json.return_value = dict(PLANO, **troca)
    return all(ok for ok, _ in conferir.etapa5())


def test_o_menor_privilegio_vale_escrito_de_varios_jeitos():
    for acesso in ("menor_privilegio", "Menor Privilégio", "principio-do-menor-privilegio",
                   "Princípio do menor privilégio", "minimo_necessario", "Somente leitura",
                   "privilégio mínimo", "mínimo privilégio"):
        assert passa(acesso=acesso), acesso
    for acesso in ("admin", "Root", "qualquer_coisa"):
        assert not passa(acesso=acesso), acesso


def test_o_plano_confere_armazenamento_retencao_e_orcamento():
    for onde in ("objeto_s3", "S3", "Amazon S3", "object storage", "armazenamento de objetos",
                 "AWS/S3", "objetos (S3)", "bucket"):
        assert passa(armazenamento=onde), onde
    for troca in ({"armazenamento": "planilha"}, {"armazenamento": "disco local"}, {"retencao_dias": "abc"},
                  {"retencao_dias": 0}, {"retencao_dias": -3}, {"retencao_dias": 1.5},
                  {"retencao_dias": True}, {"orcamento_mensal": -10}, {"orcamento_mensal": 0},
                  {"orcamento_mensal": True}, {"orcamento_mensal": 501}):
        assert not passa(**troca), troca


def test_etapa4_diz_que_o_modelo_publicado_esta_vazio():
    conferir, nuvem = conferencia()
    nuvem.existe.return_value = True
    conferir._api = lambda rota, *a, **k: mock.MagicMock(ok=rota != "/recarregar")
    linhas = conferir.etapa4()
    assert not linhas[-1][0] and "vazio ou inválido" in linhas[-1][1], linhas[-1]


def test_etapa4_diz_que_o_objeto_publicado_nao_e_o_modelo():
    conferir, nuvem = conferencia()
    nuvem.existe.return_value = True
    conferir._api = lambda rota, *a, **k: mock.MagicMock(ok=rota != "/prever")
    linhas = conferir.etapa4()
    assert not linhas[-1][0] and "não é o modelo treinado" in linhas[-1][1], linhas[-1]


def test_o_notebook_4_nao_quebra_com_modelo_invalido():
    celula = [f for f in codigo(4) if '"/recarregar"' in f][0]
    resposta = mock.MagicMock(ok=False, status_code=500)
    resposta.json.side_effect = ValueError("nao e JSON")
    requests = mock.MagicMock()
    requests.post.return_value = resposta
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        exec(celula, {"requests": requests, "json": json, "os": os, "API_URL": "http://api",
                      "nuvem": mock.MagicMock(RAIZ=RAIZ)})
    assert "vazio ou inválido" in saida.getvalue()


def test_com_solucao_sem_as_celulas_falha_antes_de_mexer_em_nada():
    """make testar-com-solucao passa --com-solucao: sem a solucao no clone, sai com erro."""
    falso = mock.MagicMock()
    modulos = {nome: falso for nome in (
        "nbformat", "nbconvert", "nbconvert.preprocessors", "liga",
        "liga.nuvem", "liga.conferir", "liga.etapas")}
    modulos["liga.gabarito"] = None                      # import falha, como sem a solucao

    def nao_podia(*a, **k):
        raise AssertionError("seguiu em frente sem a solucao")

    spec = importlib.util.spec_from_file_location("trilha_em_teste", os.path.join(RAIZ, "tests", "testar_trilha.py"))
    with mock.patch.dict(sys.modules, modulos), mock.patch.object(sys, "argv", ["x", "--com-solucao"]):
        trilha = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(trilha)
        for nome in ("rodar", "limpar_trabalho", "reset", "executar"):
            setattr(trilha, nome, nao_podia)
        with contextlib.redirect_stdout(io.StringIO()):
            assert trilha.main() == 1, "saiu com sucesso sem a solucao"
    receita = ler("Makefile").split("\ntestar-com-solucao:")[1].split("\n\n")[0]
    assert "--com-solucao" in receita, "o Makefile nao exige a solucao"


def test_nao_manda_desfazer_a_pasta_dos_notebooks():
    """O checkout da pasta inteira apagaria o codigo do aluno."""
    for raiz, pastas, nomes in os.walk(RAIZ):
        pastas[:] = [p for p in pastas if p not in {".git", "__pycache__", "saida", "tests"}]
        for nome in nomes:
            if nome.endswith((".py", ".md", ".sh")):
                with open(os.path.join(raiz, nome), encoding="utf-8", errors="replace") as fh:
                    assert not re.search(r"git (checkout|restore)( --)? notebooks/?(?![\w%/.])", fh.read()), nome


if __name__ == "__main__":
    falhas = 0
    for nome, teste in sorted(globals().items()):
        if not nome.startswith("test_"):
            continue
        try:
            teste()
        except Exception as e:                    # noqa: BLE001
            falhas += 1
            print("❌ %s: %s" % (nome, str(e)[:600]))
    if falhas:
        sys.exit(1)
    print("✅ as 5 etapas vêm em branco e os achados da revisão estão cobertos")
