# A máquina ficou ligada o fim de semana

**De:** Teresa, diretora de Operações

> Alugamos uma máquina sob demanda para treinar o modelo (R$ 3,00 a hora). No
> fim do mês a fatura veio bem maior do que a conta que eu tinha fechado, e
> ninguém soube explicar. Montei um script que soma as horas de uso a partir do
> registro de sessões (`chamados/p1.py`) e grava o custo em
> `relatorio/custo_maquina.json`, mas o número não bate com a fatura. O
> registro está no object storage, no balde `chamados`, em `uso/sessoes.csv`
> (cada linha tem `inicio` e `fim`). Pode descobrir onde a conta está furando?

**Está resolvido quando:** `relatorio/custo_maquina.json` (balde `chamados`)
traz o total de horas e o custo do mês certos, somando **todas** as sessões do
registro, a R$ 3,00 a hora.

## Como resolver

1. Rode e veja o número que ele dá: `make rodar f=chamados/p1.py`
2. Compare as horas que ele somou com as sessões em `uso/sessoes.csv`.
3. Corrija o `chamados/p1.py` e rode de novo.
4. Confira: `make conferir c=p1`
