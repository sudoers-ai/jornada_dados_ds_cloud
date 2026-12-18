# O relatório de vendas sumiu do lugar

**De:** Bruno, analista de BI da Liga

> Montei um script que gera o relatório de vendas por categoria e sobe para o
> object storage (`chamados/j2.py`). O painel do time lê sempre de
> `relatorios/vendas.csv`, no balde `chamados`. Rodei o script, ele diz que
> subiu, mas o painel continua vazio: não acha o arquivo. O que houve?

**Está resolvido quando:** o relatório de vendas por categoria está em
`relatorios/vendas.csv` (exatamente essa chave), no balde `chamados`, com os
valores certos.

## Como resolver

1. Rode: `make rodar f=chamados/j2.py` e veja para onde ele diz que subiu.
2. Compare com a chave que o painel lê: `relatorios/vendas.csv`.
3. Corrija o `chamados/j2.py` e rode de novo.
4. Confira: `make conferir c=j2`
