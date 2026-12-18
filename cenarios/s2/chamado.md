# A fatura vem num bolo só: quem gastou o quê?

**De:** Heloísa, controladoria da Liga

> A nuvem cobra tudo junto, mas cada projeto precisa saber quanto consumiu para o
> rateio do mês. O consumo está no balde `chamados`, em `custos/eventos.csv`
> (cada linha: `projeto`, `tipo` e `quantidade`). O preço é R$ 3,00 por hora de
> **computacao** e R$ 0,10 por GB de **armazenamento**. Tem linha **sem projeto**
> (recurso sem dono): essas entram num projeto `compartilhado`. Monte o rateio
> por projeto e me entregue de um jeito que **feche com a fatura** — nada de
> gasto sumir no caminho. O como é com você.

**Está resolvido quando:** `rateio/por_projeto.json` (balde `chamados`) traz o
custo de cada projeto (inclusive `compartilhado`), uma chave `_total` com o total
do mês, e a soma dos projetos fecha com o `_total`.

> Escreva a sua solução em `chamados/s2.py` e rode com `make rodar f=chamados/s2.py`.
