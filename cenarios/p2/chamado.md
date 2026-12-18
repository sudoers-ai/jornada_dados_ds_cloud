# A fatura do storage não para de subir

**De:** Elisa, engenheira de dados da Liga

> Todo dia o pipeline guarda um retrato da base no object storage, em
> `historico/AAAA-MM-DD/dados.parquet` (balde `chamados`). A conta do
> armazenamento só cresce, e a regra que combinamos é **manter só os 7 retratos
> mais recentes** e apagar os mais antigos. Fiz um script de limpeza
> (`chamados/p2.py`) que também grava um relatório em
> `relatorio/retencao.json`, mas depois de rodar a conta não cai e o time
> ainda reclama que sumiu retrato recente. O que o script está fazendo de errado?

**Está resolvido quando:** sobram sob `historico/` (balde `chamados`) só os
**7 retratos mais recentes** — os mais antigos saíram — e `relatorio/retencao.json`
lista as 7 datas mantidas e quantos retratos foram removidos.

## Como resolver

1. Rode: `make rodar f=chamados/p2.py` e veja quais datas ele manteve.
2. Compare com as datas que estão sob `historico/`.
3. Corrija o `chamados/p2.py` e rode de novo.
4. Confira: `make conferir c=p2`
