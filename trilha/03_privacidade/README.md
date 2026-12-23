# Etapa 3 — Privacidade

> ⬅️ [README](../../README.md) · Notebook: `notebooks/03_privacidade.ipynb`

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 02 - Governança de Dados](https://www.youtube.com/watch?v=SaSXiymcBUE)
<!-- videos:fim -->

## A história

O dado cru da Liga tem **dado pessoal**: nome, CPF, e-mail e telefone. Para
treinar o antifraude, nada disso é necessário — e, pela LGPD, dado pessoal não
deve circular por onde não precisa.

## O que você vai fazer

Criar o **balde de análise** (`lab-trabalho`) com uma versão dos pedidos **sem
dado pessoal**: você lê o dado cru de `liga-bruto`, remove as colunas que
identificam a pessoa (nome, CPF, e-mail, telefone) e grava o resto em
`lab-trabalho`. Nenhuma linha some — só as colunas pessoais. **Sua vez:** montar
essa versão (`sem_pii`); a célula do notebook vem com `None`.

> O dado cru continua guardado à parte, em `liga-bruto`, com acesso restrito. É
> o princípio de deixar o dado pessoal **fora do ambiente de análise**.

## ✅ Como saber que deu certo

```bash
make conferir e=3
```

Fecha com **Etapa 3 conferida**: o balde `lab-trabalho` não tem nenhuma coluna
pessoal, os pedidos continuam todos lá, e as somas de `valor_total` e o total de
fraudes batem com o dado cru.

➡️ Depois, siga para [a etapa 4](../04_implantacao/README.md).
