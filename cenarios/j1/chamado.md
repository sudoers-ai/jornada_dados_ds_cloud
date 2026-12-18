# O notebook só roda na minha máquina

**De:** Bianca, de Dados & BI

> Fiz uma análise que conta os pedidos por estado e deixei o script em
> `chamados/j1.py`. Na minha máquina roda liso, mas quando o pessoal tenta
> rodar aqui ele quebra com um erro de arquivo não encontrado, e ninguém
> consegue o resultado. Os dados já estão no object storage (balde
> `chamados`, em `entrada/pedidos.parquet`). Pode fazer rodar em qualquer máquina?

**Está resolvido quando:** o script lê os dados do object storage (não de um
caminho da sua máquina) e grava a contagem de pedidos por estado em
`saida/por_uf.json`, no balde `chamados`, com os números certos.

## Como resolver

1. Rode e leia o erro: `make rodar f=chamados/j1.py`
2. Corrija o `chamados/j1.py` (no JupyterLab ou no seu editor) e rode de novo.
3. Confira: `make conferir c=j1`

<!-- videos:inicio -->
## 💡 Dica de apoio (grátis)

Esta dica é grátis: o material explica o conceito por trás do chamado, não a resposta.

- [Cloud  A Revolução Tecnológica para Negócios](https://www.youtube.com/shorts/-9fWGyLAz_I) — corte rápido
<!-- videos:fim -->
