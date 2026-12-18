# 🚨 Os chamados do dia a dia: como são feitos

> ⬅️ [README principal](../README.md)

Para quem mantém o repositório. O aluno usa só os comandos do README.

## Um chamado é uma pasta

| Arquivo | O que é |
|---|---|
| `chamado.md` | o pedido: `# Título`, `**De:** quem pediu`, o que é "resolvido" e o passo a passo |
| `dica1.md` a `dica3.md` | onde olhar, o que está errado, como resolver |
| `modelo.py` | o script do colega. O `make cenario` copia para `chamados/<c>.py` |
| `cenario.py` | `abrir()`, `desfazer()` e `conferir(aberto_em)`. O `conferir` devolve `[(ok, texto)]`; `Recusa("...")` quando falta um pré-requisito |

O defeito vive no balde `chamados` do object storage: nem o `make gabarito` nem o
`make carregar` o consertam. O motor fica em `liga/cenarios.py`; o estado do
aluno, em `.cenarios.json` e na pasta `chamados/`, os dois fora do git.

## Os níveis

* **🟢 Júnior:** o pedido diz o que está errado e onde olhar. A conferência aponta o problema.
* **🟡 Pleno:** o pedido traz só o sintoma, e a causa fica escondida. A conferência conta o
  que ainda não bate e dá **um exemplo** para o aluno investigar.
* **🔴 Sênior:** o pedido diz o que precisa acontecer, e o como é decisão do aluno. A
  conferência roda o trabalho dele em vários casos.

Estão prontos os **9 chamados**: Júnior (`j1`–`j3`), Pleno (`p1`–`p3`) e Sênior
(`s1`–`s3`). Cada um é uma pasta com `chamado.md`, `dica1.md`–`dica3.md` e
`cenario.py` (`abrir`/`desfazer`/`conferir`). O `modelo.py` — o script do colega,
que o aluno corrige — existe no Júnior e no Pleno; no Sênior o aluno escreve a
solução do zero (o `chamado.md` diz o nome do arquivo). A `ORDEM` em
`liga/cenarios.py` já cobre os nove.

## As regras

* **Nenhum atalho resolve.** O defeito fica no balde `chamados`, que nem o `make gabarito`
  nem o `make carregar` consertam.
* **Só vale com o chamado aberto:** sem o `make cenario`, o `make conferir c=` reprova.
* **A última linha diz o que falta**, em português: é ela que a Jornada mostra.
* **O repositório não sabe de tokens.** O relógio, o preço das dicas e os tokens de conhecimento são da Jornada.
* **Sem solução aqui:** o repositório é público. As soluções ficam num lugar privado.

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e aplica PASTA/j1.py (...) e confere que passa
```

Se a pasta também tiver soluções erradas, com o nome `<c>.errada*.py`
(`j1.errada1.py`, `j1.errada2.py`...), o teste aplica cada uma antes da certa e confere
que a conferência **reprova**. O teste guarda e devolve o estado do aluno, e falha se
algum balde fora do `chamados` mudar.
