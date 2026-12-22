# -*- coding: utf-8 -*-
"""
Confere se a documentacao e os notebooks dizem a MESMA coisa. Roda sem Docker:

    make testar-docs

  1. todo link relativo e ancora interna citados nos .md existem;
  2. todo `make <alvo>` citado existe, e todo e=N e uma etapa (0 a 5);
  3. todo arquivo `pasta/arquivo` citado em codigo no texto existe;
  4. os notebooks estao em dia com scripts/notebooks/ e SEM saida.
"""
import json
import os
import re
import sys
from urllib.parse import unquote

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, R, F = "\033[92m", "\033[91m", "\033[0m"
erros, n_links, n_make = [], 0, 0


def ler(c):
    with open(os.path.join(RAIZ, c), encoding="utf-8") as fh:
        return fh.read()


def arquivos(ext):
    for raiz, pastas, nomes in os.walk(RAIZ):
        pastas[:] = [p for p in pastas if p not in {".git", "saida", "dados", "chamados", ".ipynb_checkpoints"}]
        for n in sorted(nomes):
            if n.endswith(ext):
                yield os.path.relpath(os.path.join(raiz, n), RAIZ)


def ancora(titulo):
    t = re.sub(r"[`*]", "", titulo.strip().lower())
    return re.sub(r"[^\w\- ]", "", t).replace(" ", "-")


def ancoras(md):
    return {ancora(t) for t in re.findall(r"^#+ (.*)$", ler(md), re.M)}


_mk = ler("Makefile") + ("\n" + ler("liga.mk") if os.path.exists(os.path.join(RAIZ, "liga.mk")) else "")
alvos = set(re.findall(r"^([a-zA-Z0-9_-]+):", _mk, re.M))
etapas = sorted(d for d in os.listdir(os.path.join(RAIZ, "trilha")) if re.match(r"\d\d_", d))
textos = [(m, ler(m)) for m in arquivos(".md")] + [
    (n, "\n".join("".join(c["source"]) for c in json.loads(ler(n))["cells"] if c["cell_type"] == "markdown"))
    for n in arquivos(".ipynb")]

for arq, texto in textos:
    for alvo in re.findall(r"\]\(([^)\s]+)", re.sub(r"```.*?```", "", texto, flags=re.S)):
        if re.match(r"(https?|mailto):", alvo):
            continue
        n_links += 1
        caminho, _, anc = unquote(alvo).partition("#")
        destino = os.path.normpath(os.path.join(os.path.dirname(arq), caminho)) if caminho else arq
        if not os.path.exists(os.path.join(RAIZ, destino)):
            erros.append("%s: link quebrado -> %s" % (arq, alvo))
        elif anc and destino.endswith(".md") and anc not in ancoras(destino):
            erros.append("%s: ancora inexistente -> %s" % (arq, alvo))
    for alvo, resto in re.findall(r"\bmake ([a-z][a-z0-9_-]*)([^\n`|]*)", texto):
        if alvo in ("command", "git"):
            continue
        n_make += 1
        if alvo not in alvos:
            erros.append("%s: `make %s` nao existe" % (arq, alvo))
        for e in re.findall(r"\be=(\d+)", resto):
            if not 0 <= int(e) <= len(etapas):
                erros.append("%s: etapa %s nao existe" % (arq, e))
    for c in re.findall(r"`((?:notebooks|liga|api|carga|scripts|docs|trilha|tests|gerador|cenarios)/[\w./-]+\.\w+)`", texto):
        if not os.path.exists(os.path.join(RAIZ, c)):
            erros.append("%s: arquivo citado nao existe -> %s" % (arq, c))

for fonte in arquivos(".txt"):
    if not fonte.startswith(os.path.join("scripts", "notebooks")):
        continue
    nb = os.path.join("notebooks", os.path.basename(fonte).replace(".txt", ".ipynb"))
    if not os.path.exists(os.path.join(RAIZ, nb)):
        erros.append("%s: notebook nao gerado (rode make notebooks)" % nb)
        continue
    cel = json.loads(ler(nb))["cells"]
    blocos = [b.strip() for b in re.split(r"^=== \w+\n", ler(fonte), flags=re.M)[1:]]
    if blocos != ["".join(c["source"]).strip() for c in cel]:
        erros.append("%s: desatualizado (rode make notebooks)" % nb)
    if any(c.get("outputs") or c.get("execution_count") for c in cel if c["cell_type"] == "code"):
        erros.append("%s: tem saida (rode make notebooks)" % nb)

# o gabarito da trilha fica so no repositorio privado de provas -----------
for _raiz, _pastas, _nomes in os.walk(RAIZ):
    _pastas[:] = [p for p in _pastas
                  if p not in {".git", "__pycache__", "saida", "chamados", "node_modules", ".ipynb_checkpoints"}]
    for _n in _nomes:
        _rel = os.path.relpath(os.path.join(_raiz, _n), RAIZ)
        if any(p.startswith("gabarito") for p in _rel.split(os.sep)):
            erros.append("%s: o gabarito fica so no repositorio privado de provas" % _rel)
        elif _n == "Makefile" or _n.endswith((".py", ".sh", ".md", ".txt", ".ipynb", ".yml", ".mk")):
            with open(os.path.join(_raiz, _n), encoding="utf-8", errors="replace") as _fh:
                if re.search(r"make +gabarit[o]", _fh.read()):
                    erros.append("%s: ainda oferece o atalho de gabarito" % _rel)
with open(os.path.join(RAIZ, "Makefile"), encoding="utf-8") as _fh:
    if re.search(r"^gabarit[o][\w-]*:", _fh.read(), re.M):
        erros.append("Makefile: o alvo de gabarito voltou ao curso")

# quem travou e mandado a uma secao de ajuda que existe ---------------------
_titulos, _citados = set(), []
for _raiz, _pastas, _nomes in os.walk(RAIZ):
    _pastas[:] = [p for p in _pastas if p not in {".git", "__pycache__", "saida", "node_modules", ".ipynb_checkpoints"}]
    for _n in _nomes:
        if not _n.endswith((".md", ".py", ".sh")) or _n == "conferir_docs.py":
            continue
        with open(os.path.join(_raiz, _n), encoding="utf-8", errors="replace") as _fh:
            _txt = _fh.read()
        if _n.endswith(".md"):
            _titulos.update(re.sub(r"^\W+", "", t).strip() for t in re.findall(r"^#+[ \t]+(.+)$", _txt, re.M))
        for _s in re.findall(r"Leia\s+o\s+«([^»]+)»\s+d[ao]\s+(?:etapa|curso),", _txt):
            _citados.append((os.path.relpath(os.path.join(_raiz, _n), RAIZ), _s))
for _arq, _s in _citados:
    if _s not in _titulos:
        erros.append("%s: manda ler o «%s», e nenhuma secao tem esse titulo" % (_arq, _s))

print("links: %d   comandos make: %d   etapas: %d" % (n_links, n_make, len(etapas)))
for e in erros:
    print("%s❌%s %s" % (R, F, e))
if erros:
    sys.exit(1)
print("%s✅ Documentação e notebooks consistentes.%s" % (V, F))
